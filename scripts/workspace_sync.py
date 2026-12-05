#!/usr/bin/env python3
"""Drive bus, workbook state store, decision log, run trace, and workflow orchestration.

Supports direct script execution (`python3 scripts/workspace_sync.py ...`) and
package imports (`from scripts import workspace_sync`).
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import csv
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

_SCRIPTS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SCRIPTS_DIR.parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from scripts import credit_budget_estimator, muse_relay
except ImportError:
    import credit_budget_estimator, muse_relay  # type: ignore[no-redef]

try:
    from scripts import verifiers as _verifiers_mod
except ImportError:
    try:
        import verifiers as _verifiers_mod  # type: ignore[no-redef]
    except ImportError:
        _verifiers_mod = None  # type: ignore[assignment]


DEFAULT_DRIVE_ROOT_ID = "135Vtvsbq27QE2IQqVmfBps87P8yDOr9U"
DEFAULT_REFERENCE_DRIVE_ID = "135Vtvsbq27QE2IQqVmfBps87P8yDOr9U"
PROJECT_SUBFOLDERS: tuple[str, ...] = (
    "inputs",
    "assets",
    "previz",
    "audio",
    "renders",
    "logs",
    "final",
)

AUTONOMY_MODES: set[str] = {"FULL_AUTO", "SEMI_AUTO", "SAFE"}
PLAN_TIERS: set[str] = {"free", "plus", "pro", "ultra"}
JOB_STATUSES: set[str] = {
    "QUEUED",
    "READY_FOR_MUSE",
    "IN_PROGRESS",
    "ASSET_READY",
    "PASS",
    "FAIL",
    "DONE",
    "BLOCKED",
    "PAUSED",
}
BLOCKER_CODES: set[str] = {
    "AUTH_REQUIRED",
    "CAPTCHA_GATE",
    "TWO_ATTEMPT_LIMIT",
    "VERIFIER_FAILED",
    "QUOTA_EXHAUSTED",
    "MISSING_ASSET",
    "TIMEOUT",
    "UI_DRIFT",
    "LINT_ERROR",
    "BUDGET_EXCEEDED",
    "MANUAL_PAUSE",
}

REQUEST_COLUMNS: list[str] = [
    "request_id",
    "timestamp",
    "what_i_want",
    "prompt_notes",
    "asset_or_drive_links",
    "format",
    "aspect_ratio",
    "quality_mode",
    "autonomy_mode",
    "plan_tier",
    "max_credits",
    "status",
    "progress",
    "credits_used",
    "drive_folder_url",
    "final_video_url",
    "trace_url",
    "blocker_reason",
]

JOB_COLUMNS: list[str] = [
    "job_id",
    "request_id",
    "shot_id",
    "step",
    "attempt",
    "transport",
    "status",
    "target_filename",
    "upload_folder_url",
    "exact_muse_instruction",
    "packet_json",
    "returned_file_id",
    "returned_file_url",
    "credits_est",
    "verifier_verdict",
    "failed_rules",
    "blocker_code",
    "blocker_reason",
    "updated_at",
]

VERIFIER_COLUMNS: list[str] = [
    "rule_id",
    "status",
    "scope",
    "kind",
    "title",
    "check_instruction",
    "source_request",
    "user_feedback",
    "created_at",
]


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _atomic_write_text(path: Path, content: str) -> Path:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, target)
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
    return target


def _atomic_write_json(path: Path, payload: Any) -> Path:
    return _atomic_write_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _sanitize_tsv(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"[\t\r\n]+", " ", str(value)).strip()


def _safe_slug(value: str, default: str = "item") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", (value or "").strip()).strip("._-")
    return cleaned or default


def load_dotenv(env_path: Path | None = None) -> dict[str, str]:
    """Parse a .env file into a dict using pure stdlib (no side effects on os.environ)."""
    if env_path is None:
        cwd_env = Path.cwd() / ".env"
        repo_env = _REPO_ROOT / ".env"
        if cwd_env.is_file():
            target = cwd_env
        elif repo_env.is_file():
            target = repo_env
        else:
            return {}
    else:
        target = Path(env_path)
        if not target.is_file():
            return {}

    parsed: dict[str, str] = {}
    for raw_line in target.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export ") and len(line) > 7:
            line = line[7:].lstrip()
        if "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        if not key:
            continue
        val = val.strip()
        if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
            quote = val[0]
            inner = val[1:-1]
            if quote == '"':
                inner = inner.replace('\\"', '"').replace("\\\\", "\\")
            val = inner
        elif " #" in val:
            val = val.split(" #", 1)[0].rstrip()
        parsed[key] = val
    return parsed


def _assert_safe_gdrive_args(args: list[str]) -> None:
    forbidden = {"trash", "empty-trash"}
    for token in args:
        if token in forbidden:
            raise ValueError(f"Blocked forbidden gdrive operation: {token!r}")


def _extract_drive_id(raw_text: str) -> str:
    text = (raw_text or "").strip()
    if not text:
        return ""
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, dict):
        for key in ("id", "folderId", "fileId"):
            val = str(parsed.get(key) or "").strip()
            if val:
                return val
    m_url = re.search(r"/(?:folders|file/d)/([A-Za-z0-9_-]+)", text)
    if m_url:
        return m_url.group(1)
    m_id = re.search(r"\bID:\s*([A-Za-z0-9_-]{12,})", text)
    if m_id:
        return m_id.group(1)
    return ""


class DriveBus:
    """Safe wrapper around `gdrive --json` with dry-run support and zero trash calls."""

    def __init__(self, root_id: str = DEFAULT_DRIVE_ROOT_ID, dry_run: bool = False) -> None:
        self.root_id = root_id or DEFAULT_DRIVE_ROOT_ID
        self.dry_run = bool(dry_run)

    def _run_gdrive(self, args: list[str], *, expect_json: bool = True) -> Any:
        _assert_safe_gdrive_args(args)
        cmd = ["gdrive", *args]
        if shutil.which("gdrive") is None:
            raise RuntimeError("`gdrive` CLI not found on PATH. Connect Google Drive plugin first.")
        proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        out = proc.stdout.strip()
        if not expect_json:
            return out
        if not out:
            return {}
        try:
            return json.loads(out)
        except json.JSONDecodeError:
            extracted = _extract_drive_id(out)
            if extracted:
                return {"id": extracted, "raw": out}
            raise

    def capabilities(self, folder_id: str | None = None) -> dict[str, Any]:
        target = folder_id or self.root_id
        if self.dry_run:
            return {"canAddChildren": True, "dry_run": True}
        data = self._run_gdrive(["readonly", "capabilities", target, "--json"], expect_json=True)
        return data if isinstance(data, dict) else {}

    def ls(self, folder_id: str | None = None, max_results: int = 0) -> list[dict[str, Any]]:
        target = folder_id or self.root_id
        args = ["readonly", "ls", target, "--json"]
        if max_results > 0:
            args.extend(["--max", str(max_results)])
        if self.dry_run:
            return []
        data = self._run_gdrive(args, expect_json=True)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return list(data.get("files") or data.get("items") or [])
        return []

    def mkdir(self, name: str, parent_id: str | None = None) -> dict[str, Any]:
        parent = parent_id or self.root_id
        args = ["mutate", "mkdir", name, "--parent", parent, "--json"]
        if self.dry_run:
            return {
                "id": f"dryrun:{parent}/{name}",
                "name": name,
                "parent_id": parent,
                "dry_run": True,
                "command": ["gdrive", *args],
            }
        data = self._run_gdrive(args, expect_json=True)
        if isinstance(data, dict):
            return data
        return {"id": str(data), "name": name}

    def upload(
        self,
        file_path: Path | str,
        parent_id: str | None = None,
        mime_type: str | None = None,
    ) -> dict[str, Any]:
        parent = parent_id or self.root_id
        fpath = Path(file_path)
        args = ["mutate", "upload", str(fpath), "--parent", parent, "--json"]
        if mime_type:
            args.extend(["--mime-type", mime_type])
        if self.dry_run:
            return {
                "id": f"dryrun:{parent}/{fpath.name}",
                "name": fpath.name,
                "parent_id": parent,
                "dry_run": True,
                "command": ["gdrive", *args],
            }
        data = self._run_gdrive(args, expect_json=True)
        return data if isinstance(data, dict) else {"result": data}

    def update(
        self,
        file_id: str,
        file_path: Path | str,
        mime_type: str | None = None,
    ) -> dict[str, Any]:
        fpath = Path(file_path)
        args = ["mutate", "update", file_id, str(fpath), "--json"]
        if mime_type:
            args.extend(["--mime-type", mime_type])
        if self.dry_run:
            return {
                "id": file_id,
                "name": fpath.name,
                "dry_run": True,
                "command": ["gdrive", *args],
            }
        data = self._run_gdrive(args, expect_json=True)
        return data if isinstance(data, dict) else {"id": file_id, "result": data}

    def download(self, file_id: str, out_path: Path | str) -> dict[str, Any]:
        out_p = Path(out_path)
        args = ["readonly", "download", file_id, "--out", str(out_p)]
        if self.dry_run:
            return {
                "id": file_id,
                "out_path": str(out_p),
                "dry_run": True,
                "command": ["gdrive", *args],
            }
        out_p.parent.mkdir(parents=True, exist_ok=True)
        self._run_gdrive(args, expect_json=False)
        return {"id": file_id, "out_path": str(out_p)}

    def url(self, file_id: str, *, is_folder: bool = True) -> str:
        if self.dry_run:
            if is_folder:
                return f"https://drive.google.com/drive/folders/{file_id}"
            return f"https://drive.google.com/file/d/{file_id}/view"
        args = ["readonly", "url", file_id, "--json"]
        _assert_safe_gdrive_args(args)
        if shutil.which("gdrive") is None:
            raise RuntimeError("`gdrive` CLI not found on PATH.")
        proc = subprocess.run(["gdrive", *args], check=True, capture_output=True, text=True)
        raw = proc.stdout.strip()
        if raw.startswith("{"):
            parsed = json.loads(raw)
            return str(parsed.get("url") or parsed.get("webViewLink") or raw)
        return raw

    def _find_subfolder(self, parent_id: str, name: str) -> dict[str, Any] | None:
        items = self.ls(parent_id)
        for item in items:
            if item.get("name") == name and (
                item.get("mimeType") in (None, "", "application/vnd.google-apps.folder")
            ):
                return item
        return None

    def ensure_project_tree(self, request_id: str, manifest_path: Path | None = None) -> dict[str, Any]:
        """Ensure `productions/<request_id>/{inputs,assets,previz,audio,renders,logs,final}` exists."""
        req_clean = _safe_slug(request_id, "REQ-DEFAULT")
        planned_commands: list[list[str]] = []

        if self.dry_run:
            planned_commands.append(["gdrive", "readonly", "ls", self.root_id, "--json"])
            planned_commands.append(["gdrive", "mutate", "mkdir", "productions", "--parent", self.root_id, "--json"])
            planned_commands.append(["gdrive", "mutate", "mkdir", req_clean, "--parent", "<productions_folder_id>", "--json"])
            subfolders: dict[str, dict[str, str]] = {}
            folder_tree: list[str] = []
            for sub in PROJECT_SUBFOLDERS:
                planned_commands.append(["gdrive", "mutate", "mkdir", sub, "--parent", f"<{req_clean}_folder_id>", "--json"])
                sub_id = f"dryrun:{req_clean}/{sub}"
                subfolders[sub] = {
                    "id": sub_id,
                    "path": f"productions/{req_clean}/{sub}",
                    "url": f"https://drive.google.com/drive/folders/{sub_id}",
                }
                folder_tree.append(f"productions/{req_clean}/{sub}")
            result = {
                "dry_run": True,
                "root_id": self.root_id,
                "request_id": req_clean,
                "productions_folder_id": "dryrun:productions",
                "request_folder_id": f"dryrun:{req_clean}",
                "request_folder_url": f"https://drive.google.com/drive/folders/dryrun:{req_clean}",
                "folder_tree": folder_tree,
                "subfolders": subfolders,
                "planned_commands": planned_commands,
            }
            if manifest_path is not None:
                result["manifest_path"] = str(manifest_path)
            return result

        caps = self.capabilities(self.root_id)
        if not caps.get("canAddChildren"):
            raise PermissionError(
                f"Drive folder {self.root_id!r} is read-only (canAddChildren={caps.get('canAddChildren')!r}). "
                "Keep DIRECTOR_REFERENCE_DRIVE_ID for read-only reference clips, then run "
                "`python3 scripts/workspace_sync.py bootstrap-drive` to create a writable productions folder "
                "and set DIRECTOR_DRIVE_ROOT_ID in .env."
            )

        # Live Drive operations
        prod_existing = self._find_subfolder(self.root_id, "productions")
        if prod_existing and prod_existing.get("id"):
            prod_id = str(prod_existing["id"])
        else:
            planned_commands.append(["gdrive", "mutate", "mkdir", "productions", "--parent", self.root_id, "--json"])
            prod_created = self.mkdir("productions", parent_id=self.root_id)
            prod_id = str(prod_created["id"])

        req_existing = self._find_subfolder(prod_id, req_clean)
        if req_existing and req_existing.get("id"):
            req_folder_id = str(req_existing["id"])
        else:
            planned_commands.append(["gdrive", "mutate", "mkdir", req_clean, "--parent", prod_id, "--json"])
            req_created = self.mkdir(req_clean, parent_id=prod_id)
            req_folder_id = str(req_created["id"])

        existing_children = {
            item.get("name"): item
            for item in self.ls(req_folder_id)
            if item.get("mimeType") in (None, "", "application/vnd.google-apps.folder")
        }
        subfolders = {}
        folder_tree = []
        for sub in PROJECT_SUBFOLDERS:
            if sub in existing_children and existing_children[sub].get("id"):
                sub_id = str(existing_children[sub]["id"])
            else:
                planned_commands.append(["gdrive", "mutate", "mkdir", sub, "--parent", req_folder_id, "--json"])
                created = self.mkdir(sub, parent_id=req_folder_id)
                sub_id = str(created["id"])
            subfolders[sub] = {
                "id": sub_id,
                "path": f"productions/{req_clean}/{sub}",
                "url": f"https://drive.google.com/drive/folders/{sub_id}",
            }
            folder_tree.append(f"productions/{req_clean}/{sub}")

        req_url = self.url(req_folder_id, is_folder=True)
        result = {
            "dry_run": False,
            "root_id": self.root_id,
            "request_id": req_clean,
            "productions_folder_id": prod_id,
            "request_folder_id": req_folder_id,
            "request_folder_url": req_url,
            "folder_tree": folder_tree,
            "subfolders": subfolders,
            "planned_commands": planned_commands,
        }
        if manifest_path is not None:
            _atomic_write_json(Path(manifest_path), result)
        return result


class WorkbookStore:
    """State store backing Requests, Jobs, and Verifiers across local-json, mcp, and gsheets."""

    SUPPORTED_BACKENDS = {"local-json", "gsheets", "mcp"}

    def __init__(
        self,
        state_dir: Path,
        backend: str = "local-json",
        sheet_id: str | None = None,
    ) -> None:
        backend_clean = (backend or "local-json").strip().lower()
        if backend_clean not in self.SUPPORTED_BACKENDS:
            raise ValueError(
                f"Unsupported WorkbookStore backend {backend!r}; expected one of {sorted(self.SUPPORTED_BACKENDS)}."
            )
        self.state_dir = Path(state_dir)
        self.backend = backend_clean
        self.sheet_id = (sheet_id or "").strip() or None
        self.workbook_path = self.state_dir / "workbook.json"
        self.mcp_outbox_path = self.state_dir / "mcp_outbox.json"

        if self.backend == "gsheets":
            self._ensure_gsheets_ready()

    def _ensure_gsheets_ready(self) -> None:
        if shutil.which("gsheets") is None:
            raise RuntimeError(
                "`gsheets` CLI is not installed or not on PATH. "
                "Connect the Google Sheets plugin or use --backend local-json / --backend mcp."
            )
        if not self.sheet_id:
            raise RuntimeError(
                "DIRECTOR_SHEET_ID (--sheet-id) is required when backend='gsheets'."
            )
        proc = subprocess.run(
            ["gsheets", "auth", "status"],
            check=False,
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            detail = (proc.stderr or proc.stdout or "not authenticated").strip()
            raise RuntimeError(
                f"`gsheets` CLI is not authenticated ({detail}). "
                "Reconnect the Google Sheets plugin or use --backend local-json / --backend mcp."
            )

    def _load(self) -> dict[str, Any]:
        if not self.workbook_path.exists():
            return {"requests": {}, "jobs": {}, "verifiers": []}
        raw = json.loads(self.workbook_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"requests": {}, "jobs": {}, "verifiers": []}
        raw.setdefault("requests", {})
        raw.setdefault("jobs", {})
        raw.setdefault("verifiers", [])
        return raw

    def _save(self, data: dict[str, Any]) -> None:
        _atomic_write_json(self.workbook_path, data)

    def _append_mcp_payload(self, tool: str, arguments: dict[str, Any]) -> None:
        existing: list[dict[str, Any]] = []
        if self.mcp_outbox_path.exists():
            loaded = json.loads(self.mcp_outbox_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = loaded
        existing.append(
            {
                "tool": tool,
                "arguments": arguments,
                "created_at": _utc_now_iso(),
            }
        )
        _atomic_write_json(self.mcp_outbox_path, existing)

    @staticmethod
    def _row_values(record: dict[str, Any], columns: list[str]) -> list[str]:
        out: list[str] = []
        for col in columns:
            val = record.get(col)
            out.append("" if val is None else str(val))
        return out

    @staticmethod
    def _parse_gsheets_read_payload(raw_text: str) -> list[list[str]]:
        text = (raw_text or "").strip()
        if not text:
            return []
        parsed = json.loads(text)
        raw_rows: list[Any]
        if isinstance(parsed, list):
            raw_rows = parsed
        elif isinstance(parsed, dict):
            raw_rows = list(
                parsed.get("values")
                or parsed.get("rows")
                or parsed.get("data")
                or []
            )
        else:
            return []
        normalized: list[list[str]] = []
        for row in raw_rows:
            if isinstance(row, list):
                normalized.append(["" if cell is None else str(cell) for cell in row])
        return normalized

    @staticmethod
    def _rows_to_dicts(rows: list[list[str]], expected_columns: list[str]) -> list[dict[str, str]]:
        if not rows:
            return []
        first_clean = [str(c).strip() for c in rows[0]]
        if first_clean and first_clean[0] == expected_columns[0]:
            headers = first_clean
            body = rows[1:]
        else:
            headers = expected_columns
            body = rows
        out: list[dict[str, str]] = []
        for row in body:
            if not row or not any(str(c).strip() for c in row):
                continue
            item: dict[str, str] = {}
            for idx, col in enumerate(headers):
                if col:
                    item[col] = str(row[idx]) if idx < len(row) else ""
            out.append(item)
        return out

    def _run_gsheets_batch(self, ops: list[dict[str, Any]], value_input: str = "RAW") -> str:
        self._ensure_gsheets_ready()
        assert self.sheet_id is not None
        tmp_path: Path | None = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                suffix=".json",
                delete=False,
            ) as handle:
                tmp_path = Path(handle.name)
                json.dump(ops, handle, ensure_ascii=False)
            proc = subprocess.run(
                [
                    "gsheets",
                    "mutate",
                    "batch",
                    self.sheet_id,
                    "-f",
                    str(tmp_path),
                    "--value-input",
                    value_input,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            return proc.stdout
        finally:
            if tmp_path is not None and tmp_path.exists():
                try:
                    tmp_path.unlink()
                except OSError:
                    pass

    def _sync_gsheets_range(self, range_name: str, values: list[list[str]]) -> None:
        self._run_gsheets_batch([{"op": "write", "range": range_name, "data": values}])

    def _sync_gsheets_append(self, tab_name: str, values: list[list[str]]) -> None:
        self._run_gsheets_batch([{"op": "append", "range": f"{tab_name}!A1", "data": values}])

    def _gsheets_read_values(self, range_name: str) -> list[list[str]]:
        self._ensure_gsheets_ready()
        assert self.sheet_id is not None
        proc = subprocess.run(
            ["gsheets", "readonly", "read", self.sheet_id, range_name, "--json"],
            check=True,
            capture_output=True,
            text=True,
        )
        return self._parse_gsheets_read_payload(proc.stdout)

    def _gsheets_find_row(self, tab_name: str, key_val: str) -> int | None:
        rows = self._gsheets_read_values(f"{tab_name}!A:A")
        target = key_val.strip()
        for idx, row in enumerate(rows[1:], start=2):
            if row and str(row[0]).strip() == target:
                return idx
        return None

    def submit_request(self, request_data: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if isinstance(request_data, dict):
            payload.update(request_data)
        payload.update(kwargs)

        req_id = str(payload.get("request_id") or "").strip()
        if not req_id:
            raise ValueError("request_id is required when submitting a request.")

        data = self._load()
        existing = data["requests"].get(req_id, {})
        is_new = req_id not in data["requests"]

        q_raw = payload.get("quality_mode", existing.get("quality_mode", "NORMAL"))
        quality_mode = credit_budget_estimator.normalize_quality_mode(q_raw)

        autonomy_raw = str(payload.get("autonomy_mode", existing.get("autonomy_mode", "FULL_AUTO")) or "FULL_AUTO").strip().upper()
        if autonomy_raw not in AUTONOMY_MODES:
            raise ValueError(f"Invalid autonomy_mode {autonomy_raw!r}; expected one of {sorted(AUTONOMY_MODES)}.")

        plan_raw = str(payload.get("plan_tier", existing.get("plan_tier", "pro")) or "pro").strip().lower()
        if plan_raw not in PLAN_TIERS:
            raise ValueError(f"Invalid plan_tier {plan_raw!r}; expected one of {sorted(PLAN_TIERS)}.")

        max_credits_val = payload.get("max_credits", existing.get("max_credits", None))
        if max_credits_val in ("", None):
            max_credits: int | None = None
        else:
            max_credits = int(max_credits_val)

        merged: dict[str, Any] = {
            **existing,
            **payload,
            "request_id": req_id,
            "timestamp": payload.get("timestamp") or existing.get("timestamp") or _utc_now_iso(),
            "what_i_want": str(payload.get("what_i_want", existing.get("what_i_want", "")) or ""),
            "prompt_notes": str(payload.get("prompt_notes", existing.get("prompt_notes", "")) or ""),
            "asset_or_drive_links": str(payload.get("asset_or_drive_links", existing.get("asset_or_drive_links", "")) or ""),
            "format": str(payload.get("format", existing.get("format", "")) or ""),
            "aspect_ratio": str(payload.get("aspect_ratio", existing.get("aspect_ratio", "9:16")) or "9:16"),
            "quality_mode": quality_mode,
            "autonomy_mode": autonomy_raw,
            "plan_tier": plan_raw,
            "max_credits": max_credits,
            "status": str(payload.get("status", existing.get("status", "QUEUED")) or "QUEUED"),
            "progress": str(payload.get("progress", existing.get("progress", "0%")) or "0%"),
            "credits_used": int(payload.get("credits_used", existing.get("credits_used", 0)) or 0),
            "drive_folder_url": str(payload.get("drive_folder_url", existing.get("drive_folder_url", "")) or ""),
            "final_video_url": str(payload.get("final_video_url", existing.get("final_video_url", "")) or ""),
            "trace_url": str(payload.get("trace_url", existing.get("trace_url", "")) or ""),
            "blocker_reason": str(payload.get("blocker_reason", existing.get("blocker_reason", "")) or ""),
        }

        data["requests"][req_id] = merged
        self._save(data)

        row_vals = self._row_values(merged, REQUEST_COLUMNS)
        if self.backend == "mcp":
            if is_new:
                self._append_mcp_payload(
                    "gsheets_append_rows",
                    {
                        "spreadsheet_id": self.sheet_id or "",
                        "sheet_name": "Requests",
                        "range": "Requests!A:R",
                        "values": [row_vals],
                    },
                )
            else:
                row_idx = list(data["requests"].keys()).index(req_id) + 2
                self._append_mcp_payload(
                    "gsheets_update_range",
                    {
                        "spreadsheet_id": self.sheet_id or "",
                        "sheet_name": "Requests",
                        "range": f"Requests!A{row_idx}:R{row_idx}",
                        "values": [row_vals],
                    },
                )
        elif self.backend == "gsheets":
            live_row_idx = self._gsheets_find_row("Requests", req_id)
            if live_row_idx is not None:
                self._sync_gsheets_range(f"Requests!A{live_row_idx}:R{live_row_idx}", [row_vals])
            else:
                self._sync_gsheets_append("Requests", [row_vals])

        return merged

    def get_request(self, request_id: str) -> dict[str, Any] | None:
        data = self._load()
        req = data["requests"].get(request_id)
        return dict(req) if isinstance(req, dict) else None

    def list_requests(self, status: str | None = None) -> list[dict[str, Any]]:
        data = self._load()
        rows = [dict(r) for r in data["requests"].values() if isinstance(r, dict)]
        if status is not None:
            rows = [r for r in rows if r.get("status") == status]
        return rows

    def upsert_job(self, job_data: dict[str, Any] | None = None, **kwargs: Any) -> dict[str, Any]:
        payload: dict[str, Any] = {}
        if isinstance(job_data, dict):
            payload.update(job_data)
        payload.update(kwargs)

        job_id = str(payload.get("job_id") or "").strip()
        if not job_id:
            raise ValueError("job_id is required when upserting a job.")

        data = self._load()
        existing = data["jobs"].get(job_id, {})
        is_new = job_id not in data["jobs"]

        pkt_raw = payload.get("packet_json", existing.get("packet_json", ""))
        if isinstance(pkt_raw, dict):
            pkt_str = json.dumps(pkt_raw, ensure_ascii=False)
        else:
            pkt_str = str(pkt_raw or "")

        failed_raw = payload.get("failed_rules", existing.get("failed_rules", ""))
        if isinstance(failed_raw, list):
            failed_str = ",".join(str(x) for x in failed_raw)
        else:
            failed_str = str(failed_raw or "")

        merged: dict[str, Any] = {
            **existing,
            **payload,
            "job_id": job_id,
            "request_id": str(payload.get("request_id", existing.get("request_id", "")) or ""),
            "shot_id": str(payload.get("shot_id", existing.get("shot_id", "")) or ""),
            "step": str(payload.get("step", payload.get("stage", existing.get("step", ""))) or ""),
            "attempt": int(payload.get("attempt", existing.get("attempt", 1)) or 1),
            "transport": str(payload.get("transport", existing.get("transport", "")) or ""),
            "status": str(payload.get("status", existing.get("status", "QUEUED")) or "QUEUED"),
            "target_filename": str(payload.get("target_filename", existing.get("target_filename", "")) or ""),
            "upload_folder_url": str(payload.get("upload_folder_url", existing.get("upload_folder_url", "")) or ""),
            "exact_muse_instruction": str(
                payload.get("exact_muse_instruction", existing.get("exact_muse_instruction", "")) or ""
            ),
            "packet_json": pkt_str,
            "returned_file_id": str(payload.get("returned_file_id", existing.get("returned_file_id", "")) or ""),
            "returned_file_url": str(payload.get("returned_file_url", existing.get("returned_file_url", "")) or ""),
            "credits_est": payload.get("credits_est", existing.get("credits_est", "")),
            "verifier_verdict": str(payload.get("verifier_verdict", existing.get("verifier_verdict", "")) or ""),
            "failed_rules": failed_str,
            "blocker_code": str(payload.get("blocker_code", existing.get("blocker_code", "")) or ""),
            "blocker_reason": str(payload.get("blocker_reason", existing.get("blocker_reason", "")) or ""),
            "updated_at": payload.get("updated_at") or _utc_now_iso(),
        }

        data["jobs"][job_id] = merged
        self._save(data)

        row_vals = self._row_values(merged, JOB_COLUMNS)
        if self.backend == "mcp":
            if is_new:
                self._append_mcp_payload(
                    "gsheets_append_rows",
                    {
                        "spreadsheet_id": self.sheet_id or "",
                        "sheet_name": "Jobs",
                        "range": "Jobs!A:S",
                        "values": [row_vals],
                    },
                )
            else:
                row_idx = list(data["jobs"].keys()).index(job_id) + 2
                self._append_mcp_payload(
                    "gsheets_update_range",
                    {
                        "spreadsheet_id": self.sheet_id or "",
                        "sheet_name": "Jobs",
                        "range": f"Jobs!A{row_idx}:S{row_idx}",
                        "values": [row_vals],
                    },
                )
        elif self.backend == "gsheets":
            live_row_idx = self._gsheets_find_row("Jobs", job_id)
            if live_row_idx is not None:
                self._sync_gsheets_range(f"Jobs!A{live_row_idx}:S{live_row_idx}", [row_vals])
            else:
                self._sync_gsheets_append("Jobs", [row_vals])

        return merged

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        data = self._load()
        job = data["jobs"].get(job_id)
        return dict(job) if isinstance(job, dict) else None

    def list_jobs(
        self,
        request_id: str | None = None,
        status: str | None = None,
    ) -> list[dict[str, Any]]:
        data = self._load()
        rows = [dict(j) for j in data["jobs"].values() if isinstance(j, dict)]
        if request_id is not None:
            rows = [j for j in rows if j.get("request_id") == request_id]
        if status is not None:
            rows = [j for j in rows if j.get("status") == status]
        return rows

    def pull_from_gsheets(
        self,
        rules_path: Path | None = None,
        merge_verifiers: bool = False,
    ) -> dict[str, int]:
        """Pull Requests, Jobs, and Verifiers from live Google Sheets into local workbook."""
        self._ensure_gsheets_ready()
        data = self._load()

        req_rows = self._gsheets_read_values("Requests!A:R")
        req_dicts = self._rows_to_dicts(req_rows, REQUEST_COLUMNS)
        requests_pulled = 0
        for item in req_dicts:
            req_id = str(item.get("request_id") or "").strip()
            if not req_id:
                continue
            existing = data["requests"].get(req_id, {})
            q_raw = item.get("quality_mode") or existing.get("quality_mode") or "NORMAL"
            try:
                quality_mode = credit_budget_estimator.normalize_quality_mode(q_raw)
            except ValueError:
                quality_mode = "NORMAL"

            autonomy_raw = str(item.get("autonomy_mode") or existing.get("autonomy_mode") or "FULL_AUTO").strip().upper()
            if autonomy_raw not in AUTONOMY_MODES:
                autonomy_raw = "FULL_AUTO"

            plan_raw = str(item.get("plan_tier") or existing.get("plan_tier") or "pro").strip().lower()
            if plan_raw not in PLAN_TIERS:
                plan_raw = "pro"

            max_cr_str = str(item.get("max_credits") or "").strip()
            max_credits: int | None
            if max_cr_str == "":
                max_credits = None
            else:
                try:
                    max_credits = int(float(max_cr_str))
                except ValueError:
                    max_credits = None

            cr_used_str = str(item.get("credits_used") or "").strip()
            try:
                credits_used = int(float(cr_used_str)) if cr_used_str else 0
            except ValueError:
                credits_used = 0

            data["requests"][req_id] = {
                **existing,
                **item,
                "request_id": req_id,
                "timestamp": item.get("timestamp") or existing.get("timestamp") or _utc_now_iso(),
                "aspect_ratio": item.get("aspect_ratio") or existing.get("aspect_ratio") or "9:16",
                "quality_mode": quality_mode,
                "autonomy_mode": autonomy_raw,
                "plan_tier": plan_raw,
                "max_credits": max_credits,
                "status": item.get("status") or existing.get("status") or "QUEUED",
                "progress": item.get("progress") or existing.get("progress") or "0%",
                "credits_used": credits_used,
            }
            requests_pulled += 1

        job_rows = self._gsheets_read_values("Jobs!A:S")
        job_dicts = self._rows_to_dicts(job_rows, JOB_COLUMNS)
        jobs_pulled = 0
        for item in job_dicts:
            job_id = str(item.get("job_id") or "").strip()
            if not job_id:
                continue
            existing = data["jobs"].get(job_id, {})
            att_str = str(item.get("attempt") or "").strip()
            try:
                attempt = int(float(att_str)) if att_str else int(existing.get("attempt", 1) or 1)
            except ValueError:
                attempt = 1

            cr_est_str = str(item.get("credits_est") or "").strip()
            credits_est: Any = cr_est_str
            if cr_est_str != "":
                try:
                    credits_est = int(float(cr_est_str))
                except ValueError:
                    credits_est = cr_est_str

            data["jobs"][job_id] = {
                **existing,
                **item,
                "job_id": job_id,
                "attempt": attempt,
                "credits_est": credits_est,
                "status": item.get("status") or existing.get("status") or "QUEUED",
            }
            jobs_pulled += 1

        ver_rows = self._gsheets_read_values("Verifiers!A:I")
        ver_dicts = self._rows_to_dicts(ver_rows, VERIFIER_COLUMNS)
        aligned_verifiers: list[dict[str, str]] = []
        for item in ver_dicts:
            rid = str(item.get("rule_id") or "").strip()
            if not rid:
                continue
            aligned_verifiers.append({col: str(item.get(col, "") or "") for col in VERIFIER_COLUMNS})
        if aligned_verifiers:
            data["verifiers"] = aligned_verifiers

        self._save(data)

        verifiers_merged = 0
        if merge_verifiers and aligned_verifiers:
            target_rules = Path(rules_path) if rules_path is not None else (_REPO_ROOT / "verifiers" / "rules.json")
            if _verifiers_mod is not None and hasattr(_verifiers_mod, "import_verifiers_rows"):
                merged_rules = _verifiers_mod.import_verifiers_rows(aligned_verifiers, target_rules)
                verifiers_merged = len(merged_rules)

        return {
            "requests_pulled": requests_pulled,
            "jobs_pulled": jobs_pulled,
            "verifiers_pulled": len(aligned_verifiers),
            "verifiers_merged": verifiers_merged,
        }

    def sync_verifiers_from_rules(
        self,
        rules_path: Path | None = None,
        csv_out_path: Path | None = None,
    ) -> list[dict[str, str]]:
        target_rules = Path(rules_path) if rules_path is not None else (_REPO_ROOT / "verifiers" / "rules.json")
        rows: list[dict[str, str]] = []

        if _verifiers_mod is not None and hasattr(_verifiers_mod, "export_verifiers_rows"):
            raw_rows = _verifiers_mod.export_verifiers_rows(target_rules, include_header=False)
            for item in raw_rows:
                if isinstance(item, dict):
                    rows.append({col: str(item.get(col, "") or "") for col in VERIFIER_COLUMNS})
                else:
                    rows.append(
                        {
                            col: str(item[idx] if idx < len(item) and item[idx] is not None else "")
                            for idx, col in enumerate(VERIFIER_COLUMNS)
                        }
                    )
        else:
            loaded = json.loads(target_rules.read_text(encoding="utf-8"))
            rules_list = loaded.get("rules", []) if isinstance(loaded, dict) else loaded
            for rule in rules_list:
                scope_val = rule.get("scope", "")
                if isinstance(scope_val, list):
                    scope_str = ",".join(str(x) for x in scope_val)
                else:
                    scope_str = str(scope_val or "")
                rows.append(
                    {
                        "rule_id": str(rule.get("rule_id", "")),
                        "status": str(rule.get("status", "active")),
                        "scope": scope_str,
                        "kind": str(rule.get("kind", "rubric")),
                        "title": str(rule.get("title", "")),
                        "check_instruction": str(rule.get("check_instruction", "")),
                        "source_request": str(rule.get("source_request", "")),
                        "user_feedback": str(rule.get("user_feedback", "")),
                        "created_at": str(rule.get("created_at", "")),
                    }
                )

        data = self._load()
        data["verifiers"] = rows
        self._save(data)

        values = [VERIFIER_COLUMNS] + [self._row_values(r, VERIFIER_COLUMNS) for r in rows]
        range_ref = f"Verifiers!A1:I{len(values)}"
        if self.backend == "mcp":
            self._append_mcp_payload(
                "gsheets_update_range",
                {
                    "spreadsheet_id": self.sheet_id or "",
                    "sheet_name": "Verifiers",
                    "range": range_ref,
                    "values": values,
                },
            )
        elif self.backend == "gsheets":
            self._sync_gsheets_range(range_ref, values)

        if csv_out_path is not None:
            import io

            buf = io.StringIO()
            writer = csv.writer(buf, lineterminator="\n")
            writer.writerow(VERIFIER_COLUMNS)
            for row in rows:
                writer.writerow(self._row_values(row, VERIFIER_COLUMNS))
            _atomic_write_text(Path(csv_out_path), buf.getvalue())

        return rows


def _extract_spreadsheet_id(raw_text: str) -> str:
    text = (raw_text or "").strip()
    if not text:
        raise RuntimeError("Empty output from `gsheets mutate create`.")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    if isinstance(parsed, dict):
        for key in ("spreadsheetId", "spreadsheet_id", "id"):
            val = str(parsed.get(key) or "").strip()
            if val:
                return val
        nested = parsed.get("spreadsheet")
        if isinstance(nested, dict):
            for key in ("spreadsheetId", "spreadsheet_id", "id"):
                val = str(nested.get(key) or "").strip()
                if val:
                    return val
    match = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]+)", text)
    if match:
        return match.group(1)
    match_id = re.search(r"\bID:\s*([A-Za-z0-9_-]{12,})", text)
    if match_id:
        return match_id.group(1)
    raise RuntimeError(f"Could not extract spreadsheetId from gsheets create output: {text}")


def _extract_sheet_ids(raw_text: str) -> dict[str, int]:
    parsed = json.loads(raw_text)
    items: list[Any]
    if isinstance(parsed, list):
        items = parsed
    elif isinstance(parsed, dict):
        items = list(parsed.get("sheets") or parsed.get("items") or parsed.get("data") or [])
    else:
        items = []

    sheet_ids: dict[str, int] = {}
    for entry in items:
        if not isinstance(entry, dict):
            continue
        props = entry.get("properties") if isinstance(entry.get("properties"), dict) else entry
        title = str(props.get("title") or props.get("name") or "").strip()
        sid = props.get("sheetId")
        if sid is None:
            sid = props.get("sheet_id")
        if sid is None:
            sid = props.get("id")
        if title and sid is not None:
            sheet_ids[title] = int(sid)
    return sheet_ids


def _load_verifier_table_rows(rules_path: Path | None = None) -> list[list[str]]:
    target_rules = Path(rules_path) if rules_path is not None else (_REPO_ROOT / "verifiers" / "rules.json")
    rows: list[list[str]] = []
    if _verifiers_mod is not None and hasattr(_verifiers_mod, "export_verifiers_rows"):
        raw_rows = _verifiers_mod.export_verifiers_rows(target_rules, include_header=False)
        for item in raw_rows:
            if isinstance(item, dict):
                rows.append([str(item.get(col, "") or "") for col in VERIFIER_COLUMNS])
            else:
                rows.append([str(item[i] if i < len(item) and item[i] is not None else "") for i in range(len(VERIFIER_COLUMNS))])
        return rows

    loaded = json.loads(target_rules.read_text(encoding="utf-8"))
    rules_list = loaded.get("rules", []) if isinstance(loaded, dict) else loaded
    for rule in rules_list:
        scope_val = rule.get("scope", "")
        scope_str = ",".join(str(x) for x in scope_val) if isinstance(scope_val, list) else str(scope_val or "")
        rows.append(
            [
                str(rule.get("rule_id", "")),
                str(rule.get("status", "active")),
                scope_str,
                str(rule.get("kind", "rubric")),
                str(rule.get("title", "")),
                str(rule.get("check_instruction", "")),
                str(rule.get("source_request", "")),
                str(rule.get("user_feedback", "")),
                str(rule.get("created_at", "")),
            ]
        )
    return rows


def bootstrap_google_sheet(
    title: str = "AI Filmmaking Director — Control Sheet",
    rules_path: Path | None = None,
    include_example_request: bool = True,
    existing_sheet_id: str | None = None,
) -> dict[str, Any]:
    """Create (or idempotently configure), seed, format, and validate a live 3-tab Google Sheet."""
    if shutil.which("gsheets") is None:
        raise RuntimeError("`gsheets` CLI is not installed or not on PATH. Connect Google Sheets first.")
    auth_proc = subprocess.run(["gsheets", "auth", "status"], check=False, capture_output=True, text=True)
    if auth_proc.returncode != 0:
        detail = (auth_proc.stderr or auth_proc.stdout or "not authenticated").strip()
        raise RuntimeError(f"`gsheets` CLI is not authenticated ({detail}).")

    sheet_id = (existing_sheet_id or "").strip()
    if not sheet_id:
        create_proc = subprocess.run(
            ["gsheets", "mutate", "create", "--title", title, "--json"],
            check=True,
            capture_output=True,
            text=True,
        )
        sheet_id = _extract_spreadsheet_id(create_proc.stdout)

    list_proc = subprocess.run(
        ["gsheets", "readonly", "list-sheets", sheet_id, "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    sheet_ids = _extract_sheet_ids(list_proc.stdout)

    if "Requests" not in sheet_ids:
        if "Sheet1" in sheet_ids:
            subprocess.run(
                ["gsheets", "mutate", "rename-sheet", sheet_id, "--sheet-id", str(sheet_ids["Sheet1"]), "--title", "Requests"],
                check=True,
                capture_output=True,
                text=True,
            )
        elif sheet_ids:
            first_sid = str(next(iter(sheet_ids.values())))
            subprocess.run(
                ["gsheets", "mutate", "rename-sheet", sheet_id, "--sheet-id", first_sid, "--title", "Requests"],
                check=True,
                capture_output=True,
                text=True,
            )
        else:
            subprocess.run(
                ["gsheets", "mutate", "add-sheet", sheet_id, "--title", "Requests"],
                check=True,
                capture_output=True,
                text=True,
            )

    if "Jobs" not in sheet_ids:
        subprocess.run(
            ["gsheets", "mutate", "add-sheet", sheet_id, "--title", "Jobs"],
            check=True,
            capture_output=True,
            text=True,
        )
    if "Verifiers" not in sheet_ids:
        subprocess.run(
            ["gsheets", "mutate", "add-sheet", sheet_id, "--title", "Verifiers"],
            check=True,
            capture_output=True,
            text=True,
        )

    list_proc = subprocess.run(
        ["gsheets", "readonly", "list-sheets", sheet_id, "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    sheet_ids = _extract_sheet_ids(list_proc.stdout)
    for tab in ("Requests", "Jobs", "Verifiers"):
        if tab not in sheet_ids:
            raise RuntimeError(f"Expected tab {tab!r} after sheet setup; got {sheet_ids!r}")

    req_values: list[list[str]] = [REQUEST_COLUMNS]
    if include_example_request:
        example_csv = _REPO_ROOT / "templates" / "sheets" / "01_Requests.csv"
        added = False
        if example_csv.is_file():
            with example_csv.open("r", encoding="utf-8", newline="") as fh:
                csv_rows = list(csv.reader(fh))
            if len(csv_rows) >= 2 and len(csv_rows[1]) == len(REQUEST_COLUMNS):
                req_values.append(csv_rows[1])
                added = True
        if not added:
            req_values.append(
                [
                    "REQ-EXAMPLE-001",
                    _utc_now_iso(),
                    "15s vertical skincare UGC reel",
                    "Hook in first 2s; keep top 14% and bottom 35% clear.",
                    "https://drive.google.com/drive/folders/135Vtvsbq27QE2IQqVmfBps87P8yDOr9U",
                    "ugc",
                    "9:16",
                    "NORMAL",
                    "FULL_AUTO",
                    "pro",
                    "",
                    "QUEUED",
                    "0%",
                    "0",
                    "",
                    "",
                    "",
                    "",
                ]
            )

    verifier_rows = _load_verifier_table_rows(rules_path=rules_path)
    ver_values: list[list[str]] = [VERIFIER_COLUMNS] + verifier_rows
    ops = [
        {"op": "write", "range": f"Requests!A1:R{len(req_values)}", "data": req_values},
        {"op": "write", "range": "Jobs!A1:S1", "data": [JOB_COLUMNS]},
        {"op": "write", "range": f"Verifiers!A1:I{len(ver_values)}", "data": ver_values},
    ]

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".json", delete=False) as handle:
            tmp_path = Path(handle.name)
            json.dump(ops, handle, ensure_ascii=False)
        subprocess.run(
            ["gsheets", "mutate", "batch", sheet_id, "-f", str(tmp_path), "--value-input", "RAW"],
            check=True,
            capture_output=True,
            text=True,
        )
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass

    tab_col_counts = {
        "Requests": len(REQUEST_COLUMNS),
        "Jobs": len(JOB_COLUMNS),
        "Verifiers": len(VERIFIER_COLUMNS),
    }
    for tab_name, col_count in tab_col_counts.items():
        sid = str(sheet_ids[tab_name])
        subprocess.run(
            [
                "gsheets",
                "mutate",
                "format",
                sheet_id,
                "--sheet-id",
                sid,
                "--start-row",
                "0",
                "--end-row",
                "1",
                "--start-col",
                "0",
                "--end-col",
                str(col_count),
                "--bold",
                "--bg-color",
                "#1F2937",
                "--fg-color",
                "#FFFFFF",
                "--wrap",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        subprocess.run(
            ["gsheets", "mutate", "freeze", sheet_id, "--sheet-id", sid, "--rows", "1"],
            check=True,
            capture_output=True,
            text=True,
        )

    validations = [
        ("Requests!G2:G200", "9:16,16:9,1:1,4:3"),
        ("Requests!H2:H200", "NORMAL,HQ,ULTRA_4K"),
        ("Requests!I2:I200", "FULL_AUTO,SEMI_AUTO,SAFE"),
        ("Requests!J2:J200", "free,plus,pro,ultra"),
    ]
    for v_range, v_values in validations:
        subprocess.run(
            ["gsheets", "mutate", "data-validation", sheet_id, "--range", v_range, "--values", v_values],
            check=True,
            capture_output=True,
            text=True,
        )

    return {
        "spreadsheet_id": sheet_id,
        "url": f"https://docs.google.com/spreadsheets/d/{sheet_id}/edit",
        "tabs": sheet_ids,
        "verifiers_seeded": len(verifier_rows),
    }


def bootstrap_drive_root(
    folder_name: str = "AI Filmmaking Director — Productions",
    parent_id: str | None = None,
) -> dict[str, Any]:
    """Find an existing writable Drive root folder or create one in My Drive."""
    if shutil.which("gdrive") is None:
        raise RuntimeError("`gdrive` CLI not found on PATH. Connect Google Drive plugin first.")

    search_proc = subprocess.run(
        ["gdrive", "readonly", "search", "--name-exact", folder_name, "--type", "folder", "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    raw_search = search_proc.stdout.strip()
    candidates: list[dict[str, Any]] = []
    if raw_search:
        parsed = json.loads(raw_search)
        if isinstance(parsed, list):
            candidates = [c for c in parsed if isinstance(c, dict)]
        elif isinstance(parsed, dict):
            candidates = [c for c in (parsed.get("files") or parsed.get("items") or []) if isinstance(c, dict)]

    bus = DriveBus(root_id=DEFAULT_DRIVE_ROOT_ID, dry_run=False)
    for cand in candidates:
        cid = str(cand.get("id") or "").strip()
        if not cid:
            continue
        if parent_id:
            parents = [str(p) for p in (cand.get("parents") or [])]
            if parents and parent_id not in parents:
                continue
        caps = bus.capabilities(cid)
        if caps.get("canAddChildren"):
            return {
                "folder_id": cid,
                "name": str(cand.get("name") or folder_name),
                "url": f"https://drive.google.com/drive/folders/{cid}",
                "created": False,
            }

    mkdir_cmd = ["gdrive", "mutate", "mkdir", folder_name, "--json"]
    if parent_id:
        mkdir_cmd = ["gdrive", "mutate", "mkdir", folder_name, "--parent", parent_id, "--json"]
    create_proc = subprocess.run(mkdir_cmd, check=True, capture_output=True, text=True)
    fid = _extract_drive_id(create_proc.stdout)
    if not fid:
        raise RuntimeError(f"Could not extract Drive folder ID from output: {create_proc.stdout}")
    return {
        "folder_id": fid,
        "name": folder_name,
        "url": f"https://drive.google.com/drive/folders/{fid}",
        "created": True,
    }


def append_decision(
    tsv_path: Path,
    request_id: str = "",
    decision: str = "",
    reason: str = "",
    *,
    shot_id: str = "",
    job_id: str = "",
    actor: str = "antigravity",
    timestamp: str | None = None,
) -> Path:
    """Append a tab/newline-sanitized decision log entry to `decisions.tsv`."""
    target = Path(tsv_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not target.exists() or target.stat().st_size == 0

    fields = [
        _sanitize_tsv(timestamp or _utc_now_iso()),
        _sanitize_tsv(request_id),
        _sanitize_tsv(shot_id),
        _sanitize_tsv(job_id),
        _sanitize_tsv(actor),
        _sanitize_tsv(decision),
        _sanitize_tsv(reason),
    ]
    with target.open("a", encoding="utf-8") as handle:
        if needs_header:
            handle.write("timestamp\trequest_id\tshot_id\tjob_id\tactor\tdecision\treason\n")
        handle.write("\t".join(fields) + "\n")
    return target


def write_run_trace(
    trace_path: Path,
    *,
    request_row: dict[str, Any] | None,
    resources: list[Any] | dict[str, Any] | None,
    prompts: list[Any] | None,
    jobs: list[dict[str, Any]] | None,
    verifier_reports: list[dict[str, Any]] | None,
    feedback_notes: list[Any] | str | None,
) -> Path:
    """Write a complete human-readable `run_trace.md` with all 6 audit sections."""
    lines: list[str] = []
    req = request_row or {}
    req_id = req.get("request_id") or "UNKNOWN"
    lines.append(f"# Production Run Trace — `{req_id}`")
    lines.append("")
    lines.append(f"_Updated: {_utc_now_iso()}_")
    lines.append("")

    # 1. Form Input
    lines.append("## 1. Form Input")
    if req:
        for key in REQUEST_COLUMNS:
            if key in req:
                lines.append(f"- **{key}:** {req.get(key) if req.get(key) not in (None, '') else '(none)'}")
    else:
        lines.append("- No request row recorded.")
    lines.append("")

    # 2. Resources Searched & Used
    lines.append("## 2. Resources Searched & Used")
    if isinstance(resources, dict):
        for k, v in resources.items():
            lines.append(f"- **{k}:** {v}")
    elif resources:
        for item in resources:
            if isinstance(item, dict):
                name = item.get("name") or item.get("file_id") or item.get("path") or "resource"
                status = item.get("status") or item.get("action") or "inspected"
                notes = item.get("notes") or item.get("url") or ""
                lines.append(f"- `{name}` ({status}){f': {notes}' if notes else ''}")
            else:
                lines.append(f"- {item}")
    else:
        lines.append("- No resources recorded.")
    lines.append("")

    # 3. Generated Stills & Prompts Sent
    lines.append("## 3. Generated Stills & Prompts Sent")
    if prompts:
        for idx, item in enumerate(prompts, start=1):
            if isinstance(item, dict):
                label = item.get("shot_id") or item.get("job_id") or item.get("label") or f"Item {idx}"
                model = item.get("model") or ""
                prompt_text = item.get("prompt") or item.get("text") or ""
                lines.append(f"### {idx}. {label}{f' (`{model}`)' if model else ''}")
                if item.get("still_path") or item.get("asset_path"):
                    lines.append(f"- **Asset:** `{item.get('still_path') or item.get('asset_path')}`")
                if prompt_text:
                    lines.append("```text")
                    lines.append(str(prompt_text))
                    lines.append("```")
            else:
                lines.append(f"- {item}")
    else:
        lines.append("- No stills or prompts recorded.")
    lines.append("")

    # 4. Muse Handoffs & Returned Assets
    lines.append("## 4. Muse Handoffs & Returned Assets")
    if jobs:
        lines.append("| Job ID | Shot | Step | Attempt | Transport | Status | Target File | Returned URL | Blocker |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for j in jobs:
            blocker = f"{j.get('blocker_code', '')} {j.get('blocker_reason', '')}".strip()
            lines.append(
                f"| `{j.get('job_id', '')}` | `{j.get('shot_id', '')}` | `{j.get('step', '')}` | "
                f"{j.get('attempt', '')} | `{j.get('transport', '')}` | `{j.get('status', '')}` | "
                f"`{j.get('target_filename', '')}` | {j.get('returned_file_url', '') or '-'} | {blocker or '-'} |"
            )
    else:
        lines.append("- No Muse jobs recorded.")
    lines.append("")

    # 5. Verifier Results
    lines.append("## 5. Verifier Results")
    if verifier_reports:
        for idx, rep in enumerate(verifier_reports, start=1):
            verdict = rep.get("overall_verdict") or rep.get("verdict") or "UNKNOWN"
            target = rep.get("job_id") or rep.get("file_path") or f"Report {idx}"
            lines.append(f"- **{target}:** `{verdict}`")
            for res in rep.get("results", []):
                if isinstance(res, dict):
                    rid = res.get("rule_id", "")
                    rv = res.get("verdict", "")
                    msg = res.get("message") or res.get("detail") or ""
                    lines.append(f"  - `{rid}` -> `{rv}`{f': {msg}' if msg else ''}")
    else:
        lines.append("- No verifier reports recorded.")
    lines.append("")

    # 6. Post-Review Feedback Notes
    lines.append("## 6. Post-Review Feedback Notes")
    if isinstance(feedback_notes, str):
        lines.append(f"- {feedback_notes}" if feedback_notes.strip() else "- None.")
    elif feedback_notes:
        for note in feedback_notes:
            if isinstance(note, dict):
                rule_id = note.get("promoted_rule_id") or note.get("rule_id") or ""
                fb = note.get("feedback") or note.get("note") or str(note)
                lines.append(f"- {fb}{f' (promoted `{rule_id}`)' if rule_id else ''}")
            else:
                lines.append(f"- {note}")
    else:
        lines.append("- None.")
    lines.append("")

    return _atomic_write_text(Path(trace_path), "\n".join(lines))


def enqueue_and_dispatch(
    store: WorkbookStore,
    packet: dict[str, Any],
    *,
    upload_folder_url: str = "",
    transports: list[str] | None = None,
    state_dir: Path | None = None,
    tsv_path: Path | None = None,
    env: dict[str, str] | os._Environ[str] | None = None,
) -> dict[str, Any]:
    """Lint and dispatch `packet` via `muse_relay`, persist job in `store`, and log decision."""
    pkt = dict(packet)
    request_id = str(pkt.get("request_id") or "REQ-DEFAULT")
    shot_id = str(pkt.get("shot_id") or "S01")
    stage = str(pkt.get("stage") or pkt.get("step") or "video_draft")
    attempt = int(pkt.get("attempt") or 1)
    job_id = str(pkt.get("job_id") or f"{request_id}_{shot_id}_{stage}_a{attempt}")
    pkt["job_id"] = job_id

    eff_state_dir = Path(state_dir) if state_dir is not None else store.state_dir
    dispatch_res = muse_relay.dispatch_job(
        pkt,
        upload_folder_url=upload_folder_url,
        transports=transports,
        state_dir=eff_state_dir,
        env=env,
    )

    if dispatch_res.get("dispatched"):
        job_record = store.upsert_job(
            {
                "job_id": job_id,
                "request_id": request_id,
                "shot_id": shot_id,
                "step": stage,
                "attempt": attempt,
                "transport": dispatch_res.get("transport_used", ""),
                "status": "READY_FOR_MUSE",
                "target_filename": str(pkt.get("target_filename") or ""),
                "upload_folder_url": upload_folder_url or str(pkt.get("upload_folder_url") or ""),
                "exact_muse_instruction": dispatch_res.get("instruction", ""),
                "packet_json": json.dumps(pkt, ensure_ascii=False),
                "credits_est": dispatch_res.get("lint", {}).get("estimated_credits", ""),
                "blocker_code": "",
                "blocker_reason": "",
            }
        )
        decision = f"dispatch:{dispatch_res.get('transport_used')}"
        reason = f"target={pkt.get('target_filename', '')}"
    else:
        lint_errors = dispatch_res.get("lint", {}).get("errors", [])
        bcode = str(dispatch_res.get("blocker_code") or "LINT_ERROR")
        breason = "; ".join(str(e) for e in lint_errors) if lint_errors else str(dispatch_res.get("error") or "Dispatch blocked")
        job_record = store.upsert_job(
            {
                "job_id": job_id,
                "request_id": request_id,
                "shot_id": shot_id,
                "step": stage,
                "attempt": attempt,
                "transport": "",
                "status": "BLOCKED",
                "target_filename": str(pkt.get("target_filename") or ""),
                "upload_folder_url": upload_folder_url or str(pkt.get("upload_folder_url") or ""),
                "exact_muse_instruction": "",
                "packet_json": json.dumps(pkt, ensure_ascii=False),
                "credits_est": dispatch_res.get("lint", {}).get("estimated_credits", ""),
                "blocker_code": bcode,
                "blocker_reason": breason,
            }
        )
        decision = f"blocked:{bcode}"
        reason = breason

    if tsv_path is not None:
        append_decision(
            tsv_path,
            request_id=request_id,
            shot_id=shot_id,
            job_id=job_id,
            decision=decision,
            reason=reason,
        )

    return {**dispatch_res, "job": job_record}


def record_muse_return(
    store: WorkbookStore,
    job_id: str,
    *,
    file_id: str | None = None,
    file_url: str | None = None,
    credits_actual: int | None = None,
    blocker_code: str | None = None,
    blocker_reason: str | None = None,
) -> dict[str, Any]:
    """Record Muse asset return (`ASSET_READY`) or blocker (`BLOCKED` on job + parent request)."""
    existing = store.get_job(job_id)
    if existing is None:
        raise KeyError(f"Unknown job_id: {job_id!r}")

    request_id = str(existing.get("request_id") or "")
    updates: dict[str, Any] = {"job_id": job_id}
    if credits_actual is not None:
        updates["credits_actual"] = int(credits_actual)

    if blocker_code:
        code = str(blocker_code).strip().upper()
        reason = str(blocker_reason or code)
        updates.update(
            {
                "status": "BLOCKED",
                "blocker_code": code,
                "blocker_reason": reason,
            }
        )
        updated_job = store.upsert_job(updates)
        if request_id and store.get_request(request_id) is not None:
            store.submit_request(
                {
                    "request_id": request_id,
                    "status": "BLOCKED",
                    "blocker_reason": f"{code}: {reason}",
                }
            )
    else:
        if blocker_reason is not None:
            kept_reason = str(blocker_reason)
        elif "flow.google.com" in str(existing.get("blocker_reason") or ""):
            kept_reason = str(existing.get("blocker_reason") or "")
        else:
            kept_reason = ""
        updates.update(
            {
                "status": "ASSET_READY",
                "returned_file_id": file_id if file_id is not None else existing.get("returned_file_id", ""),
                "returned_file_url": file_url if file_url is not None else existing.get("returned_file_url", ""),
                "blocker_code": "",
                "blocker_reason": kept_reason,
            }
        )
        updated_job = store.upsert_job(updates)

    if credits_actual is not None and request_id and store.get_request(request_id) is not None:
        req_jobs = store.list_jobs(request_id=request_id)
        total_credits = sum(
            int(j.get("credits_actual") or 0)
            for j in req_jobs
            if j.get("credits_actual") not in (None, "")
        )
        store.submit_request({"request_id": request_id, "credits_used": total_credits})

    return updated_job


def _derive_upscale_filename(orig_name: str, draft_res: str, target_res: str) -> str:
    clean = (orig_name or "output.mp4").strip()
    p = Path(clean)
    stem = p.stem or "output"
    suffix = p.suffix or ".mp4"
    pattern = re.compile(re.escape(f"_{draft_res}"), re.IGNORECASE)
    if pattern.search(stem):
        new_stem = pattern.sub(f"_{target_res}", stem, count=1)
    else:
        new_stem = f"{stem}_{target_res}"
    return f"{new_stem}{suffix}"


def complete_verification(
    store: WorkbookStore,
    job_id: str,
    *,
    report: dict[str, Any],
    base_packet: dict[str, Any],
    max_attempts: int = 2,
) -> dict[str, Any]:
    """Process a verifier report: promote to upscale/DONE, request retry, or block."""
    job = store.get_job(job_id)
    if job is None:
        raise KeyError(f"Unknown job_id: {job_id!r}")

    pkt: dict[str, Any] = {}
    if job.get("packet_json"):
        try:
            loaded_pkt = json.loads(str(job["packet_json"]))
            if isinstance(loaded_pkt, dict):
                pkt.update(loaded_pkt)
        except json.JSONDecodeError:
            pass
    pkt.update(base_packet or {})

    request_id = str(job.get("request_id") or pkt.get("request_id") or "")
    attempt = int(job.get("attempt") or pkt.get("attempt") or 1)
    verdict = str(report.get("overall_verdict") or report.get("verdict") or "").strip().upper()

    failed_rules_list: list[str] = []
    if isinstance(report.get("failed_rules"), list):
        failed_rules_list.extend(str(x) for x in report["failed_rules"] if str(x))
    if isinstance(report.get("blocked_rules"), list):
        for x in report["blocked_rules"]:
            xs = str(x)
            if xs and xs not in failed_rules_list:
                failed_rules_list.append(xs)
    if not failed_rules_list and isinstance(report.get("results"), list):
        failed_rules_list = [
            str(r.get("rule_id"))
            for r in report["results"]
            if isinstance(r, dict) and str(r.get("verdict", "")).upper() in {"FAIL", "BLOCKED"}
        ]
    failed_str = ",".join(failed_rules_list)

    if verdict == "PASS":
        captured_flow_url = ""
        for raw_candidate in (
            job.get("flow_project_url"),
            job.get("blocker_reason"),
            pkt.get("flow_project_url"),
            pkt.get("source_clip"),
        ):
            m_flow = re.search(r"https://flow\.google\.com/[^\s`'\"),>]+", str(raw_candidate or ""))
            if m_flow:
                captured_flow_url = m_flow.group(0)
                break

        store.upsert_job(
            {
                "job_id": job_id,
                "status": "DONE",
                "verifier_verdict": "PASS",
                "failed_rules": "",
                "blocker_code": "",
                "blocker_reason": "",
            }
        )
        stage = str(pkt.get("stage") or job.get("step") or "")
        if stage == "video_draft":
            req_row = store.get_request(request_id) if request_id else None
            quality_mode = str(pkt.get("quality_mode") or (req_row or {}).get("quality_mode") or "NORMAL")
            model = str(pkt.get("model") or "omni")
            plan = str(pkt.get("plan_tier") or pkt.get("plan") or (req_row or {}).get("plan_tier") or "pro")
            draft_res, upscale_target = credit_budget_estimator.resolve_ladder(quality_mode, model, plan)
            if upscale_target != "none":
                next_job_id = f"{job_id}_upscale"
                orig_target_name = str(pkt.get("target_filename") or job.get("target_filename") or "output.mp4")
                next_filename = _derive_upscale_filename(
                    orig_target_name,
                    draft_res,
                    upscale_target,
                )
                base_clean = {k: v for k, v in pkt.items() if k != "references"}
                next_packet = {
                    **base_clean,
                    "job_id": next_job_id,
                    "request_id": request_id,
                    "shot_id": str(pkt.get("shot_id") or job.get("shot_id") or ""),
                    "stage": "video_upscale",
                    "resolution": upscale_target,
                    "res": upscale_target,
                    "source_res": draft_res,
                    "upscale_to": upscale_target,
                    "upscale": upscale_target,
                    "attempt": 1,
                    "target_filename": next_filename,
                    "source_file_id": job.get("returned_file_id", ""),
                    "source_file_url": job.get("returned_file_url", ""),
                    "flow_project_url": captured_flow_url,
                    "source_clip": captured_flow_url or f"Flow project '{request_id}' ({orig_target_name})",
                }
                next_job = store.upsert_job(
                    {
                        "job_id": next_job_id,
                        "request_id": request_id,
                        "shot_id": str(next_packet.get("shot_id") or ""),
                        "step": "video_upscale",
                        "stage": "video_upscale",
                        "resolution": upscale_target,
                        "source_res": draft_res,
                        "upscale_to": upscale_target,
                        "attempt": 1,
                        "status": "QUEUED",
                        "target_filename": next_filename,
                        "upload_folder_url": str(job.get("upload_folder_url") or ""),
                        "packet_json": json.dumps(next_packet, ensure_ascii=False),
                    }
                )
                return {"action": "upscale_queued", "next_job": next_job}
        return {"action": "done", "next_job": None}

    if verdict == "FAIL":
        if attempt < max_attempts:
            store.upsert_job(
                {
                    "job_id": job_id,
                    "status": "FAIL",
                    "verifier_verdict": "FAIL",
                    "failed_rules": failed_str,
                    "blocker_code": "",
                    "blocker_reason": "",
                }
            )
            return {"action": "retry", "next_attempt": attempt + 1}

        reason = f"Exceeded max attempts ({max_attempts}) after verifier FAIL ({failed_str or 'no rules listed'})"
        store.upsert_job(
            {
                "job_id": job_id,
                "status": "BLOCKED",
                "verifier_verdict": "FAIL",
                "failed_rules": failed_str,
                "blocker_code": "TWO_ATTEMPT_LIMIT",
                "blocker_reason": reason,
            }
        )
        if request_id and store.get_request(request_id) is not None:
            store.submit_request(
                {
                    "request_id": request_id,
                    "status": "BLOCKED",
                    "blocker_reason": f"TWO_ATTEMPT_LIMIT: {reason}",
                }
            )
        return {"action": "blocked", "blocker_code": "TWO_ATTEMPT_LIMIT"}

    # Verdict == BLOCKED (or unrecognized -> fail closed)
    reason = str(report.get("summary") or f"Verifier returned {verdict or 'BLOCKED'}")
    store.upsert_job(
        {
            "job_id": job_id,
            "status": "BLOCKED",
            "verifier_verdict": verdict or "BLOCKED",
            "failed_rules": failed_str,
            "blocker_code": "VERIFIER_FAILED",
            "blocker_reason": reason,
        }
    )
    if request_id and store.get_request(request_id) is not None:
        store.submit_request(
            {
                "request_id": request_id,
                "status": "BLOCKED",
                "blocker_reason": f"VERIFIER_FAILED: {reason}",
            }
        )
    return {"action": "blocked", "blocker_code": "VERIFIER_FAILED"}


def pause_request(
    store: WorkbookStore,
    request_id: str,
    state_dir: Path,
    note: str = "",
) -> dict[str, Any]:
    """Pause queued/ready jobs and parent request, writing `<state_dir>/<request_id>/RESUME.md`."""
    req = store.get_request(request_id)
    if req is None:
        req = store.submit_request({"request_id": request_id, "status": "PAUSED", "blocker_reason": note or "Paused"})
    else:
        req = store.submit_request({"request_id": request_id, "status": "PAUSED", "blocker_reason": note or "Paused"})

    paused_job_ids: list[str] = []
    completed_jobs: list[dict[str, Any]] = []
    for job in store.list_jobs(request_id=request_id):
        st = str(job.get("status") or "")
        if st in {"QUEUED", "READY_FOR_MUSE"}:
            store.upsert_job(
                {
                    "job_id": job["job_id"],
                    "status": "PAUSED",
                    "blocker_code": "MANUAL_PAUSE",
                    "blocker_reason": note or "Paused manually",
                }
            )
            paused_job_ids.append(str(job["job_id"]))
        elif st in {"DONE", "PASS"}:
            completed_jobs.append(job)

    resume_path = Path(state_dir) / _safe_slug(request_id, "REQ-DEFAULT") / "RESUME.md"
    lines = [
        f"# Resume Notes — `{request_id}`",
        "",
        f"- **Paused At:** `{_utc_now_iso()}`",
        f"- **Note:** {note or '(none)'}",
        f"- **Completed Jobs:** {', '.join(j['job_id'] for j in completed_jobs) or '(none)'}",
        f"- **Paused Jobs:** {', '.join(paused_job_ids) or '(none)'}",
        "",
        "## Next Action on Pickup",
        "```bash",
        f"python3 scripts/workspace_sync.py pickup --request {request_id}",
        "```",
        "",
    ]
    _atomic_write_text(resume_path, "\n".join(lines))
    return {
        "request_id": request_id,
        "status": "PAUSED",
        "paused_jobs": paused_job_ids,
        "resume_path": str(resume_path),
    }


def pickup_request(
    store: WorkbookStore,
    request_id: str,
    state_dir: Path,
    decisions_tsv: Path | None = None,
) -> dict[str, Any]:
    """Assemble full recovery state for resuming a paused or in-flight request."""
    req = store.get_request(request_id)
    jobs = store.list_jobs(request_id=request_id)

    completed_jobs = [j for j in jobs if j.get("status") in {"DONE", "PASS"}]
    pending_jobs = [
        j for j in jobs if j.get("status") in {"QUEUED", "READY_FOR_MUSE", "IN_PROGRESS", "ASSET_READY", "PAUSED"}
    ]
    blocked_jobs = [j for j in jobs if j.get("status") in {"BLOCKED", "FAIL"}]

    recent_decisions: list[dict[str, str]] = []
    tsv_candidate = Path(decisions_tsv) if decisions_tsv is not None else (Path(state_dir) / _safe_slug(request_id, "REQ-DEFAULT") / "decisions.tsv")
    if not tsv_candidate.exists() and decisions_tsv is None:
        fallback_tsv = Path(state_dir) / "decisions.tsv"
        if fallback_tsv.exists():
            tsv_candidate = fallback_tsv
    if tsv_candidate.is_file():
        with tsv_candidate.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            for row in reader:
                if not row.get("request_id") or row.get("request_id") == request_id:
                    recent_decisions.append(dict(row))
        recent_decisions = recent_decisions[-20:]

    resume_path = Path(state_dir) / _safe_slug(request_id, "REQ-DEFAULT") / "RESUME.md"
    resume_note = resume_path.read_text(encoding="utf-8") if resume_path.is_file() else ""

    return {
        "request": req,
        "completed_jobs": completed_jobs,
        "pending_jobs": pending_jobs,
        "blocked_jobs": blocked_jobs,
        "recent_decisions": recent_decisions,
        "resume_note": resume_note,
    }


def _load_json_arg(path_str: str) -> Any:
    if path_str == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(path_str).read_text(encoding="utf-8")
    return json.loads(raw)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AI Filmmaking Director workspace sync & workbook orchestrator.")
    parser.add_argument("--dry-run", action="store_true", help="Preview Drive/sheet operations without mutating Drive.")
    parser.add_argument("--state-dir", type=Path, default=None)
    parser.add_argument(
        "--backend",
        choices=["local-json", "gsheets", "mcp"],
        default=None,
    )
    parser.add_argument("--sheet-id", default=None)
    parser.add_argument("--drive-root-id", default=None)
    parser.add_argument("--env-file", type=Path, default=None, help="Optional explicit .env file path.")

    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init-request", help="Submit or initialize a production request row.")
    p_init.add_argument("--request", "--request-id", dest="request_id", required=True)
    p_init.add_argument("--what-i-want", default="")
    p_init.add_argument("--prompt-notes", default="")
    p_init.add_argument("--assets", default="")
    p_init.add_argument("--format", dest="fmt", default="")
    p_init.add_argument("--aspect-ratio", default="9:16")
    p_init.add_argument("--quality-mode", default=None)
    p_init.add_argument("--autonomy-mode", default=None)
    p_init.add_argument("--plan-tier", default=None)
    p_init.add_argument("--max-credits", type=int, default=None)

    p_drive = sub.add_parser("ensure-drive", help="Ensure Drive production folder tree exists.")
    p_drive.add_argument("--request", "--request-id", dest="request_id", required=True)
    p_drive.add_argument("--manifest", type=Path, default=None)
    p_drive.add_argument("--dry-run", action="store_true", default=argparse.SUPPRESS)

    p_disp = sub.add_parser("dispatch-job", help="Lint, dispatch via muse_relay, and record job in workbook.")
    p_disp.add_argument("--packet", required=True, help="JSON file or '-' for stdin.")
    p_disp.add_argument("--upload-folder-url", default="")
    p_disp.add_argument("--transports", default="")
    p_disp.add_argument("--tsv", type=Path, default=None)

    p_ret = sub.add_parser("record-return", help="Record Muse returned Drive asset or blocker code.")
    p_ret.add_argument("--job-id", required=True)
    p_ret.add_argument("--file-id", default=None)
    p_ret.add_argument("--file-url", default=None)
    p_ret.add_argument("--credits-actual", type=int, default=None)
    p_ret.add_argument("--blocker-code", default=None)
    p_ret.add_argument("--blocker-reason", default=None)

    p_ver = sub.add_parser("verify-job", help="Record verifier report and promote/retry/block job.")
    p_ver.add_argument("--job-id", required=True)
    p_ver.add_argument("--report", required=True, help="JSON verifier report file or '-'")
    p_ver.add_argument("--packet", default="", help="Optional base packet JSON file.")
    p_ver.add_argument("--max-attempts", type=int, default=2)

    p_trace = sub.add_parser("write-trace", help="Write logs/run_trace.md from workbook + optional artifact JSONs.")
    p_trace.add_argument("--request", "--request-id", dest="request_id", required=True)
    p_trace.add_argument("--out", type=Path, required=True)
    p_trace.add_argument("--resources", type=Path, default=None)
    p_trace.add_argument("--prompts", type=Path, default=None)
    p_trace.add_argument("--reports", type=Path, default=None)
    p_trace.add_argument("--notes", type=Path, default=None)

    p_pause = sub.add_parser("pause", help="Pause request and active queued/ready jobs with RESUME.md.")
    p_pause.add_argument("--request", "--request-id", dest="request_id", required=True)
    p_pause.add_argument("--note", default="")

    p_pick = sub.add_parser("pickup", help="Load recovery summary for a request.")
    p_pick.add_argument("--request", "--request-id", dest="request_id", required=True)
    p_pick.add_argument("--decisions-tsv", type=Path, default=None)

    p_stat = sub.add_parser("status", help="Show current workbook requests and jobs status.")
    p_stat.add_argument("--request", "--request-id", dest="request_id", default=None)

    p_syncv = sub.add_parser("sync-verifiers", help="Sync verifiers/rules.json into workbook & optional CSV.")
    p_syncv.add_argument("--rules", type=Path, default=_REPO_ROOT / "verifiers" / "rules.json")
    p_syncv.add_argument("--csv-out", type=Path, default=None)

    p_pull = sub.add_parser("pull-sheet", help="Pull Requests, Jobs, and Verifiers from live Google Sheets.")
    p_pull.add_argument("--rules", type=Path, default=_REPO_ROOT / "verifiers" / "rules.json")
    p_pull.add_argument("--merge-verifiers", action="store_true", help="Merge sheet verifier toggles/additions into rules.json.")

    p_boot = sub.add_parser("bootstrap-sheet", help="Create, structure, seed, format, and validate a live 3-tab Google Sheet.")
    p_boot.add_argument("--title", default="AI Filmmaking Director — Control Sheet")
    p_boot.add_argument("--rules", type=Path, default=_REPO_ROOT / "verifiers" / "rules.json")
    p_boot.add_argument("--no-example", action="store_true", help="Omit REQ-EXAMPLE-001 sample row from Requests.")
    p_boot.add_argument("--existing-sheet-id", default=None, help="Configure an existing spreadsheet ID instead of creating a new one.")

    p_bdrive = sub.add_parser("bootstrap-drive", help="Create or reuse a writable Google Drive productions folder.")
    p_bdrive.add_argument("--name", default="AI Filmmaking Director — Productions")
    p_bdrive.add_argument("--parent-id", default=None, help="Optional parent Drive folder ID (default: My Drive root).")

    args = parser.parse_args(argv)
    eff_env = load_dotenv(args.env_file)
    eff_env.update(os.environ)

    state_dir = args.state_dir if args.state_dir is not None else Path(eff_env.get("DIRECTOR_STATE_DIR") or ".director_state")
    backend = (args.backend or eff_env.get("DIRECTOR_SHEET_BACKEND") or "local-json").strip().lower()
    if args.cmd == "pull-sheet" and args.backend is None:
        backend = "gsheets"
    sheet_id = args.sheet_id if args.sheet_id is not None else (eff_env.get("DIRECTOR_SHEET_ID") or "")
    drive_root_id = args.drive_root_id if args.drive_root_id is not None else (
        eff_env.get("DIRECTOR_DRIVE_ROOT_ID") or DEFAULT_DRIVE_ROOT_ID
    )

    if args.cmd == "ensure-drive":
        bus = DriveBus(root_id=drive_root_id, dry_run=bool(args.dry_run))
        res = bus.ensure_project_tree(args.request_id, manifest_path=args.manifest)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "bootstrap-drive":
        res = bootstrap_drive_root(folder_name=args.name, parent_id=args.parent_id)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "bootstrap-sheet":
        res = bootstrap_google_sheet(
            title=args.title,
            rules_path=args.rules,
            include_example_request=not bool(args.no_example),
            existing_sheet_id=args.existing_sheet_id or args.sheet_id,
        )
        print(json.dumps(res, indent=2))
        return 0

    store = WorkbookStore(state_dir=state_dir, backend=backend, sheet_id=sheet_id or None)

    if args.cmd == "init-request":
        row = store.submit_request(
            {
                "request_id": args.request_id,
                "what_i_want": args.what_i_want,
                "prompt_notes": args.prompt_notes,
                "asset_or_drive_links": args.assets,
                "format": args.fmt,
                "aspect_ratio": args.aspect_ratio,
                "quality_mode": args.quality_mode or eff_env.get("DIRECTOR_DEFAULT_QUALITY") or "NORMAL",
                "autonomy_mode": args.autonomy_mode or eff_env.get("DIRECTOR_DEFAULT_AUTONOMY") or "FULL_AUTO",
                "plan_tier": args.plan_tier or eff_env.get("DIRECTOR_DEFAULT_PLAN") or "pro",
                "max_credits": args.max_credits,
            }
        )
        print(json.dumps(row, indent=2))
        return 0

    if args.cmd == "dispatch-job":
        packet = _load_json_arg(args.packet)
        t_list = [t.strip() for t in args.transports.split(",") if t.strip()] if args.transports else None
        res = enqueue_and_dispatch(
            store,
            packet,
            upload_folder_url=args.upload_folder_url,
            transports=t_list,
            state_dir=state_dir,
            tsv_path=args.tsv,
            env=eff_env,
        )
        print(json.dumps(res, indent=2))
        return 0 if res.get("dispatched") else 1

    if args.cmd == "record-return":
        res = record_muse_return(
            store,
            args.job_id,
            file_id=args.file_id,
            file_url=args.file_url,
            credits_actual=args.credits_actual,
            blocker_code=args.blocker_code,
            blocker_reason=args.blocker_reason,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "verify-job":
        report = _load_json_arg(args.report)
        base_pkt = _load_json_arg(args.packet) if args.packet else {}
        res = complete_verification(
            store,
            args.job_id,
            report=report,
            base_packet=base_pkt,
            max_attempts=args.max_attempts,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "write-trace":
        req_row = store.get_request(args.request_id)
        jobs = store.list_jobs(request_id=args.request_id)
        resources = json.loads(args.resources.read_text(encoding="utf-8")) if args.resources else []
        prompts = json.loads(args.prompts.read_text(encoding="utf-8")) if args.prompts else []
        reports = json.loads(args.reports.read_text(encoding="utf-8")) if args.reports else []
        notes = json.loads(args.notes.read_text(encoding="utf-8")) if args.notes else []
        out_path = write_run_trace(
            args.out,
            request_row=req_row,
            resources=resources,
            prompts=prompts,
            jobs=jobs,
            verifier_reports=reports,
            feedback_notes=notes,
        )
        print(json.dumps({"trace_path": str(out_path)}, indent=2))
        return 0

    if args.cmd == "pause":
        res = pause_request(store, args.request_id, state_dir, args.note)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "pickup":
        res = pickup_request(store, args.request_id, state_dir, args.decisions_tsv)
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "status":
        if args.request_id:
            req = store.get_request(args.request_id)
            jobs = store.list_jobs(request_id=args.request_id)
            print(json.dumps({"request": req, "jobs": jobs}, indent=2))
        else:
            reqs = store.list_requests()
            jobs = store.list_jobs()
            print(json.dumps({"requests": reqs, "jobs": jobs}, indent=2))
        return 0

    if args.cmd == "sync-verifiers":
        rows = store.sync_verifiers_from_rules(rules_path=args.rules, csv_out_path=args.csv_out)
        print(json.dumps({"synced_rules": len(rows), "rules": rows}, indent=2))
        return 0

    if args.cmd == "pull-sheet":
        res = store.pull_from_gsheets(
            rules_path=args.rules,
            merge_verifiers=bool(args.merge_verifiers),
        )
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
