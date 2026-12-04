#!/usr/bin/env python3
"""Compounding deterministic + rubric verifiers for AI Filmmaking Director.

Manages verifiers/rules.json and verifiers/observed_failures.tsv, runs
zero-credit PyAV/Pillow/wave deterministic checks, tracks rubric verdicts
from view_file / Binary Drift Check inspections, learns new VR-101+ rules
from user feedback, and exports/imports rows for the Google Sheet Verifiers tab.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import io
import json
import math
import os
from pathlib import Path
import re
import struct
import sys
import tempfile
from typing import Any
import wave

import av
from PIL import Image

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from scripts import drift_check
except ImportError:
    import drift_check


REPO_ROOT = _SCRIPTS_DIR.parent
DEFAULT_RULES_PATH = REPO_ROOT / "verifiers" / "rules.json"
DEFAULT_FAILURES_PATH = REPO_ROOT / "verifiers" / "observed_failures.tsv"

FAILURES_HEADER = (
    "failure_id\ttimestamp\trequest_id\tshot_id\tfeedback\tcause\tasset_ref\tpromoted_rule_id\n"
)

VERIFIER_CSV_HEADERS = [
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

VALID_VERDICTS = {"PASS", "FAIL", "BLOCKED", "NA"}

_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".gif"}


def _resolve_rules_path(rules_path: Path | str | None) -> Path:
    return Path(rules_path) if rules_path is not None else DEFAULT_RULES_PATH


def _resolve_failures_path(failures_path: Path | str | None) -> Path:
    return Path(failures_path) if failures_path is not None else DEFAULT_FAILURES_PATH


def _sanitize_tsv_cell(value: Any) -> str:
    return re.sub(r"[\t\r\n]+", " ", str(value or "")).strip()


def load_rules(rules_path: Path | str | None = None) -> list[dict[str, Any]]:
    path = _resolve_rules_path(rules_path)
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        rules = data.get("rules", [])
        return list(rules) if isinstance(rules, list) else []
    if isinstance(data, list):
        return list(data)
    raise ValueError(f"Unsupported rules JSON format in {path}")


def save_rules(
    rules_or_path: list[dict[str, Any]] | dict[str, Any] | Path | str,
    path_or_rules: Path | str | list[dict[str, Any]] | dict[str, Any] | None = None,
) -> Path:
    if isinstance(rules_or_path, (Path, str)) and path_or_rules is not None:
        target = Path(rules_or_path)
        payload_data = path_or_rules
    else:
        payload_data = rules_or_path  # type: ignore[assignment]
        target = _resolve_rules_path(path_or_rules if isinstance(path_or_rules, (Path, str)) else None)

    if isinstance(payload_data, dict):
        version = payload_data.get("version", 1)
        rules = list(payload_data.get("rules", []))
        out_obj = {"version": version, "rules": rules}
    else:
        out_obj = {"version": 1, "rules": list(payload_data)}

    target.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(out_obj, indent=2) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".rules_", suffix=".tmp", dir=str(target.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(serialized)
        os.replace(tmp_name, target)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise
    return target


def next_user_rule_id(rules_or_path: list[dict[str, Any]] | dict[str, Any] | Path | str | None = None) -> str:
    if rules_or_path is None or isinstance(rules_or_path, (Path, str)):
        rules = load_rules(rules_or_path)
    elif isinstance(rules_or_path, dict):
        rules = list(rules_or_path.get("rules", []))
    else:
        rules = list(rules_or_path)

    max_num = 100
    for rule in rules:
        rid = str(rule.get("rule_id") or "").strip().upper()
        m = re.fullmatch(r"VR-(\d+)", rid)
        if m:
            num = int(m.group(1))
            if num >= 101 and num > max_num:
                max_num = num
    return f"VR-{max_num + 1:03d}"


def learn_rule(
    feedback: str = "",
    cause: str = "",
    title: str | None = None,
    check_instruction: str = "",
    scope: str = "all",
    kind: str = "rubric",
    severity: str = "error",
    request_id: str = "",
    shot_id: str = "",
    asset_ref: str = "",
    plugin_name: str = "",
    plugin_params: dict[str, Any] | None = None,
    rules_path: Path | str | None = None,
    failures_path: Path | str | None = None,
    rule_id: str | None = None,
    user_feedback: str | None = None,
    source_request: str | None = None,
) -> dict[str, Any]:
    r_path = _resolve_rules_path(rules_path)
    f_path = _resolve_failures_path(failures_path)

    rules = load_rules(r_path)
    new_rule_id = rule_id or next_user_rule_id(rules)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    eff_feedback = user_feedback if user_feedback is not None else feedback
    eff_request = source_request if source_request is not None else request_id
    eff_title = title or (eff_feedback[:80] if eff_feedback else check_instruction[:80] or f"Learned rule {new_rule_id}")
    eff_instruction = check_instruction or eff_feedback or cause or eff_title

    new_rule: dict[str, Any] = {
        "rule_id": new_rule_id,
        "status": "active",
        "scope": scope or "all",
        "kind": kind or "rubric",
        "severity": severity or "error",
        "title": eff_title,
        "check_instruction": eff_instruction,
        "plugin_name": plugin_name or "",
        "plugin_params": dict(plugin_params or {}),
        "source_request": eff_request,
        "user_feedback": eff_feedback,
        "created_at": now,
    }

    rules.append(new_rule)
    save_rules(rules, r_path)

    f_path.parent.mkdir(parents=True, exist_ok=True)
    need_header = not f_path.exists() or f_path.stat().st_size == 0
    existing_count = 0
    if not need_header:
        lines = [ln for ln in f_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        existing_count = max(0, len(lines) - 1)

    failure_id = f"FAIL-{existing_count + 1:04d}"
    row_cells = [
        failure_id,
        now,
        _sanitize_tsv_cell(eff_request),
        _sanitize_tsv_cell(shot_id),
        _sanitize_tsv_cell(eff_feedback),
        _sanitize_tsv_cell(cause),
        _sanitize_tsv_cell(asset_ref),
        new_rule_id,
    ]
    with f_path.open("a", encoding="utf-8") as fh:
        if need_header:
            fh.write(FAILURES_HEADER)
        fh.write("\t".join(row_cells) + "\n")

    return {
        "rule": new_rule,
        "failure_id": failure_id,
        "promoted_rule_id": new_rule_id,
        "rules_path": str(r_path),
        "failures_path": str(f_path),
    }


def toggle_rule(
    rule_id: str,
    status: str | bool | None = None,
    rules_path: Path | str | None = None,
) -> dict[str, Any]:
    r_path = _resolve_rules_path(rules_path)
    rules = load_rules(r_path)
    target_rule: dict[str, Any] | None = None
    for rule in rules:
        if str(rule.get("rule_id") or "").strip().upper() == rule_id.strip().upper():
            target_rule = rule
            break
    if target_rule is None:
        raise ValueError(f"Verifier rule not found: {rule_id!r}")

    if status is None:
        new_status = "disabled" if target_rule.get("status") == "active" else "active"
    elif isinstance(status, bool):
        new_status = "active" if status else "disabled"
    else:
        norm = str(status).strip().lower()
        if norm in {"active", "enabled", "on", "true"}:
            new_status = "active"
        elif norm in {"disabled", "inactive", "off", "false"}:
            new_status = "disabled"
        else:
            raise ValueError(f"Invalid rule status {status!r}; expected 'active' or 'disabled'.")

    target_rule["status"] = new_status
    save_rules(rules, r_path)
    return target_rule


def export_verifiers_rows(
    rules_or_path: list[dict[str, Any]] | dict[str, Any] | Path | str | None = None,
    *,
    include_header: bool = True,
) -> list[list[str]]:
    if rules_or_path is None or isinstance(rules_or_path, (Path, str)):
        rules = load_rules(rules_or_path)
    elif isinstance(rules_or_path, dict):
        rules = list(rules_or_path.get("rules", []))
    else:
        rules = list(rules_or_path)

    rows: list[list[str]] = []
    if include_header:
        rows.append(list(VERIFIER_CSV_HEADERS))
    for rule in rules:
        rows.append([str(rule.get(col, "") or "") for col in VERIFIER_CSV_HEADERS])
    return rows


def import_verifiers_rows(
    rows: list[list[str]] | list[dict[str, Any]],
    rules_path: Path | str | None = None,
) -> list[dict[str, Any]]:
    r_path = _resolve_rules_path(rules_path)
    existing = load_rules(r_path)
    by_id: dict[str, dict[str, Any]] = {
        str(r.get("rule_id") or "").strip(): r for r in existing if r.get("rule_id")
    }
    ordered_ids = [str(r.get("rule_id") or "").strip() for r in existing if r.get("rule_id")]

    parsed_dicts: list[dict[str, str]] = []
    if rows:
        first = rows[0]
        if isinstance(first, dict):
            for item in rows:
                parsed_dicts.append({str(k): str(v or "") for k, v in item.items()})  # type: ignore[union-attr]
        else:
            list_rows: list[list[str]] = rows  # type: ignore[assignment]
            headers = VERIFIER_CSV_HEADERS
            start_idx = 0
            if list_rows and list_rows[0] and str(list_rows[0][0]).strip() == "rule_id":
                headers = [str(h).strip() for h in list_rows[0]]
                start_idx = 1
            for row in list_rows[start_idx:]:
                if not row or not any(str(c).strip() for c in row):
                    continue
                d = {headers[i]: (str(row[i]) if i < len(row) else "") for i in range(len(headers))}
                parsed_dicts.append(d)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for item in parsed_dicts:
        rid = str(item.get("rule_id") or "").strip()
        if not rid:
            continue
        if rid in by_id:
            target = by_id[rid]
            for col in ("status", "scope", "kind", "title", "check_instruction", "source_request", "user_feedback", "created_at"):
                if col in item and item[col] != "":
                    target[col] = item[col]
                elif col in item and col in {"source_request", "user_feedback"}:
                    target[col] = item[col]
        else:
            new_entry = {
                "rule_id": rid,
                "status": item.get("status") or "active",
                "scope": item.get("scope") or "all",
                "kind": item.get("kind") or "rubric",
                "severity": "error",
                "title": item.get("title") or rid,
                "check_instruction": item.get("check_instruction") or "",
                "plugin_name": "",
                "plugin_params": {},
                "source_request": item.get("source_request") or "",
                "user_feedback": item.get("user_feedback") or "",
                "created_at": item.get("created_at") or now,
            }
            by_id[rid] = new_entry
            ordered_ids.append(rid)

    merged = [by_id[rid] for rid in ordered_ids]
    save_rules(merged, r_path)
    return merged


# ---------------------------------------------------------------------------
# Deterministic verifier plugins
# ---------------------------------------------------------------------------

def _plugin_file_readable(ctx: dict[str, Any]) -> tuple[str, str]:
    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "":
        return "BLOCKED", "file_path is missing."
    p = Path(fp)
    if not p.exists():
        return "BLOCKED", f"File not found: {p}"
    if not p.is_file():
        return "FAIL", f"Path is not a regular file: {p}"
    size = p.stat().st_size
    if size <= 0:
        return "FAIL", f"File is empty (0 bytes): {p}"
    try:
        with p.open("rb") as fh:
            fh.read(1)
    except OSError as exc:
        return "FAIL", f"File unreadable ({exc}): {p}"
    return "PASS", f"Readable file ({size} bytes)."


def _get_video_dimensions(p: Path) -> tuple[int, int]:
    container = av.open(str(p))
    try:
        if not container.streams.video:
            raise ValueError("No video stream found.")
        vs = container.streams.video[0]
        w = int(vs.width or vs.codec_context.width or 0)
        h = int(vs.height or vs.codec_context.height or 0)
        if w <= 0 or h <= 0:
            for frame in container.decode(video=0):
                w, h = frame.width, frame.height
                break
        if w <= 0 or h <= 0:
            raise ValueError("Could not determine video dimensions.")
        return w, h
    finally:
        container.close()


def _plugin_video_resolution_match(ctx: dict[str, Any]) -> tuple[str, str]:
    expected_res = ctx.get("expected_res")
    if expected_res is None or str(expected_res).strip() == "":
        return "NA", "expected_res omitted."

    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "" or not Path(fp).exists():
        return "BLOCKED", "file_path is missing."

    targets = {
        "360p": (360, 16),
        "720p": (720, 16),
        "1080p": (1080, 16),
        "4k": (2160, 32),
        "2160p": (2160, 32),
    }
    key = str(expected_res).strip().lower()
    if key not in targets:
        return "FAIL", f"Unsupported expected_res {expected_res!r}."
    target_h, tol = targets[key]

    try:
        w, h = _get_video_dimensions(Path(fp))
    except Exception as exc:
        return "FAIL", f"Failed to read video resolution via PyAV: {exc}"

    short_side = min(w, h)
    if abs(short_side - target_h) <= tol:
        return "PASS", f"Video {w}x{h} short side {short_side} matches {expected_res} ({target_h}+-{tol})."
    return "FAIL", f"Video {w}x{h} short side {short_side} outside {expected_res} ({target_h}+-{tol})."


def _parse_aspect(aspect: str) -> float:
    s = aspect.strip()
    if ":" in s:
        parts = s.split(":", 1)
        aw, ah = float(parts[0]), float(parts[1])
        if aw <= 0 or ah <= 0:
            raise ValueError("Aspect components must be > 0.")
        return aw / ah
    val = float(s)
    if val <= 0:
        raise ValueError("Aspect ratio must be > 0.")
    return val


def _get_media_dimensions(p: Path) -> tuple[int, int]:
    if p.suffix.lower() in _IMAGE_EXTS:
        try:
            with Image.open(p) as im:
                return im.size
        except Exception:
            pass
    try:
        return _get_video_dimensions(p)
    except Exception:
        with Image.open(p) as im:
            return im.size


def _plugin_aspect_ratio_match(ctx: dict[str, Any]) -> tuple[str, str]:
    aspect = ctx.get("aspect")
    if aspect is None or str(aspect).strip() == "":
        return "NA", "aspect omitted."

    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "" or not Path(fp).exists():
        return "BLOCKED", "file_path is missing."

    try:
        target_ratio = _parse_aspect(str(aspect))
    except (ValueError, ZeroDivisionError) as exc:
        return "FAIL", f"Invalid target aspect {aspect!r}: {exc}"

    try:
        w, h = _get_media_dimensions(Path(fp))
    except Exception as exc:
        return "FAIL", f"Could not inspect media dimensions: {exc}"

    if w <= 0 or h <= 0:
        return "FAIL", f"Invalid media dimensions: {w}x{h}."

    actual_ratio = w / h
    rel_err = abs(actual_ratio - target_ratio) / target_ratio
    if rel_err <= 0.04:
        return "PASS", f"Aspect {w}x{h} ({actual_ratio:.3f}) matches {aspect} ({target_ratio:.3f}, err={rel_err*100:.1f}%)."
    return "FAIL", f"Aspect {w}x{h} ({actual_ratio:.3f}) mismatches {aspect} ({target_ratio:.3f}, err={rel_err*100:.1f}% > 4%)."


def _plugin_video_duration_match(ctx: dict[str, Any]) -> tuple[str, str]:
    expected_duration = ctx.get("expected_duration")
    if expected_duration is None or str(expected_duration).strip() == "":
        return "NA", "expected_duration omitted."

    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "" or not Path(fp).exists():
        return "BLOCKED", "file_path is missing."

    try:
        exp_dur = float(expected_duration)
    except (TypeError, ValueError):
        return "FAIL", f"Invalid expected_duration: {expected_duration!r}."

    try:
        container = av.open(str(fp))
    except Exception as exc:
        return "FAIL", f"Could not open video via PyAV: {exc}"

    try:
        if not container.streams.video:
            return "FAIL", "No video stream found."
        vs = container.streams.video[0]
        dur_s: float | None = None
        if container.duration is not None and container.duration > 0:
            dur_s = float(container.duration) / float(av.time_base)
        elif vs.duration is not None and vs.time_base is not None and vs.duration > 0:
            dur_s = float(vs.duration * vs.time_base)
        else:
            frame_count = sum(1 for _ in container.decode(video=0))
            rate = float(vs.average_rate or vs.base_rate or vs.guessed_rate or 24)
            dur_s = frame_count / rate if rate > 0 else 0.0

        diff = abs(dur_s - exp_dur)
        if diff <= 0.6:
            return "PASS", f"Duration {dur_s:.2f}s within +-0.6s of expected {exp_dur:.2f}s."
        return "FAIL", f"Duration {dur_s:.2f}s outside +-0.6s of expected {exp_dur:.2f}s (diff={diff:.2f}s)."
    except Exception as exc:
        return "FAIL", f"Failed measuring video duration: {exc}"
    finally:
        container.close()


def _plugin_final_cut_fps_audio(ctx: dict[str, Any]) -> tuple[str, str]:
    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "" or not Path(fp).exists():
        return "BLOCKED", "file_path is missing."

    try:
        container = av.open(str(fp))
    except Exception as exc:
        return "FAIL", f"Could not open final_cut via PyAV: {exc}"

    try:
        if not container.streams.video:
            return "FAIL", "No video stream found in final_cut."
        if len(container.streams.audio) < 1:
            return "FAIL", "final_cut has 0 audio streams (at least 1 required)."
        vs = container.streams.video[0]
        rate = vs.average_rate or vs.base_rate or vs.guessed_rate
        fps = float(rate) if rate else None
        if fps is None:
            frames = sum(1 for _ in container.decode(video=0))
            dur = float(container.duration) / float(av.time_base) if container.duration else 0.0
            fps = (frames / dur) if dur > 0 else 0.0
        if abs(fps - 24.0) <= 0.5:
            return "PASS", f"final_cut is {fps:.2f} fps (24+-0.5) with {len(container.streams.audio)} audio stream(s)."
        return "FAIL", f"final_cut fps {fps:.2f} is outside 24+-0.5 fps."
    except Exception as exc:
        return "FAIL", f"Failed inspecting final_cut streams: {exc}"
    finally:
        container.close()


def _plugin_tts_wav_spec(ctx: dict[str, Any]) -> tuple[str, str]:
    fp = ctx.get("file_path")
    if fp is None or str(fp).strip() == "" or not Path(fp).exists():
        return "BLOCKED", "file_path is missing."

    try:
        with wave.open(str(fp), "rb") as wf:
            framerate = wf.getframerate()
            nchannels = wf.getnchannels()
            sampwidth = wf.getsampwidth()
            nframes = wf.getnframes()
            raw = wf.readframes(nframes)
    except (wave.Error, EOFError, OSError) as exc:
        return "FAIL", f"Invalid WAV file: {exc}"

    issues: list[str] = []
    if framerate != 24000:
        issues.append(f"sample_rate={framerate}Hz (expected 24000Hz)")
    if nchannels != 1:
        issues.append(f"channels={nchannels} (expected 1 mono)")
    if sampwidth != 2:
        issues.append(f"sampwidth={sampwidth} (expected 2 / 16-bit PCM)")
    if nframes == 0 or len(raw) < 2:
        issues.append("0 audio frames")

    if issues:
        return "FAIL", "TTS WAV spec mismatch: " + ", ".join(issues)

    sample_count = len(raw) // 2
    samples = struct.unpack(f"<{sample_count}h", raw[: sample_count * 2])
    rms = math.sqrt(sum(s * s for s in samples) / sample_count) if sample_count else 0.0
    if rms <= 0.0:
        return "FAIL", "TTS WAV contains silent audio (RMS == 0)."
    return "PASS", f"24000 Hz, mono, 16-bit PCM WAV verified (RMS={rms:.1f})."


PLUGIN_REGISTRY = {
    "file_readable": _plugin_file_readable,
    "video_resolution_match": _plugin_video_resolution_match,
    "aspect_ratio_match": _plugin_aspect_ratio_match,
    "video_duration_match": _plugin_video_duration_match,
    "final_cut_fps_audio": _plugin_final_cut_fps_audio,
    "tts_wav_spec": _plugin_tts_wav_spec,
}


def _parse_scopes(scopes: list[str] | tuple[str, ...] | str | None, scope: str | None = None) -> list[str]:
    raw = scopes if scopes is not None else scope
    if raw is None:
        return ["all"]
    if isinstance(raw, str):
        items = [s.strip().lower() for s in raw.split(",") if s.strip()]
        return items or ["all"]
    items = []
    for entry in raw:
        for part in str(entry).split(","):
            cleaned = part.strip().lower()
            if cleaned:
                items.append(cleaned)
    return items or ["all"]


def run_checks(
    *,
    scopes: list[str] | tuple[str, ...] | str | None = None,
    scope: str | None = None,
    file_path: Path | str | None = None,
    expected_res: str | None = None,
    aspect: str | None = None,
    expected_duration: float | None = None,
    sheet_path: Path | str | None = None,
    drift_out_path: Path | str | None = None,
    rubric_verdicts: dict[str, Any] | None = None,
    rules_path: Path | str | None = None,
    include_disabled: bool = False,
) -> dict[str, Any]:
    req_scopes = _parse_scopes(scopes, scope)
    req_scope_set = set(req_scopes)
    rules = load_rules(rules_path)
    rubric_map = rubric_verdicts or {}

    drift_check_path: str | None = None
    drift_check_error: str | None = None
    if sheet_path is not None and file_path is not None:
        sp = Path(sheet_path)
        vp = Path(file_path)
        if sp.exists() and sp.is_file() and vp.exists() and vp.is_file() and vp.stat().st_size > 0:
            out_p = Path(drift_out_path) if drift_out_path else (vp.parent / f"{vp.stem}_drift_check.jpg")
            try:
                built = drift_check.build_binary_drift_check(sp, vp, out_p)
                drift_check_path = str(built)
            except Exception as exc:
                drift_check_error = str(exc)

    results: list[dict[str, Any]] = []
    counts = {"PASS": 0, "FAIL": 0, "BLOCKED": 0, "NA": 0}

    for rule in rules:
        status = str(rule.get("status") or "active").strip().lower()
        if status != "active" and not include_disabled:
            continue

        rule_scopes = {s.strip().lower() for s in str(rule.get("scope") or "").split(",") if s.strip()}
        if "all" not in rule_scopes and not (rule_scopes & req_scope_set):
            continue

        rid = str(rule.get("rule_id") or "")
        kind = str(rule.get("kind") or "rubric").strip().lower()
        plugin_name = str(rule.get("plugin_name") or "").strip()
        plugin_params = dict(rule.get("plugin_params") or {})

        if kind == "deterministic":
            plugin_fn = PLUGIN_REGISTRY.get(plugin_name)
            if plugin_fn is None:
                verdict, detail = "BLOCKED", f"Unknown deterministic plugin: {plugin_name!r}"
            else:
                ctx = {
                    **plugin_params,
                    "file_path": file_path,
                    "expected_res": expected_res if expected_res is not None else plugin_params.get("expected_res"),
                    "aspect": aspect if aspect is not None else plugin_params.get("aspect"),
                    "expected_duration": (
                        expected_duration if expected_duration is not None else plugin_params.get("expected_duration")
                    ),
                    "sheet_path": sheet_path,
                }
                verdict, detail = plugin_fn(ctx)
        else:
            if rid in rubric_map:
                entry = rubric_map[rid]
                if isinstance(entry, dict):
                    raw_v = str(entry.get("verdict") or "BLOCKED").strip().upper()
                    detail = str(entry.get("detail") or entry.get("note") or "Reviewer verdict provided.")
                else:
                    raw_v = str(entry).strip().upper()
                    detail = "Reviewer verdict provided."
                if raw_v in VALID_VERDICTS:
                    verdict = raw_v
                else:
                    verdict = "FAIL"
                    detail = f"Invalid rubric verdict {raw_v!r} for {rid}."
            else:
                verdict = "BLOCKED"
                detail = "Awaiting view_file / reviewer verdict"

        counts[verdict] = counts.get(verdict, 0) + 1
        results.append(
            {
                "rule_id": rid,
                "title": rule.get("title", ""),
                "kind": kind,
                "scope": rule.get("scope", ""),
                "severity": rule.get("severity", "error"),
                "verdict": verdict,
                "detail": detail,
            }
        )

    if counts["FAIL"] > 0:
        overall = "FAIL"
    elif counts["BLOCKED"] > 0:
        overall = "BLOCKED"
    else:
        overall = "PASS"

    report: dict[str, Any] = {
        "overall_verdict": overall,
        "verdict": overall,
        "scopes": req_scopes,
        "file_path": str(file_path) if file_path is not None else None,
        "drift_check_path": drift_check_path,
        "counts": counts,
        "failed_rules": [r["rule_id"] for r in results if r["verdict"] == "FAIL"],
        "blocked_rules": [r["rule_id"] for r in results if r["verdict"] == "BLOCKED"],
        "results": results,
    }
    if drift_check_error is not None:
        report["drift_check_error"] = drift_check_error
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Antigravity AI Filmmaking Director verifier engine.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="List verifier rules from rules.json.")
    p_list.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)
    p_list.add_argument("--scope", default=None, help="Optional scope filter.")
    p_list.add_argument("--status", choices=["active", "disabled"], default=None)

    p_learn = sub.add_parser("learn", help="Record observed failure and promote VR-101+ rule.")
    p_learn.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)
    p_learn.add_argument("--failures", type=Path, default=DEFAULT_FAILURES_PATH)
    p_learn.add_argument("--feedback", required=True)
    p_learn.add_argument("--cause", default="")
    p_learn.add_argument("--title", default=None)
    p_learn.add_argument("--instruction", "--check-instruction", dest="check_instruction", default="")
    p_learn.add_argument("--scope", default="all")
    p_learn.add_argument("--kind", choices=["rubric", "deterministic"], default="rubric")
    p_learn.add_argument("--severity", default="error")
    p_learn.add_argument("--request-id", default="")
    p_learn.add_argument("--shot-id", default="")
    p_learn.add_argument("--asset-ref", default="")
    p_learn.add_argument("--plugin-name", default="")

    p_toggle = sub.add_parser("toggle", help="Activate or disable a verifier rule.")
    p_toggle.add_argument("rule_id_pos", nargs="?", default=None, help="Rule ID (e.g., VR-101).")
    p_toggle.add_argument("--rule-id", dest="rule_id_opt", default=None, help="Rule ID (e.g., VR-101).")
    p_toggle.add_argument("--status", choices=["active", "disabled"], default=None)
    p_toggle.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)

    p_check = sub.add_parser("check", help="Run deterministic + rubric checks for a file/scope.")
    p_check.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)
    p_check.add_argument("--scopes", "--scope", nargs="+", default=None)
    p_check.add_argument("--file", "--file-path", dest="file_path", type=Path, default=None)
    p_check.add_argument("--expected-res", default=None)
    p_check.add_argument("--aspect", default=None)
    p_check.add_argument("--expected-duration", type=float, default=None)
    p_check.add_argument("--sheet", "--sheet-path", dest="sheet_path", type=Path, default=None)
    p_check.add_argument("--drift-out", type=Path, default=None)
    p_check.add_argument("--rubric-verdicts", default=None, help="JSON string or path to JSON dict of VR-xxx verdicts.")

    p_exp = sub.add_parser("export-csv", help="Export rules to CSV matching 03_Verifiers.csv schema.")
    p_exp.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)
    p_exp.add_argument("--out", type=Path, default=None)

    p_imp = sub.add_parser("import-csv", help="Import/merge CSV rows into rules.json.")
    p_imp.add_argument("--csv", type=Path, required=True)
    p_imp.add_argument("--rules", type=Path, default=DEFAULT_RULES_PATH)

    args = parser.parse_args(argv)
    if args.cmd == "list":
        rules = load_rules(args.rules)
        if args.status:
            rules = [r for r in rules if r.get("status") == args.status]
        if args.scope:
            filt = args.scope.strip().lower()
            rules = [
                r
                for r in rules
                if filt in {s.strip().lower() for s in str(r.get("scope") or "").split(",") if s.strip()}
                or "all" in {s.strip().lower() for s in str(r.get("scope") or "").split(",") if s.strip()}
            ]
        print(json.dumps({"rules": rules, "count": len(rules)}, indent=2))
        return 0

    if args.cmd == "learn":
        res = learn_rule(
            feedback=args.feedback,
            cause=args.cause,
            title=args.title,
            check_instruction=args.check_instruction,
            scope=args.scope,
            kind=args.kind,
            severity=args.severity,
            request_id=args.request_id,
            shot_id=args.shot_id,
            asset_ref=args.asset_ref,
            plugin_name=args.plugin_name,
            rules_path=args.rules,
            failures_path=args.failures,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.cmd == "toggle":
        rid = args.rule_id_opt or args.rule_id_pos
        if not rid:
            parser.error("Provide rule_id positionally or via --rule-id.")
        updated = toggle_rule(rid, status=args.status, rules_path=args.rules)
        print(json.dumps(updated, indent=2))
        return 0

    if args.cmd == "check":
        rubric_dict: dict[str, Any] | None = None
        if args.rubric_verdicts:
            rv_raw = args.rubric_verdicts.strip()
            if rv_raw.startswith("{"):
                rubric_dict = json.loads(rv_raw)
            else:
                rubric_dict = json.loads(Path(rv_raw).read_text(encoding="utf-8"))
        report = run_checks(
            scopes=args.scopes,
            file_path=args.file_path,
            expected_res=args.expected_res,
            aspect=args.aspect,
            expected_duration=args.expected_duration,
            sheet_path=args.sheet_path,
            drift_out_path=args.drift_out,
            rubric_verdicts=rubric_dict,
            rules_path=args.rules,
        )
        print(json.dumps(report, indent=2))
        if report["overall_verdict"] == "PASS":
            return 0
        if report["overall_verdict"] == "BLOCKED":
            return 2
        return 1

    if args.cmd == "export-csv":
        rows = export_verifiers_rows(args.rules, include_header=True)
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerows(rows)
        csv_text = buf.getvalue()
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(csv_text, encoding="utf-8")
        else:
            sys.stdout.write(csv_text)
        return 0

    if args.cmd == "import-csv":
        with args.csv.open("r", encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh))
        merged = import_verifiers_rows(rows, rules_path=args.rules)
        print(json.dumps({"imported_count": len(merged), "rules_path": str(args.rules)}, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
