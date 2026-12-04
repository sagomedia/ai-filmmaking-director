#!/usr/bin/env python3
"""Pre-flight linter for Antigravity -> Meta Muse / Google Creative Stack packets.

Validates model lifecycle rules, Outputs = x1 discipline, quality_mode resolution
ladders, duration limits, platform boundaries, prompt hygiene, dialogue/TTS/music
constraints, target_filename rules, and optional credit caps before any browser run.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

try:
    from scripts.credit_budget_estimator import (
        evaluate_dialogue,
        normalize_quality_mode,
        omni_credits,
        resolve_ladder,
        upscale_credits,
        veo_lite_credits,
    )
except ImportError:
    from credit_budget_estimator import (
        evaluate_dialogue,
        normalize_quality_mode,
        omni_credits,
        resolve_ladder,
        upscale_credits,
        veo_lite_credits,
    )


_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".gif"}
_VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}
_AUDIO_EXTS = {".wav", ".mp3", ".aac", ".m4a", ".ogg", ".flac"}


def _normalize_tool(raw_tool: Any) -> str:
    t = str(raw_tool or "").strip().lower()
    if t in {"google_flow", "google flow", "flow"}:
        return "google_flow"
    if t in {"google_ai_studio", "google ai studio", "ai_studio", "aistudio"}:
        return "google_ai_studio"
    if t in {"google_flow_music", "google flow music", "flow_music", "flowmusic"}:
        return "google_flow_music"
    return t


def _normalize_res(val: Any) -> str | None:
    if val is None:
        return None
    s = str(val).strip()
    if not s:
        return None
    low = s.lower()
    if low == "4k":
        return "4K"
    if low == "none":
        return "none"
    if low in {"360p", "720p", "1080p", "2k", "1k"}:
        return low.upper() if low in {"2k", "1k"} else low
    return s


def _inspect_references(packet: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    image_refs: list[dict[str, Any]] = []
    video_refs: list[dict[str, Any]] = []
    audio_refs: list[str] = []

    def _classify_item(item: Any, hint: str = "") -> None:
        if item is None:
            return
        if isinstance(item, dict):
            rtype = str(item.get("type") or item.get("kind") or item.get("media_type") or hint).strip().lower()
            rpath = str(
                item.get("path")
                or item.get("file")
                or item.get("filename")
                or item.get("name")
                or item.get("url")
                or ""
            ).strip()
            rdur = item.get("duration_s") if item.get("duration_s") is not None else item.get("duration")
            suffix = Path(rpath.split("?")[0]).suffix.lower() if rpath else ""
            if rtype == "audio" or suffix in _AUDIO_EXTS or rpath.lower().endswith((".wav", ".mp3")):
                audio_refs.append(rpath or rtype)
            elif rtype in {"voice", "character_card", "text"}:
                return
            elif rtype == "video" or suffix in _VIDEO_EXTS:
                video_refs.append({"path": rpath, "duration_s": rdur})
            elif rtype == "image" or suffix in _IMAGE_EXTS or hint == "image" or not rtype:
                image_refs.append({"path": rpath})
        elif isinstance(item, str):
            s = item.strip()
            if not s:
                return
            low = s.lower()
            if low.startswith("@voice"):
                return
            suffix = Path(s.split("?")[0]).suffix.lower()
            if hint == "audio" or suffix in _AUDIO_EXTS or low.endswith((".wav", ".mp3")):
                audio_refs.append(s)
            elif hint == "video" or suffix in _VIDEO_EXTS:
                video_refs.append({"path": s, "duration_s": packet.get("video_ref_duration_s")})
            else:
                image_refs.append({"path": s})

    refs = packet.get("references")
    if isinstance(refs, dict):
        for key, val in refs.items():
            k_low = str(key).lower()
            hint = "audio" if "audio" in k_low else ("video" if "video" in k_low else ("image" if "image" in k_low else ""))
            if isinstance(val, list):
                for entry in val:
                    _classify_item(entry, hint=hint)
            else:
                _classify_item(val, hint=hint)
    elif isinstance(refs, list):
        for entry in refs:
            _classify_item(entry)

    for key, hint in (
        ("reference_images", "image"),
        ("image_refs", "image"),
        ("reference_videos", "video"),
        ("video_refs", "video"),
        ("audio_refs", "audio"),
        ("reference_audio", "audio"),
        ("audio_file", "audio"),
    ):
        val = packet.get(key)
        if val is None:
            continue
        if isinstance(val, int) and not isinstance(val, bool):
            target = image_refs if hint == "image" else (video_refs if hint == "video" else None)
            if target is not None and val > len(target):
                for idx in range(val - len(target)):
                    if hint == "video":
                        target.append({"path": f"video_{idx}", "duration_s": packet.get("video_ref_duration_s")})
                    else:
                        target.append({"path": f"image_{idx}"})
            elif hint == "audio" and val > 0:
                audio_refs.append(f"audio_count:{val}")
        elif isinstance(val, list):
            for entry in val:
                _classify_item(entry, hint=hint)
        else:
            _classify_item(val, hint=hint)

    if packet.get("video_ref_duration_s") is not None and video_refs:
        for vr in video_refs:
            if vr.get("duration_s") is None:
                vr["duration_s"] = packet.get("video_ref_duration_s")

    return image_refs, video_refs, audio_refs


def lint_packet(packet: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(packet, dict):
        return {
            "verdict": "FAIL",
            "errors": ["Packet must be a JSON object/dict."],
            "warnings": [],
            "estimated_credits": 0,
            "quality_mode": "NORMAL",
        }

    tool = _normalize_tool(packet.get("tool"))
    stage = str(packet.get("stage") or "").strip().lower()
    model_raw = str(packet.get("model") or "").strip()
    model_norm = re.sub(r"\s+", " ", re.sub(r"[-_]+", " ", model_raw.lower())).strip()

    mode_val = packet.get("mode")
    if isinstance(mode_val, list):
        mode_lower = " ".join(str(x) for x in mode_val).lower()
    else:
        mode_lower = str(mode_val or "").strip().lower()

    plan_tier = str(packet.get("plan_tier") or packet.get("plan") or "pro").strip().lower()
    if plan_tier not in {"free", "plus", "pro", "ultra"}:
        errors.append(f"Invalid plan_tier {plan_tier!r}; expected free, plus, pro, or ultra.")

    try:
        quality_mode = normalize_quality_mode(packet.get("quality_mode"))
    except ValueError as exc:
        errors.append(str(exc))
        quality_mode = "NORMAL"

    # 1. Retired models check
    retired_patterns = (
        (r"\bveo\s+3\.1\s+fast\b", "Veo 3.1 Fast"),
        (r"\bveo\s+3\.1\s+quality\b", "Veo 3.1 Quality"),
        (r"\bomni\s+1\.1\b", "Omni 1.1"),
        (r"\bomni\s+flash\s+1\.1\b", "Omni Flash 1.1"),
        (r"\bveo\s+extend\b", "Veo Extend"),
        (r"\bnano\s+banana\s+2\b(?!\.\d|\s*lite\b)", "Nano Banana 2"),
    )
    for pat, label in retired_patterns:
        if re.search(pat, model_norm):
            errors.append(f"Retired model '{label}' is blocked; route to active Dec 2026 models.")

    is_veo_lite = "veo" in model_norm and "lite" in model_norm
    is_omni = ("omni" in model_norm and "1.1" not in model_norm) or (
        stage in {"video_draft", "video_upscale"} and not model_norm
    )

    # 2. Outputs == 1 discipline
    outputs_raw = packet.get("outputs", 1)
    outputs = 1
    try:
        if isinstance(outputs_raw, bool):
            raise ValueError("bool not valid for outputs")
        outputs = int(outputs_raw)
        if outputs < 1:
            errors.append(f"outputs must be >= 1 (got {outputs}).")
        elif outputs != 1:
            reason = packet.get("allow_multi_output_reason")
            if not isinstance(reason, str) or not reason.strip():
                errors.append(
                    f"outputs={outputs} is blocked unless allow_multi_output_reason is a non-empty string."
                )
    except (TypeError, ValueError):
        errors.append(f"Invalid outputs value: {outputs_raw!r}.")

    # 3. Duration checks
    dur_raw = packet.get("duration_s") if packet.get("duration_s") is not None else packet.get("duration")
    dur: int | None = None
    if dur_raw is not None:
        try:
            if isinstance(dur_raw, bool):
                raise ValueError("bool not valid for duration")
            dur_f = float(dur_raw)
            if not dur_f.is_integer():
                errors.append(f"duration_s must be a whole integer number of seconds (got {dur_raw!r}).")
                dur = int(round(dur_f))
            else:
                dur = int(dur_f)
        except (TypeError, ValueError):
            errors.append(f"Invalid duration_s value: {dur_raw!r}.")

    if plan_tier == "free" and dur is not None and dur > 10:
        errors.append(f"free plan caps video duration at <=10s (got {dur}s).")

    if is_omni and dur is not None:
        if not 1 <= dur <= 15:
            errors.append(f"Omni 1.2 Flash duration must be 1..15s (got {dur}s).")
        elif dur > 10 and not bool(packet.get("allow_extended_rate")):
            errors.append(
                f"Omni duration {dur}s (>10s) bills at double per-second rate and requires allow_extended_rate=True."
            )

    if is_veo_lite and dur is not None:
        if dur not in {4, 6, 8}:
            errors.append(f"Veo 3.1 Lite only supports 4s, 6s, or 8s clips (got {dur}s).")
        elif "ingredients" in mode_lower and dur != 8:
            errors.append(f"Veo 3.1 Lite Ingredients mode requires 8s duration strictly (got {dur}s).")

    # 4. Free plan & Resolution ladder on video stages
    draft_res: str | None = None
    upscale_target: str | None = None

    if stage == "video_draft":
        draft_res = _normalize_res(packet.get("resolution") or packet.get("res"))
        up_raw = packet.get("upscale_to") if packet.get("upscale_to") is not None else packet.get("upscale")
        upscale_target = _normalize_res(up_raw)
    elif stage == "video_upscale":
        if packet.get("source_res") or packet.get("draft_res"):
            draft_res = _normalize_res(packet.get("source_res") or packet.get("draft_res"))
            if packet.get("upscale_to") is not None:
                upscale_target = _normalize_res(packet.get("upscale_to"))
            elif packet.get("upscale") is not None and str(packet.get("upscale")).strip().lower() != "none":
                upscale_target = _normalize_res(packet.get("upscale"))
            elif packet.get("resolution") or packet.get("res"):
                upscale_target = _normalize_res(packet.get("resolution") or packet.get("res"))
            else:
                upscale_target = _normalize_res(packet.get("upscale"))
        elif packet.get("upscale_to") is not None or packet.get("upscale") is not None:
            draft_res = _normalize_res(packet.get("resolution") or packet.get("res"))
            upscale_target = _normalize_res(
                packet.get("upscale_to") if packet.get("upscale_to") is not None else packet.get("upscale")
            )
        else:
            draft_res = None
            upscale_target = _normalize_res(packet.get("resolution") or packet.get("res"))
    else:
        up_raw = packet.get("upscale_to") if packet.get("upscale_to") is not None else packet.get("upscale")
        upscale_target = _normalize_res(up_raw)
        draft_res = _normalize_res(packet.get("resolution") or packet.get("res"))

    if plan_tier == "free":
        if "extend" in mode_lower:
            errors.append("Extend is not available on the 'free' plan.")
        if stage == "video_upscale" or (
            stage == "video_draft" and upscale_target not in {None, "none"}
        ) or (tool == "google_flow" and stage in {"", "video_edit"} and upscale_target not in {None, "none"}):
            errors.append("free plan does not support Flow video upscaling.")

    if is_veo_lite and stage in {"video_draft", "video_upscale"}:
        if stage == "video_upscale":
            errors.append("Veo 3.1 Lite only renders native 720p and does not support upscaling.")
        if draft_res is not None and draft_res != "720p":
            errors.append(f"Veo 3.1 Lite only renders at 720p (got {draft_res!r}).")
        if upscale_target not in {None, "none"}:
            errors.append(f"Veo 3.1 Lite does not support upscale={upscale_target!r} (must be 'none').")

    if is_omni and stage in {"video_draft", "video_upscale"}:
        if quality_mode == "NORMAL":
            eff_draft = draft_res or "360p"
            eff_up = upscale_target or ("720p" if stage == "video_upscale" else "none")
            if eff_draft != "360p":
                errors.append(f"NORMAL quality_mode requires 360p draft/source resolution (got {eff_draft!r}).")
            if stage == "video_upscale" and eff_up != "720p":
                errors.append(f"NORMAL quality_mode video_upscale must target '720p' (got {eff_up!r}).")
            elif eff_up not in {"720p", "none"}:
                errors.append(
                    f"NORMAL quality_mode forbids {eff_up!r} upscaling; only '720p' or 'none' allowed."
                )
            draft_res = eff_draft
            if stage == "video_upscale":
                upscale_target = eff_up
        elif quality_mode == "HQ":
            if plan_tier == "free":
                errors.append("HQ quality_mode is not allowed on the 'free' plan.")
            eff_draft = draft_res or "720p"
            eff_up = upscale_target or ("1080p" if stage == "video_upscale" else "none")
            if eff_draft != "720p":
                errors.append(f"HQ quality_mode requires 720p draft/source resolution (got {eff_draft!r}).")
            if stage == "video_upscale" and eff_up != "1080p":
                errors.append(f"HQ quality_mode video_upscale must target '1080p' (got {eff_up!r}).")
            elif eff_up not in {"1080p", "none"}:
                errors.append(f"HQ quality_mode requires upscale '1080p' or 'none' (got {eff_up!r}).")
            draft_res = eff_draft
            if stage == "video_upscale":
                upscale_target = eff_up
        elif quality_mode == "ULTRA_4K":
            if plan_tier != "ultra":
                errors.append(f"ULTRA_4K quality_mode requires plan_tier == 'ultra' (got {plan_tier!r}).")
            eff_draft = draft_res or "720p"
            eff_up = upscale_target
            if eff_draft != "720p":
                errors.append(
                    f"ULTRA_4K requires 720p draft/source resolution; 360p->4K & 1080p->4K are rejected (got {eff_draft!r})."
                )
            if stage == "video_upscale":
                if eff_up != "4K":
                    errors.append(f"ULTRA_4K video_upscale must target '4K' (got {eff_up!r}).")
                upscale_target = eff_up
            else:
                if eff_up is not None and eff_up not in {"4K", "none"}:
                    errors.append(f"ULTRA_4K requires upscale '4K' (got {eff_up!r}).")
            draft_res = eff_draft

    if is_omni and stage not in {"video_draft", "video_upscale", "still"}:
        if quality_mode == "HQ" and plan_tier == "free":
            errors.append("HQ quality_mode is not allowed on the 'free' plan.")
        elif quality_mode == "ULTRA_4K" and plan_tier != "ultra":
            errors.append(f"ULTRA_4K quality_mode requires plan_tier == 'ultra' (got {plan_tier!r}).")

    # 5. Platform boundaries
    if "frames" in mode_lower and "ingredients" in mode_lower:
        errors.append("Cannot mix both 'Frames' and 'Ingredients' in mode.")

    is_video_edit = stage == "video_edit" or any(
        kw in mode_lower for kw in ("video edit", "video_edit", "insert", "remove", "camera")
    )
    if is_video_edit:
        if bool(packet.get("clip_already_extended")):
            errors.append("Video Edit (Insert/Remove/Camera) is blocked on clips that were already extended.")
        edit_turn_raw = packet.get("edit_turn")
        if edit_turn_raw is not None:
            try:
                if int(edit_turn_raw) > 3:
                    errors.append(f"Video Edit is capped at <=3 turns (got edit_turn={edit_turn_raw}).")
            except (TypeError, ValueError):
                errors.append(f"Invalid edit_turn value: {edit_turn_raw!r}.")

    image_refs, video_refs, audio_refs = _inspect_references(packet)
    if tool == "google_flow" and audio_refs:
        errors.append(
            f"External .wav/.mp3 audio references are unsupported on Google Flow: {audio_refs}."
        )
    if "ingredients" in mode_lower:
        if len(image_refs) > 3:
            errors.append(f"Flow Ingredients is capped at <=3 image refs in UI (got {len(image_refs)}).")
        if len(video_refs) > 1:
            errors.append(f"Flow Ingredients is capped at <=1 video ref (got {len(video_refs)}).")
        for vr in video_refs:
            vdur = vr.get("duration_s")
            if vdur is not None:
                try:
                    if float(vdur) > 3.0:
                        errors.append(
                            f"Flow Ingredients video ref {vr.get('path')!r} exceeds 3.0s cap ({vdur}s)."
                        )
                except (TypeError, ValueError):
                    errors.append(f"Invalid video reference duration: {vdur!r}.")

    # 6. Prompt hygiene
    prompt_raw = str(packet.get("prompt") or "")
    text_raw = str(packet.get("text") or "")
    combined_prompt = prompt_raw if prompt_raw else text_raw

    if re.search(r"<\s*(?:first_frame|image_ref_[^>]*)\s*>", combined_prompt, re.IGNORECASE) or (
        "<first_frame>" in combined_prompt.lower() or "<image_ref_" in combined_prompt.lower()
    ):
        errors.append("Deprecated XML reference tags (<FIRST_FRAME> / <IMAGE_REF_N>) are forbidden; use plain English.")

    if stage == "video_draft" and tool == "google_flow":
        if not re.search(r"\bno\s+(?:background\s+)?music\b", combined_prompt, re.IGNORECASE):
            errors.append("Raw Flow video_draft prompt must explicitly include 'no music' (room tone/foley only).")

    if re.search(r"\bcinematic\b", combined_prompt, re.IGNORECASE):
        warnings.append("Prompt contains buzzword 'cinematic'; replace with specific lens, lighting, and movement cues.")
    if re.search(r"\bultra[- ]realistic\b", combined_prompt, re.IGNORECASE):
        warnings.append("Prompt contains buzzword 'ultra-realistic'; replace with concrete texture and optics cues.")

    # 7. Dialogue / TTS / Music rules
    dialogue_text = packet.get("dialogue_text")
    if isinstance(dialogue_text, str) and dialogue_text.strip():
        dlg_dur = dur if dur is not None else 8
        dlg = evaluate_dialogue(dialogue_text, dlg_dur)
        wc = int(dlg["word_count"])
        handle_target = int(dlg["target_words_with_20pct_handle"])
        if dlg_dur <= 10 and wc > 25:
            errors.append(f"Lane A dialogue_text has {wc} words (>25 word ceiling for {dlg_dur}s clip).")
        if dlg.get("quote_warning"):
            warnings.append(
                'dialogue_text contains quotation marks ("); use colon syntax without quotes on Flow to avoid burned captions.'
            )
        if wc > handle_target:
            warnings.append(
                f"dialogue_text ({wc} words) exceeds 20% breath handle target ({handle_target} words for {dlg_dur}s)."
            )

    if tool == "google_ai_studio":
        tts_text = text_raw if text_raw.strip() else prompt_raw
        speech_meta = packet.get("speech_metadata") if isinstance(packet.get("speech_metadata"), dict) else {}
        style_text = " ".join(
            str(x or "") for x in (packet.get("style"), packet.get("speech_style"), speech_meta.get("style"))
        )
        tts_words = [w for w in tts_text.strip().split() if w]
        if len(tts_words) >= 250:
            errors.append(f"Gemini 3.8 TTS prompt/text must be <250 words (got {len(tts_words)} words).")
        if re.search(r"^\s*(?:Speaker\s*[A-Za-z0-9]+|[A-Z][a-z]+)\s*:", tts_text, re.MULTILINE):
            errors.append("Gemini 3.8 TTS text must not include speaker prefixes like 'Speaker 1:' or 'Name:'.")
        if re.search(r"\[[^\]]+\]", tts_text):
            errors.append(
                "Gemini 3.8 TTS text must not include square-bracket stage directions ([laughs]); use <angle-bracket> tags."
            )
        if re.search(r"\b(?:audio\s+profile|director'?s?\s+notes)\b", f"{tts_text}\n{style_text}", re.IGNORECASE):
            errors.append(
                "Legacy 'Audio Profile' / 'Director's Notes' paragraphs are forbidden in Gemini 3.8 TTS."
            )

    if tool == "google_flow_music":
        if packet.get("allow_community_remix") is True:
            errors.append("Lyria 3.5 forbids allow_community_remix=True (must be False).")
        if not bool(packet.get("allow_vocals", False)):
            if packet.get("instrumental") is not True:
                errors.append("Lyria 3.5 requires instrumental=True unless allow_vocals=True.")
            if "no vocals" not in combined_prompt.lower():
                errors.append("Lyria 3.5 prompt must include 'no vocals' unless allow_vocals=True.")
            if packet.get("allow_community_remix") is False:
                pass
            elif packet.get("allow_community_remix") is not True:
                errors.append("Lyria 3.5 requires allow_community_remix=False unless allow_vocals=True.")

    # 8. target_filename validation
    target_filename = packet.get("target_filename")
    if not isinstance(target_filename, str) or not target_filename.strip():
        errors.append("target_filename is required and must be a non-empty string.")
    elif " " in target_filename or not re.fullmatch(r"[A-Za-z0-9._/-]+", target_filename):
        errors.append(
            f"target_filename {target_filename!r} contains invalid characters (no spaces; allowed: [A-Za-z0-9._-/])."
        )

    # 9. Credit estimation & optional budget cap
    est_credits = 0
    eff_dur = dur if dur is not None else 8
    try:
        if is_veo_lite and stage in {"video_draft", "video_upscale", "video_edit", ""}:
            if eff_dur in {4, 6, 8} and plan_tier in {"free", "plus", "pro", "ultra"}:
                est_credits = veo_lite_credits(eff_dur, plan_tier, outputs)
        elif is_omni and stage in {"video_draft", "video_upscale", "video_edit", "extend"}:
            if 1 <= eff_dur <= 15:
                gen_res = draft_res if draft_res in {"360p", "720p"} else ("360p" if quality_mode == "NORMAL" else "720p")
                if stage == "video_upscale":
                    up_tgt = upscale_target or "none"
                    if up_tgt in {"none", "720p", "1080p", "4K"} and plan_tier in {"free", "plus", "pro", "ultra"}:
                        est_credits = upscale_credits(eff_dur, gen_res, up_tgt, plan_tier) * outputs
                elif stage == "video_draft":
                    gen_cr = omni_credits(eff_dur, gen_res, outputs)
                    up_tgt = upscale_target or "none"
                    up_cr = 0
                    if up_tgt in {"720p", "1080p", "4K"} and plan_tier in {"plus", "pro", "ultra"}:
                        up_cr = upscale_credits(eff_dur, gen_res, up_tgt, plan_tier) * outputs
                    est_credits = gen_cr + up_cr
                else:
                    est_credits = omni_credits(eff_dur, gen_res, outputs)
    except ValueError:
        est_credits = 0

    max_credits = packet.get("max_credits")
    if max_credits is not None:
        try:
            max_cr = int(max_credits)
            spent = int(packet.get("credits_spent_so_far") or 0)
            if spent + est_credits > max_cr:
                errors.append(
                    f"Budget cap exceeded: credits_spent_so_far ({spent}) + estimated_credits ({est_credits}) > max_credits ({max_cr})."
                )
        except (TypeError, ValueError):
            errors.append(f"Invalid max_credits / credits_spent_so_far value: {max_credits!r}.")

    return {
        "verdict": "PASS" if not errors else "FAIL",
        "errors": errors,
        "warnings": warnings,
        "estimated_credits": est_credits,
        "quality_mode": quality_mode,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint a Google Creative Stack generation packet.")
    parser.add_argument(
        "--packet",
        required=True,
        help="Path to packet JSON file, or '-' to read JSON from stdin.",
    )
    args = parser.parse_args(argv)

    if args.packet == "-":
        raw = sys.stdin.read()
    else:
        raw = Path(args.packet).read_text(encoding="utf-8")

    packet = json.loads(raw)
    result = lint_packet(packet)
    print(json.dumps(result, indent=2))
    return 0 if result["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
