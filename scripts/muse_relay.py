#!/usr/bin/env python3
"""Stateless browser handoff compiler and multi-transport relay for Meta Muse.

Supports direct script execution (`python3 scripts/muse_relay.py ...`) and
package imports (`from scripts import muse_relay`).

Transports (in default fallback order):
  1. muse-gadget — Local Linux `musegadget` daemon CLI + UNIX socket
  2. webhook     — Authenticated HTTP POST JSON to `muse_bridge.py`
  3. sheet       — `Jobs` tab writer callback or configured sheet backend
  4. manual      — Always-available Markdown Handoff Card on local disk
"""

from __future__ import annotations

import argparse
from collections.abc import Callable, Mapping
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request

_SCRIPTS_DIR = Path(__file__).resolve().parent
_REPO_ROOT = _SCRIPTS_DIR.parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from scripts import preflight_lint
except ImportError:
    import preflight_lint  # type: ignore[no-redef]


TOOL_URLS: dict[str, str] = {
    "google_flow": "https://flow.google.com",
    "flow": "https://flow.google.com",
    "google_ai_studio": "https://aistudio.google.com",
    "ai_studio": "https://aistudio.google.com",
    "google_flow_music": "https://flowmusic.app",
    "flow_music": "https://flowmusic.app",
    "lyria": "https://flowmusic.app",
}

DEFAULT_TRANSPORTS: list[str] = ["muse-gadget", "webhook", "sheet", "manual"]
DEFAULT_MUSEGADGET_SOCK = "/run/musegadget/musegadget.sock"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_slug(value: str, default: str = "item") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", (value or "").strip()).strip("._-")
    return cleaned or default


def _extract_drive_file_id(value: str) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    m_path = re.search(r"/file/d/([A-Za-z0-9_-]{12,})", text)
    if m_path:
        return m_path.group(1)
    m_param = re.search(r"[?&]id=([A-Za-z0-9_-]{12,})", text)
    if m_param:
        return m_param.group(1)
    if "/" not in text and re.fullmatch(r"[A-Za-z0-9_-]{12,}", text):
        return text
    return ""


def _format_references(references: object) -> list[str]:
    if not references:
        return []
    lines: list[str] = []
    if isinstance(references, dict):
        for slot, val in references.items():
            if isinstance(val, dict):
                fname = val.get("filename") or val.get("name") or val.get("path") or str(val)
                firewall = val.get("firewall") or val.get("role") or val.get("ignore") or ""
                url = str(val.get("url") or val.get("file_url") or val.get("file_id") or "").strip()
                fid = str(val.get("file_id") or "").strip() or _extract_drive_file_id(url)
                extra_parts: list[str] = []
                if fid:
                    extra_parts.append(f"file_id={fid}")
                if url:
                    extra_parts.append(f"Drive: {url}")
                extra = f" ({', '.join(extra_parts)})" if extra_parts else ""
                connector_note = (
                    f"Fetch via Google Drive connector using file_id={fid} to local disk first "
                    "(do NOT open drive.google.com in the browser if signed into a different Google account), "
                    "then upload the local file into the target tool"
                    if fid
                    else ""
                )
                details = "; ".join(part for part in [str(firewall), connector_note] if part)
                fw = f" — {details}" if details else ""
                lines.append(f"   - Slot `{slot}`: `{fname}`{extra}{fw}")
            else:
                lines.append(f"   - Slot `{slot}`: `{val}`")
        return lines

    if isinstance(references, list):
        for idx, item in enumerate(references, start=1):
            if isinstance(item, dict):
                slot = item.get("slot") or item.get("type") or f"Ref {idx}"
                fname = item.get("filename") or item.get("name") or item.get("path") or f"ref_{idx}"
                url = str(item.get("url") or item.get("file_url") or item.get("file_id") or "").strip()
                fid = str(item.get("file_id") or "").strip() or _extract_drive_file_id(url)
                role = item.get("firewall") or item.get("role") or ""
                ignore = item.get("ignore") or ""
                connector_note = (
                    f"Fetch via Google Drive connector using file_id={fid} to local disk first "
                    "(do NOT open drive.google.com in the browser if signed into a different Google account), "
                    "then upload the local file into the target tool"
                    if fid
                    else ""
                )
                details = "; ".join(
                    part for part in [str(role), f"ignore {ignore}" if ignore else "", connector_note] if part
                )
                extra_parts: list[str] = []
                if fid:
                    extra_parts.append(f"file_id={fid}")
                if url:
                    extra_parts.append(f"Drive: {url}")
                extra = f" ({', '.join(extra_parts)})" if extra_parts else ""
                fw = f" — {details}" if details else ""
                lines.append(f"   - {slot}: `{fname}`{extra}{fw}")
            else:
                lines.append(f"   - Ref {idx}: {item}")
        return lines

    lines.append(f"   - {references}")
    return lines


