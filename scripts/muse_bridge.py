#!/usr/bin/env python3
"""Authenticated FastAPI + JSON-RPC 2.0 MCP bridge for remote Meta Muse runners.

Supports direct script execution (`python3 scripts/muse_bridge.py`) and
ASGI serving (`uvicorn scripts.muse_bridge:app`). Never crashes on import when
`MUSE_BRIDGE_TOKEN` is unset.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hmac
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import uuid
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

_SCRIPTS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SCRIPTS_DIR.parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from scripts import muse_relay, preflight_lint, workspace_sync
except ImportError:
    import muse_relay, preflight_lint, workspace_sync  # type: ignore[no-redef]


ALLOWED_AGENTS: set[str] = {"antigravity", "codex"}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_slug(value: str, default: str = "task") -> str:
    cleaned = "".join(ch if (ch.isalnum() or ch in "._-") else "_" for ch in (value or "").strip())
    return cleaned.strip("._-") or default


def _build_agent_command(agent: str, prompt: str) -> list[str]:
    if agent == "antigravity":
        return ["agy", "-p", prompt]
    if agent == "codex":
        return [
            "codex",
            "exec",
            prompt,
            "--sandbox",
            "workspace-write",
            "--ask-for-approval",
            "never",
            "--json",
        ]
    raise HTTPException(status_code=400, detail=f"Unsupported agent {agent!r}; allowed: {sorted(ALLOWED_AGENTS)}")


def create_app(
    state_dir: Path | None = None,
    token: str | None = None,
    allow_insecure_dev: bool = False,
    allowed_repo_roots: list[Path] | None = None,
    backend: str = "local-json",
    sheet_id: str | None = None,
) -> FastAPI:
    """Create the Muse bridge FastAPI application."""
    eff_state_dir = Path(state_dir) if state_dir is not None else Path(
        os.environ.get("DIRECTOR_STATE_DIR") or ".director_state"
    )
    roots_raw = allowed_repo_roots if allowed_repo_roots is not None else [_REPO_ROOT]
    resolved_roots = [Path(r).resolve() for r in roots_raw]

    store = workspace_sync.WorkbookStore(state_dir=eff_state_dir, backend=backend, sheet_id=sheet_id)
    tasks_lock = threading.Lock()
    tasks_mem: dict[str, dict[str, Any]] = {}

    def _effective_token() -> str:
        if token is not None:
            return token.strip()
        return (
            os.environ.get("MUSE_BRIDGE_TOKEN")
            or workspace_sync.load_dotenv().get("MUSE_BRIDGE_TOKEN")
            or ""
        ).strip()

    def _require_bearer_auth(request: Request) -> None:
        expected = _effective_token()
        if not expected:
            if allow_insecure_dev:
                return
            raise HTTPException(status_code=401, detail="Unauthorized: MUSE_BRIDGE_TOKEN is not configured")

        auth_header = request.headers.get("authorization") or ""
        parts = auth_header.split(None, 1)
        if len(parts) != 2 or parts[0].lower() != "bearer":
            raise HTTPException(status_code=401, detail="Unauthorized: missing Bearer token")

        provided = parts[1].strip()
        if not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
            raise HTTPException(status_code=401, detail="Unauthorized: invalid Bearer token")

    def _save_task(record: dict[str, Any]) -> None:
        task_id = str(record["task_id"])
        with tasks_lock:
            tasks_mem[task_id] = dict(record)
        task_path = eff_state_dir / "tasks" / f"{_safe_slug(task_id)}.json"
        workspace_sync._atomic_write_json(task_path, record)

    def _load_task(task_id: str) -> dict[str, Any] | None:
        with tasks_lock:
            if task_id in tasks_mem:
                return dict(tasks_mem[task_id])
        task_path = eff_state_dir / "tasks" / f"{_safe_slug(task_id)}.json"
        if task_path.is_file():
            loaded = json.loads(task_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                with tasks_lock:
                    tasks_mem[task_id] = dict(loaded)
                return loaded
        return None

    def _op_get_next_job(request_id: str | None = None) -> dict[str, Any]:
        jobs = store.list_jobs(request_id=request_id)
        for job in jobs:
            if job.get("status") in {"QUEUED", "READY_FOR_MUSE"}:
                return {"job": job}
        return {"job": None}

    def _op_claim_job(job_id: str, worker: str = "muse") -> dict[str, Any]:
        existing = store.get_job(job_id)
        if existing is None:
            raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")
        if existing.get("status") in {"DONE", "BLOCKED"}:
            raise HTTPException(status_code=409, detail=f"Job {job_id} cannot be claimed in status {existing.get('status')}")
        updated = store.upsert_job(
            {
                "job_id": job_id,
                "status": "IN_PROGRESS",
                "claimed_by": worker or "muse",
                "claimed_at": _utc_now_iso(),
            }
        )
        return {"job": updated}

    def _op_submit_job_result(
        job_id: str,
        file_id: str | None = None,
        file_url: str | None = None,
        credits_actual: int | None = None,
    ) -> dict[str, Any]:
        try:
            updated = workspace_sync.record_muse_return(
                store,
                job_id,
                file_id=file_id,
                file_url=file_url,
                credits_actual=credits_actual,
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"job": updated}

    def _op_report_job_blocker(
        job_id: str,
        blocker_code: str = "UI_DRIFT",
        blocker_reason: str = "",
    ) -> dict[str, Any]:
        try:
            updated = workspace_sync.record_muse_return(
                store,
                job_id,
                blocker_code=blocker_code or "UI_DRIFT",
                blocker_reason=blocker_reason or blocker_code or "UI_DRIFT",
            )
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        return {"job": updated}

    def _validate_cwd(cwd_raw: str | None) -> Path:
        if cwd_raw:
            candidate = Path(cwd_raw).resolve()
        elif resolved_roots:
            candidate = resolved_roots[0]
        else:
            candidate = _REPO_ROOT.resolve()

        allowed = any(candidate == root or candidate.is_relative_to(root) for root in resolved_roots)
        if not allowed:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid cwd {str(candidate)!r}: must reside inside allowed_repo_roots",
            )
        if not candidate.is_dir():
            raise HTTPException(status_code=400, detail=f"cwd is not an existing directory: {str(candidate)!r}")
        return candidate

    def _op_trigger_local_agent(
        agent: str,
        prompt: str,
        cwd: str | None = None,
    ) -> dict[str, Any]:
        agent_clean = str(agent or "").strip()
        if agent_clean not in ALLOWED_AGENTS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid agent {agent!r}; must be one of {sorted(ALLOWED_AGENTS)}",
            )
        prompt_clean = str(prompt or "").strip()
        if not prompt_clean:
            raise HTTPException(status_code=400, detail="prompt must be a non-empty string")

        resolved_cwd = _validate_cwd(cwd)
        cmd = _build_agent_command(agent_clean, prompt_clean)
        task_id = f"task_{uuid.uuid4().hex[:12]}"

        if shutil.which(cmd[0]) is None:
            record: dict[str, Any] = {
                "task_id": task_id,
                "agent": agent_clean,
                "cwd": str(resolved_cwd),
                "command": cmd,
                "status": "failed",
                "returncode": 127,
                "stdout": "",
                "stderr": "",
                "error": f"CLI binary '{cmd[0]}' not found on PATH",
                "created_at": _utc_now_iso(),
                "finished_at": _utc_now_iso(),
            }
            _save_task(record)
            return record

        record = {
            "task_id": task_id,
            "agent": agent_clean,
            "cwd": str(resolved_cwd),
            "command": cmd,
            "status": "running",
            "returncode": None,
            "stdout": "",
            "stderr": "",
            "error": "",
            "created_at": _utc_now_iso(),
            "finished_at": None,
        }
        _save_task(record)

        def _runner() -> None:
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(resolved_cwd),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                done_rec = {
                    **record,
                    "status": "completed" if proc.returncode == 0 else "failed",
                    "returncode": proc.returncode,
                    "stdout": proc.stdout,
                    "stderr": proc.stderr,
                    "error": "" if proc.returncode == 0 else (proc.stderr.strip() or f"Exited with {proc.returncode}"),
                    "finished_at": _utc_now_iso(),
                }
            except OSError as exc:
                done_rec = {
                    **record,
                    "status": "failed",
                    "returncode": 127,
                    "error": str(exc),
                    "finished_at": _utc_now_iso(),
                }
            _save_task(done_rec)

        thread = threading.Thread(target=_runner, daemon=True)
        thread.start()
        return record

    def _op_get_agent_task(task_id: str) -> dict[str, Any]:
        rec = _load_task(task_id)
        if rec is None:
            raise HTTPException(status_code=404, detail=f"Task not found: {task_id}")
        return rec

    app = FastAPI(title="AI Filmmaking Director — Muse Bridge", version="1.0.0")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            "status": "ok",
            "auth_configured": bool(_effective_token()),
            "allow_insecure_dev": allow_insecure_dev,
            "state_dir": str(eff_state_dir),
        }

    @app.get("/jobs/next", dependencies=[Depends(_require_bearer_auth)])
    def get_next_job(request_id: str | None = None) -> dict[str, Any]:
        return _op_get_next_job(request_id=request_id)

    @app.post("/jobs", dependencies=[Depends(_require_bearer_auth)])
    async def create_job(request: Request) -> JSONResponse:
        try:
            body = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON body: {exc}") from exc

        if not isinstance(body, dict):
            raise HTTPException(status_code=400, detail="Request body must be a JSON object")

        packet = body.get("packet") if isinstance(body.get("packet"), dict) else body
        lint = preflight_lint.lint_packet(packet)
        if lint.get("verdict") != "PASS":
            return JSONResponse(
                status_code=400,
                content={
                    "detail": "Preflight lint failed",
                    "blocker_code": "LINT_ERROR",
                    "lint": lint,
                },
            )

        upload_folder_url = str(body.get("upload_folder_url") or packet.get("upload_folder_url") or "")
        instruction = str(
            body.get("instruction")
            or muse_relay.compile_muse_instruction(packet, upload_folder_url=upload_folder_url)
        )
        request_id = str(packet.get("request_id") or "REQ-DEFAULT")
        shot_id = str(packet.get("shot_id") or "S01")
        stage = str(packet.get("stage") or packet.get("step") or "video_draft")
        attempt = int(packet.get("attempt") or 1)
        job_id = str(packet.get("job_id") or f"{request_id}_{shot_id}_{stage}_a{attempt}")

        pkt_copy = dict(packet)
        pkt_copy["job_id"] = job_id

        job_rec = store.upsert_job(
            {
                "job_id": job_id,
                "request_id": request_id,
                "shot_id": shot_id,
                "step": stage,
                "attempt": attempt,
                "transport": "webhook",
                "status": "QUEUED",
                "target_filename": str(packet.get("target_filename") or ""),
                "upload_folder_url": upload_folder_url,
                "exact_muse_instruction": instruction,
                "packet_json": json.dumps(pkt_copy, ensure_ascii=False),
                "credits_est": lint.get("estimated_credits", ""),
            }
        )
        return JSONResponse(status_code=200, content={"job": job_rec, "lint": lint})

    @app.post("/jobs/{job_id}/claim", dependencies=[Depends(_require_bearer_auth)])
    async def claim_job(job_id: str, request: Request) -> dict[str, Any]:
        worker = "muse"
        raw = await request.body()
        if raw.strip():
            try:
                body = json.loads(raw.decode("utf-8"))
                if isinstance(body, dict) and body.get("worker"):
                    worker = str(body["worker"])
            except json.JSONDecodeError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid JSON body: {exc}") from exc
        return _op_claim_job(job_id, worker=worker)

    @app.post("/jobs/{job_id}/complete", dependencies=[Depends(_require_bearer_auth)])
    async def complete_job(job_id: str, request: Request) -> dict[str, Any]:
        raw = await request.body()
        body: dict[str, Any] = {}
        if raw.strip():
            try:
                parsed = json.loads(raw.decode("utf-8"))
                if isinstance(parsed, dict):
                    body = parsed
            except json.JSONDecodeError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid JSON body: {exc}") from exc
        credits_raw = body.get("credits_actual")
        credits_val = int(credits_raw) if credits_raw not in (None, "") else None
        return _op_submit_job_result(
            job_id,
            file_id=body.get("file_id"),
            file_url=body.get("file_url"),
            credits_actual=credits_val,
        )

    @app.post("/jobs/{job_id}/blocked", dependencies=[Depends(_require_bearer_auth)])
    async def block_job(job_id: str, request: Request) -> dict[str, Any]:
        raw = await request.body()
        body: dict[str, Any] = {}
        if raw.strip():
            try:
                parsed = json.loads(raw.decode("utf-8"))
                if isinstance(parsed, dict):
                    body = parsed
            except json.JSONDecodeError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid JSON body: {exc}") from exc
        return _op_report_job_blocker(
            job_id,
            blocker_code=str(body.get("blocker_code") or "UI_DRIFT"),
            blocker_reason=str(body.get("blocker_reason") or ""),
        )

    @app.post("/tasks", dependencies=[Depends(_require_bearer_auth)])
    async def create_task(request: Request) -> dict[str, Any]:
        try:
            body = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Invalid JSON body: {exc}") from exc
        if not isinstance(body, dict):
            raise HTTPException(status_code=400, detail="Request body must be a JSON object")
        return _op_trigger_local_agent(
            agent=str(body.get("agent") or ""),
            prompt=str(body.get("prompt") or ""),
            cwd=body.get("cwd"),
        )

    @app.get("/tasks/{task_id}", dependencies=[Depends(_require_bearer_auth)])
    def get_task(task_id: str) -> dict[str, Any]:
        return _op_get_agent_task(task_id)

    mcp_tools: list[dict[str, Any]] = [
        {
            "name": "get_next_job",
            "description": "Fetch the next queued or ready Muse browser job.",
            "inputSchema": {
                "type": "object",
                "properties": {"request_id": {"type": "string"}},
            },
        },
        {
            "name": "claim_job",
            "description": "Claim a queued Muse job and mark it IN_PROGRESS.",
            "inputSchema": {
                "type": "object",
                "required": ["job_id"],
                "properties": {
                    "job_id": {"type": "string"},
                    "worker": {"type": "string"},
                },
            },
        },
        {
            "name": "submit_job_result",
            "description": "Mark a Muse job ASSET_READY with Drive file ID and URL.",
            "inputSchema": {
                "type": "object",
                "required": ["job_id"],
                "properties": {
                    "job_id": {"type": "string"},
                    "file_id": {"type": "string"},
                    "file_url": {"type": "string"},
                    "credits_actual": {"type": "integer"},
                },
            },
        },
        {
            "name": "report_job_blocker",
            "description": "Report a hard-stop blocker (AUTH_REQUIRED, CAPTCHA_GATE, QUOTA_EXHAUSTED, UI_DRIFT, etc.).",
            "inputSchema": {
                "type": "object",
                "required": ["job_id", "blocker_code"],
                "properties": {
                    "job_id": {"type": "string"},
                    "blocker_code": {"type": "string"},
                    "blocker_reason": {"type": "string"},
                },
            },
        },
        {
            "name": "trigger_local_agent",
            "description": "Trigger an allowlisted local agent (antigravity or codex) inside allowed_repo_roots.",
            "inputSchema": {
                "type": "object",
                "required": ["agent", "prompt"],
                "properties": {
                    "agent": {"type": "string", "enum": ["antigravity", "codex"]},
                    "prompt": {"type": "string"},
                    "cwd": {"type": "string"},
                },
            },
        },
        {
            "name": "get_agent_task",
            "description": "Check status and output of a triggered local agent task.",
            "inputSchema": {
                "type": "object",
                "required": ["task_id"],
                "properties": {"task_id": {"type": "string"}},
            },
        },
    ]

    @app.post("/mcp", dependencies=[Depends(_require_bearer_auth)])
    async def mcp_endpoint(request: Request) -> JSONResponse:
        try:
            rpc = await request.json()
        except Exception as exc:
            return JSONResponse(
                status_code=200,
                content={
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                },
            )

        if not isinstance(rpc, dict) or rpc.get("jsonrpc") != "2.0" or "method" not in rpc:
            return JSONResponse(
                status_code=200,
                content={
                    "jsonrpc": "2.0",
                    "id": rpc.get("id") if isinstance(rpc, dict) else None,
                    "error": {"code": -32600, "message": "Invalid JSON-RPC 2.0 request"},
                },
            )

        req_id = rpc.get("id")
        method = str(rpc.get("method"))
        params = rpc.get("params") if isinstance(rpc.get("params"), dict) else {}

        if method == "initialize":
            return JSONResponse(
                status_code=200,
                content={
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {
                            "name": "ai-filmmaking-director-muse-bridge",
                            "version": "1.0.0",
                        },
                    },
                },
            )

        if method.startswith("notifications/"):
            return JSONResponse(status_code=200, content={"jsonrpc": "2.0", "id": req_id, "result": {}})

        if method == "tools/list":
            return JSONResponse(
                status_code=200,
                content={
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"tools": mcp_tools},
                },
            )

        if method == "tools/call":
            tool_name = str(params.get("name") or "")
            args = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}

            try:
                if tool_name == "get_next_job":
                    out = _op_get_next_job(request_id=args.get("request_id"))
                elif tool_name == "claim_job":
                    if not args.get("job_id"):
                        raise HTTPException(status_code=400, detail="job_id is required")
                    out = _op_claim_job(str(args["job_id"]), worker=str(args.get("worker") or "muse"))
                elif tool_name == "submit_job_result":
                    if not args.get("job_id"):
                        raise HTTPException(status_code=400, detail="job_id is required")
                    cr_raw = args.get("credits_actual")
                    cr_val = int(cr_raw) if cr_raw not in (None, "") else None
                    out = _op_submit_job_result(
                        str(args["job_id"]),
                        file_id=args.get("file_id"),
                        file_url=args.get("file_url"),
                        credits_actual=cr_val,
                    )
                elif tool_name == "report_job_blocker":
                    if not args.get("job_id"):
                        raise HTTPException(status_code=400, detail="job_id is required")
                    out = _op_report_job_blocker(
                        str(args["job_id"]),
                        blocker_code=str(args.get("blocker_code") or "UI_DRIFT"),
                        blocker_reason=str(args.get("blocker_reason") or ""),
                    )
                elif tool_name == "trigger_local_agent":
                    out = _op_trigger_local_agent(
                        agent=str(args.get("agent") or ""),
                        prompt=str(args.get("prompt") or ""),
                        cwd=args.get("cwd"),
                    )
                elif tool_name == "get_agent_task":
                    if not args.get("task_id"):
                        raise HTTPException(status_code=400, detail="task_id is required")
                    out = _op_get_agent_task(str(args["task_id"]))
                else:
                    return JSONResponse(
                        status_code=200,
                        content={
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "error": {"code": -32602, "message": f"Unknown tool: {tool_name!r}"},
                        },
                    )
                return JSONResponse(
                    status_code=200,
                    content={
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}],
                            "isError": False,
                        },
                    },
                )
            except HTTPException as exc:
                return JSONResponse(
                    status_code=200,
                    content={
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": json.dumps({"error": exc.detail, "status_code": exc.status_code}),
                                }
                            ],
                            "isError": True,
                        },
                    },
                )

        return JSONResponse(
            status_code=200,
            content={
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method!r}"},
            },
        )

    return app


app = create_app()


def main(argv: list[str] | None = None) -> int:
    import uvicorn

    parser = argparse.ArgumentParser(description="Run the AI Filmmaking Director Muse Bridge HTTP/MCP server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--state-dir", type=Path, default=Path(os.environ.get("DIRECTOR_STATE_DIR") or ".director_state"))
    parser.add_argument("--allow-insecure-dev", action="store_true")
    args = parser.parse_args(argv)

    srv_app = create_app(state_dir=args.state_dir, allow_insecure_dev=args.allow_insecure_dev)
    uvicorn.run(srv_app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    sys.exit(main())