def _extract_flow_url(value: str) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    match = re.search(r"https://flow\.google\.com/[^\s`'\"),>]+", text)
    return match.group(0) if match else ""


def _extract_drive_folder_id(value: str) -> str:
    text = (value or "").strip()
    if not text:
        return ""
    m_folder = re.search(r"/folders/([A-Za-z0-9_-]{12,})", text)
    if m_folder:
        return m_folder.group(1)
    m_param = re.search(r"[?&]id=([A-Za-z0-9_-]{12,})", text)
    if m_param:
        return m_param.group(1)
    if "/" not in text and re.fullmatch(r"[A-Za-z0-9_-]{12,}", text):
        return text
    return ""


def compile_muse_instruction(packet: dict, upload_folder_url: str = "") -> str:
    """Compile a self-contained, 8-step stateless browser instruction for Meta Muse."""
    tool_raw = str(packet.get("tool") or "google_flow").strip()
    tool_key = tool_raw.lower()
    fallback_url = str(packet.get("tool_url") or packet.get("url") or "").strip()
    target_url = TOOL_URLS.get(tool_key) or fallback_url or "https://flow.google.com"

    model = str(packet.get("model") or "Omni 1.2 Flash").strip()
    mode = str(packet.get("mode") or "").strip()
    stage = str(packet.get("stage") or "").strip()
    request_id = str(packet.get("request_id") or "").strip()
    outputs = int(packet.get("outputs", 1) or 1)
    aspect = str(packet.get("aspect_ratio") or packet.get("aspect") or "").strip()
    duration = packet.get("duration_s") if packet.get("duration_s") is not None else packet.get("duration")
    resolution = str(packet.get("resolution") or packet.get("res") or "").strip()
    source_res = str(packet.get("source_res") or "").strip()
    upscale_to = str(packet.get("upscale_to") or packet.get("upscale") or "").strip()
    source_clip = str(
        packet.get("source_clip")
        or packet.get("source_file")
        or packet.get("source_file_url")
        or packet.get("source_file_id")
        or ""
    ).strip()
    flow_project_url = (
        str(packet.get("flow_project_url") or "").strip()
        or _extract_flow_url(source_clip)
        or _extract_flow_url(str(packet.get("blocker_reason") or ""))
    )

    is_upscale = stage.lower() == "video_upscale"

    settings_parts: list[str] = [f"Model = {model}"]
    if mode and not is_upscale:
        settings_parts.append(f"Mode = {mode}")
    if stage:
        settings_parts.append(f"Stage = {stage}")
    settings_parts.append(f"Outputs = x{outputs}")
    if aspect:
        settings_parts.append(f"Aspect Ratio = {aspect}")
    if duration is not None and str(duration) != "":
        settings_parts.append(f"Duration = {duration}s")
    if source_res and is_upscale:
        settings_parts.append(f"Source Resolution = {source_res}")
    if resolution:
        settings_parts.append(f"Resolution = {resolution}")
    if upscale_to and upscale_to.lower() != "none":
        settings_parts.append(f"Upscale Target = {upscale_to}")
    if is_upscale and source_clip and "drive.google.com" not in source_clip:
        settings_parts.append(f"Source Clip = {source_clip}")

    # Voice / music toggles
    voice = str(packet.get("voice") or "").strip()
    if voice:
        settings_parts.append(f"Voice = {voice}")
    speech_meta = packet.get("speech_metadata") if isinstance(packet.get("speech_metadata"), dict) else {}
    speech_style = str(packet.get("speech_style") or packet.get("style") or speech_meta.get("style") or "").strip()
    if speech_style:
        settings_parts.append(f"speech_metadata.style = {speech_style}")

    if tool_key in {"google_flow_music", "flow_music", "lyria"} or "instrumental" in packet:
        allow_vocals = bool(packet.get("allow_vocals", False))
        instrumental = packet.get("instrumental")
        if instrumental is None and not allow_vocals:
            instrumental = True
        if instrumental is not None:
            settings_parts.append(f"Instrumental: {'ON' if instrumental else 'OFF'}")
        remix = packet.get("allow_community_remix")
        if remix is None:
            remix = False
        settings_parts.append(f"Allow community remix: {'ON' if remix else 'OFF'}")
    elif "allow_community_remix" in packet:
        remix = bool(packet["allow_community_remix"])
        settings_parts.append(f"Allow community remix: {'ON' if remix else 'OFF'}")

    extra_toggles = packet.get("toggles")
    if isinstance(extra_toggles, dict):
        for k, v in extra_toggles.items():
            if isinstance(v, bool):
                settings_parts.append(f"{k}: {'ON' if v else 'OFF'}")
            else:
                settings_parts.append(f"{k}: {v}")
    elif isinstance(extra_toggles, list):
        for item in extra_toggles:
            settings_parts.append(str(item))

    ref_lines = _format_references(packet.get("references"))
    if ref_lines:
        step3 = "3. Attach exact references with firewalls (attach ONLY these files and obey every firewall note):\n" + "\n".join(ref_lines)
    else:
        step3 = "3. Verify no unintended references are attached (no reference attachments required for this step)."

    prompt_text = str(packet.get("prompt") or packet.get("text") or "").strip()
    target_filename = str(packet.get("target_filename") or "output.mp4").strip()
    dest_folder = (
        upload_folder_url.strip()
        or str(packet.get("upload_folder_url") or "").strip()
        or "assigned Google Drive project folder"
    )
    dest_folder_id = _extract_drive_folder_id(dest_folder)
    dest_label = f"`{dest_folder}` (folder_id={dest_folder_id})" if dest_folder_id else f"`{dest_folder}`"

    job_id = str(packet.get("job_id") or "").strip()
    job_label = f" (Job `{job_id}`)" if job_id else ""
    project_note = (
        f" Open existing Flow project `{request_id}` at `{flow_project_url}` if shown, otherwise create/reuse one Flow project named `{request_id}`."
        if (request_id and tool_key in {"google_flow", "flow"} and not is_upscale)
        else ""
    )
    sheet_cols_note = (
        "in `sheet` mode update ONLY columns `G` (`status=ASSET_READY`), `L` (`returned_file_id`), "
        "`M` (`returned_file_url`), `N` (`credits_est`), `R` (`flow_project_url=<Flow URL>` if Flow), "
        "and `S` (`updated_at`) for the matching `job_id` row (NEVER shift or clear columns `H:K`)"
    )
    hard_stop_rule = (
        "8. HARD STOP RULE: If you hit a login prompt, 2FA challenge, CAPTCHA/anti-bot verification, "
        "daily/monthly quota limit, missing Drive reference file, or missing/changed UI button, STOP immediately "
        "and reply `BLOCKED: <CODE> — <reason>` (codes: `AUTH_REQUIRED`, `CAPTCHA_GATE`, `QUOTA_EXHAUSTED`, "
        "`MISSING_ASSET`, `UI_DRIFT`, `TIMEOUT`; write ONLY `G=BLOCKED`, `Q=<CODE>`, `R=<reason>`, `S=<updated_at>`). "
        "Never attempt to bypass security, login, 2FA, or CAPTCHA gates."
    )

    if is_upscale:
        target_upscale = (upscale_to if upscale_to and upscale_to.lower() != "none" else "") or resolution or "720p"
        upscale_open_url = flow_project_url or target_url
        project_hint = f"Flow project `{request_id}`" if request_id else "Flow project history"
        if source_clip and "drive.google.com" not in source_clip:
            clip_hint = source_clip
        else:
            clip_hint = f"the verified `{source_res or '360p'}` draft clip inside {project_hint}"
        lines = [
            f"1. Open exact URL: {upscale_open_url} (Tool: `{tool_raw}`{job_label}).",
            f"2. Locate `{clip_hint}` directly in Flow (never hunt in Google Drive; DO NOT generate a new video from scratch) and confirm settings: "
            + " | ".join(settings_parts)
            + ".",
            f"3. Hover/open that exact `{source_res or '360p'}` draft clip card without editing prompt, references, or outputs (confirm `Outputs = x1`).",
            f"4. Click Flow's **Upscale** (or Download -> **{target_upscale} Upscale**) action targeting `{target_upscale}` (DO NOT re-paste prompt or re-roll a new draft; obey Resolution Ladder: `NORMAL -> 720p`, `HQ -> 1080p`, `ULTRA_4K -> 4K`).",
            f"5. Wait until the `{target_upscale}` upscale finishes 100% (poll every 15s; report `BLOCKED: TIMEOUT` if stuck >8 min with no progress).",
            f"6. Download the finished `{target_upscale}` upscaled video and save/rename it to exact filename `{target_filename}`.",
            f"7. Upload `{target_filename}` via your Google Drive connector (NOT browser drive.google.com) to {dest_label}, {sheet_cols_note}, and reply with: (a) Drive File ID and Drive link (plus exact `flow_project_url`), (b) exact observed settings (model/mode/resolution/duration/aspect/outputs), and (c) observed credits spent.",
            hard_stop_rule,
        ]
        return "\n".join(lines)

    lines = [
        f"1. Open exact URL: {target_url} (Tool: `{tool_raw}`{job_label}).{project_note}",
        "2. Select exact model, mode, and settings (confirm `Outputs = x1` before generating): " + " | ".join(settings_parts) + ".",
        step3,
        "4. Paste the prompt VERBATIM below — DO NOT REWRITE, paraphrase, shorten, or add extra words:\n"
        f"```text\n{prompt_text}\n```",
        "5. Click Generate and wait until rendering/generation finishes 100% (poll every 15s).",
        f"6. Download the finished output and save/rename it to exact filename `{target_filename}`.",
        f"7. Upload `{target_filename}` via your Google Drive connector (NOT browser drive.google.com) to {dest_label}, {sheet_cols_note}, and reply with: (a) Drive File ID and Drive link (plus exact `flow_project_url` if Flow), (b) exact observed settings (model/mode/resolution/duration/aspect/outputs), and (c) observed credits spent.",
        hard_stop_rule,
    ]
    return "\n".join(lines)


class MuseGadgetTransport:
    name = "muse-gadget"

    def health_check(self, env: Mapping[str, str] | None = None) -> tuple[bool, str]:
        effective = env if env is not None else os.environ
        if shutil.which("musegadget") is None:
            return False, "musegadget binary not found on PATH"
        sock_path = effective.get("MUSEGADGET_SOCK", DEFAULT_MUSEGADGET_SOCK) or DEFAULT_MUSEGADGET_SOCK
        if not Path(sock_path).exists():
            return False, f"musegadget socket not found at {sock_path}"
        return True, f"musegadget binary and socket ready ({sock_path})"

    def send(
        self,
        instruction: str,
        packet: dict | None = None,
        *,
        env: Mapping[str, str] | None = None,
        **_: object,
    ) -> dict:
        cmd = ["musegadget", "send-user-msg", instruction]
        if env is None:
            proc = subprocess.run(cmd, check=True, capture_output=True, text=True)
        else:
            merged = dict(os.environ)
            merged.update(env)
            proc = subprocess.run(cmd, check=True, capture_output=True, text=True, env=merged)
        return {
            "transport": self.name,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
        }


class WebhookTransport:
    name = "webhook"

    def health_check(self, env: Mapping[str, str] | None = None) -> tuple[bool, str]:
        effective = env if env is not None else os.environ
        url = (effective.get("MUSE_BRIDGE_URL") or "").strip()
        token = (effective.get("MUSE_BRIDGE_TOKEN") or "").strip()
        if not url:
            return False, "MUSE_BRIDGE_URL is not set"
        if not (url.startswith("http://") or url.startswith("https://")):
            return False, f"MUSE_BRIDGE_URL must start with http:// or https:// (got {url!r})"
        if not token:
            return False, "MUSE_BRIDGE_TOKEN is not set"
        return True, f"webhook configured ({url.rstrip('/')}/jobs)"

    def send(
        self,
        instruction: str,
        packet: dict,
        *,
        upload_folder_url: str = "",
        env: Mapping[str, str] | None = None,
        timeout: float = 15.0,
        **_: object,
    ) -> dict:
        effective = env if env is not None else os.environ
        url = (effective.get("MUSE_BRIDGE_URL") or "").strip().rstrip("/")
        token = (effective.get("MUSE_BRIDGE_TOKEN") or "").strip()
        if not url or not token:
            raise RuntimeError("MUSE_BRIDGE_URL and MUSE_BRIDGE_TOKEN are required for webhook transport.")

        endpoint = f"{url}/jobs"
        payload = {
            "packet": packet,
            "instruction": instruction,
            "upload_folder_url": upload_folder_url or str(packet.get("upload_folder_url") or ""),
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            endpoint,
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {token}",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            body = json.loads(raw) if raw.strip() else {}
            return {
                "transport": self.name,
                "status_code": resp.status,
                "response": body,
            }


class SheetBusTransport:
    name = "sheet"

    def __init__(self, sheet_writer: Callable[[dict], object] | None = None) -> None:
        self.sheet_writer = sheet_writer

    def health_check(
        self,
        env: Mapping[str, str] | None = None,
        sheet_writer: Callable[[dict], object] | None = None,
    ) -> tuple[bool, str]:
        effective = env if env is not None else os.environ
        writer = sheet_writer if sheet_writer is not None else self.sheet_writer
        backend = (effective.get("DIRECTOR_SHEET_BACKEND") or "").strip()
        if callable(writer):
            return True, "sheet_writer callable provided"
        if backend:
            return True, f"DIRECTOR_SHEET_BACKEND={backend} configured"
        return False, "Neither sheet_writer callable nor DIRECTOR_SHEET_BACKEND is configured"

    def send(
        self,
        instruction: str,
        packet: dict,
        *,
        upload_folder_url: str = "",
        sheet_writer: Callable[[dict], object] | None = None,
        env: Mapping[str, str] | None = None,
        state_dir: Path | None = None,
        **_: object,
    ) -> dict:
        effective = env if env is not None else os.environ
        writer = sheet_writer if sheet_writer is not None else self.sheet_writer
        request_id = str(packet.get("request_id") or "REQ-DEFAULT")
        shot_id = str(packet.get("shot_id") or "S01")
        stage = str(packet.get("stage") or packet.get("step") or "video_draft")
        attempt = int(packet.get("attempt") or 1)
        job_id = str(packet.get("job_id") or f"{request_id}_{shot_id}_{stage}_a{attempt}")

        job_record = {
            "job_id": job_id,
            "request_id": request_id,
            "shot_id": shot_id,
            "step": stage,
            "attempt": attempt,
            "transport": self.name,
            "status": "READY_FOR_MUSE",
            "target_filename": str(packet.get("target_filename") or ""),
            "upload_folder_url": upload_folder_url or str(packet.get("upload_folder_url") or ""),
            "exact_muse_instruction": instruction,
            "packet_json": json.dumps(packet, ensure_ascii=False),
            "returned_file_id": "",
            "returned_file_url": "",
            "credits_est": packet.get("credits_est", ""),
            "verifier_verdict": "",
            "failed_rules": "",
            "blocker_code": "",
            "blocker_reason": "",
            "updated_at": _utc_now_iso(),
        }

        writer_result = None
        if callable(writer):
            writer_result = writer(job_record)
        elif state_dir is not None:
            outbox_dir = Path(state_dir) / "sheet_outbox"
            outbox_dir.mkdir(parents=True, exist_ok=True)
            out_file = outbox_dir / f"{_safe_slug(job_id, 'job')}.json"
            out_file.write_text(json.dumps(job_record, indent=2), encoding="utf-8")
            writer_result = str(out_file)

        return {
            "transport": self.name,
            "job_record": job_record,
            "writer_result": writer_result,
            "backend": (effective.get("DIRECTOR_SHEET_BACKEND") or "").strip(),
        }


class ManualTransport:
    name = "manual"

    def health_check(self, env: Mapping[str, str] | None = None) -> tuple[bool, str]:
        return True, "manual handoff card fallback is always available"

    def send(
        self,
        instruction: str,
        packet: dict,
        *,
        upload_folder_url: str = "",
        state_dir: Path | None = None,
        env: Mapping[str, str] | None = None,
        **_: object,
    ) -> dict:
        effective = env if env is not None else os.environ
        base_dir = Path(state_dir) if state_dir is not None else Path(effective.get("DIRECTOR_STATE_DIR") or ".director_state")
        request_id = _safe_slug(str(packet.get("request_id") or "REQ-DEFAULT"), "REQ-DEFAULT")
        shot_id = str(packet.get("shot_id") or "S01")
        stage = str(packet.get("stage") or "video_draft")
        attempt = int(packet.get("attempt") or 1)
        job_id = _safe_slug(str(packet.get("job_id") or f"{request_id}_{shot_id}_{stage}_a{attempt}"), "JOB-001")

        cards_dir = base_dir / request_id / "cards"
        cards_dir.mkdir(parents=True, exist_ok=True)
        card_path = cards_dir / f"{job_id}.md"

        target_filename = str(packet.get("target_filename") or "output.mp4")
        dest_folder = upload_folder_url or str(packet.get("upload_folder_url") or "")
        card_md = (
            f"# Muse Handoff Card — {job_id}\n\n"
            f"- **Request ID:** `{request_id}`\n"
            f"- **Shot ID:** `{shot_id}`\n"
            f"- **Tool / Model:** `{packet.get('tool', 'google_flow')}` / `{packet.get('model', 'Omni 1.2 Flash')}`\n"
            f"- **Target Filename:** `{target_filename}`\n"
            f"- **Upload Folder:** `{dest_folder or '(project Drive folder)'}`\n"
            f"- **Generated At:** `{_utc_now_iso()}`\n\n"
            f"## Exact Stateless Muse Instructions\n\n"
            f"{instruction}\n"
        )
        card_path.write_text(card_md, encoding="utf-8")
        return {
            "transport": self.name,
            "card_path": str(card_path),
        }


def _build_transport_map(sheet_writer: Callable[[dict], object] | None = None) -> dict[str, object]:
    return {
        "muse-gadget": MuseGadgetTransport(),
        "webhook": WebhookTransport(),
        "sheet": SheetBusTransport(sheet_writer=sheet_writer),
        "manual": ManualTransport(),
    }


def dispatch_job(
    packet: dict,
    *,
    upload_folder_url: str = "",
    transports: list[str] | None = None,
    state_dir: Path | None = None,
    sheet_writer: Callable[[dict], object] | None = None,
    env: Mapping[str, str] | None = None,
) -> dict:
    """Run preflight_lint on `packet` and dispatch via the first healthy transport."""
    effective_env = env if env is not None else os.environ
    lint = preflight_lint.lint_packet(packet)
    if lint.get("verdict") != "PASS":
        return {
            "dispatched": False,
            "status": "BLOCKED",
            "blocker_code": "LINT_ERROR",
            "lint": lint,
            "skipped": {},
        }

    instruction = compile_muse_instruction(packet, upload_folder_url=upload_folder_url)
    if transports is not None:
        order = list(transports)
    else:
        env_transports = (effective_env.get("DIRECTOR_MUSE_TRANSPORTS") or "").strip()
        order = [t.strip() for t in env_transports.split(",") if t.strip()] if env_transports else list(DEFAULT_TRANSPORTS)

    registry = _build_transport_map(sheet_writer=sheet_writer)
    skipped: dict[str, str] = {}
    last_error = ""

    for name in order:
        transport = registry.get(name)
        if transport is None:
            skipped[name] = f"Unknown transport '{name}'"
            continue

        if name == "sheet":
            healthy, reason = transport.health_check(env=effective_env, sheet_writer=sheet_writer)  # type: ignore[attr-defined]
        else:
            healthy, reason = transport.health_check(env=effective_env)  # type: ignore[attr-defined]

        if not healthy:
            skipped[name] = reason
            continue

        try:
            send_result = transport.send(  # type: ignore[attr-defined]
                instruction,
                packet,
                upload_folder_url=upload_folder_url,
                state_dir=state_dir,
                sheet_writer=sheet_writer,
                env=effective_env,
            )
            return {
                "dispatched": True,
                "transport_used": name,
                "status": "READY_FOR_MUSE",
                "instruction": instruction,
                "card_path": send_result.get("card_path"),
                "skipped": skipped,
                "lint": lint,
                "transport_result": send_result,
            }
        except (OSError, subprocess.SubprocessError, urllib.error.URLError, RuntimeError, ValueError) as exc:
            last_error = str(exc)
            skipped[name] = f"send failed: {last_error}"

    return {
        "dispatched": False,
        "status": "BLOCKED",
        "blocker_code": "TIMEOUT",
        "error": last_error or "No healthy transport available",
        "skipped": skipped,
        "lint": lint,
    }


def _parse_dotenv_file(env_path: Path | None = None) -> dict[str, str]:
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


def _load_effective_env(env_file: Path | None = None) -> dict[str, str]:
    """Load .env (via workspace_sync.load_dotenv when ready, else inline) + os.environ."""
    loaded: dict[str, str]
    ws_mod = sys.modules.get("scripts.workspace_sync") or sys.modules.get("workspace_sync")
    if ws_mod is not None and hasattr(ws_mod, "load_dotenv"):
        loaded = dict(ws_mod.load_dotenv(env_file))
    else:
        loaded = _parse_dotenv_file(env_file)
    loaded.update(os.environ)
    return loaded


def _load_json_arg(path_str: str) -> dict:
    if path_str == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(path_str).read_text(encoding="utf-8")
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("Packet JSON must be an object.")
    return data


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile stateless Muse instructions and dispatch packets across transports.")
    parser.add_argument("--env-file", type=Path, default=None, help="Optional explicit .env file path.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_comp = sub.add_parser("compile", help="Compile a job packet into 8-step stateless Muse instructions.")
    p_comp.add_argument("--packet", required=True, help="Path to packet JSON file or '-' for stdin.")
    p_comp.add_argument("--upload-folder-url", default="", help="Optional Google Drive upload folder URL.")
    p_comp.add_argument("--json", action="store_true", help="Output JSON object instead of plain text.")

    p_disp = sub.add_parser("dispatch", help="Lint and dispatch a job packet via the first healthy transport.")
    p_disp.add_argument("--packet", required=True, help="Path to packet JSON file or '-' for stdin.")
    p_disp.add_argument("--upload-folder-url", default="", help="Optional Google Drive upload folder URL.")
    p_disp.add_argument("--transports", default="", help="Comma-separated transport override (default: muse-gadget,webhook,sheet,manual).")
    p_disp.add_argument("--state-dir", type=Path, default=Path(".director_state"), help="State directory for manual cards.")
    p_disp.add_argument("--env-file", type=Path, default=argparse.SUPPRESS, help="Optional explicit .env file path.")

    p_hlth = sub.add_parser("health", help="Check health of all configured Muse transports.")
    p_hlth.add_argument("--transports", default="", help="Comma-separated list of transports to inspect.")
    p_hlth.add_argument("--state-dir", type=Path, default=Path(".director_state"))
    p_hlth.add_argument("--env-file", type=Path, default=argparse.SUPPRESS, help="Optional explicit .env file path.")

    args = parser.parse_args(argv)
    eff_env = _load_effective_env(getattr(args, "env_file", None))

    if args.cmd == "compile":
        packet = _load_json_arg(args.packet)
        instruction = compile_muse_instruction(packet, upload_folder_url=args.upload_folder_url)
        if args.json:
            print(json.dumps({"instruction": instruction}, indent=2))
        else:
            print(instruction)
        return 0

    if args.cmd == "dispatch":
        packet = _load_json_arg(args.packet)
        t_list = [t.strip() for t in args.transports.split(",") if t.strip()] if args.transports else None
        res = dispatch_job(
            packet,
            upload_folder_url=args.upload_folder_url,
            transports=t_list,
            state_dir=args.state_dir,
            env=eff_env,
        )
        print(json.dumps(res, indent=2))
        return 0 if res.get("dispatched") else 1

    if args.cmd == "health":
        if args.transports:
            t_list = [t.strip() for t in args.transports.split(",") if t.strip()]
        else:
            env_transports = (eff_env.get("DIRECTOR_MUSE_TRANSPORTS") or "").strip()
            t_list = [t.strip() for t in env_transports.split(",") if t.strip()] if env_transports else list(DEFAULT_TRANSPORTS)
        registry = _build_transport_map()
        report: dict[str, dict[str, object]] = {}
        for name in t_list:
            tr = registry.get(name)
            if tr is None:
                report[name] = {"healthy": False, "reason": f"Unknown transport '{name}'"}
                continue
            ok, reason = tr.health_check(env=eff_env)  # type: ignore[attr-defined]
            report[name] = {"healthy": ok, "reason": reason}
        print(json.dumps(report, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
