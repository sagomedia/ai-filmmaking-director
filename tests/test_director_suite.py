#!/usr/bin/env python3
"""Comprehensive stdlib unittest suite for AI Filmmaking Director."""

from __future__ import annotations

import asyncio
import csv
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
import wave

import av
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts import (  # noqa: E402
    credit_budget_estimator,
    muse_bridge,
    muse_relay,
    preflight_lint,
    verifiers,
    workspace_sync,
)


def _synthesize_mp4(
    out_path: Path,
    *,
    width: int = 360,
    height: int = 640,
    fps: int = 24,
    duration_s: float = 2.0,
    with_audio: bool = False,
) -> Path:
    """Create a real valid MP4 file using PyAV + Pillow (no numpy dependency)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    container = av.open(str(out_path), mode="w")
    try:
        vstream = container.add_stream("libx264", rate=fps)
        vstream.width = width
        vstream.height = height
        vstream.pix_fmt = "yuv420p"

        astream = None
        if with_audio:
            astream = container.add_stream("aac", rate=48000)
            astream.layout = "mono"

        img = Image.new("RGB", (width, height), (45, 110, 190))
        frame_count = max(1, int(round(fps * duration_s)))
        for idx in range(frame_count):
            frame = av.VideoFrame.from_image(img)
            frame.pts = idx
            for pkt in vstream.encode(frame):
                container.mux(pkt)
        for pkt in vstream.encode():
            container.mux(pkt)

        if astream is not None:
            frame_size = 1024
            samples_total = int(round(48000 * duration_s))
            pcm = [0.15 * math.sin(2.0 * math.pi * 440.0 * i / 48000.0) for i in range(frame_size)]
            raw_bytes = struct.pack(f"<{frame_size}f", *pcm)
            pts = 0
            while pts < samples_total:
                af = av.AudioFrame(format=astream.format.name, layout="mono", samples=frame_size)
                af.sample_rate = 48000
                af.pts = pts
                af.time_base = Fraction(1, 48000)
                af.planes[0].update(raw_bytes)
                pts += frame_size
                for pkt in astream.encode(af):
                    container.mux(pkt)
            for pkt in astream.encode():
                container.mux(pkt)
    finally:
        container.close()
    return out_path


def _synthesize_png(out_path: Path, *, width: int = 720, height: int = 1280) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (width, height), (217, 217, 217))
    img.save(out_path, format="PNG")
    return out_path


def _synthesize_wav(
    out_path: Path,
    *,
    sample_rate: int = 24000,
    channels: int = 1,
    sampwidth: int = 2,
    duration_s: float = 0.5,
    amplitude: int = 8000,
) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    nframes = max(1, int(round(sample_rate * duration_s)))
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sampwidth)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(nframes):
            sample = amplitude if (i // 30) % 2 == 0 else -amplitude
            if amplitude == 0:
                sample = 0
            for _ in range(channels):
                if sampwidth == 2:
                    frames.extend(struct.pack("<h", sample))
                elif sampwidth == 1:
                    frames.extend(struct.pack("<B", 128 if amplitude == 0 else 200))
                else:
                    frames.extend(struct.pack("<i", sample << 16))
        wf.writeframes(bytes(frames))
    return out_path


async def _asgi_request(
    app,
    method: str,
    path: str,
    *,
    headers: dict[str, str] | None = None,
    json_body: object | None = None,
    raw_body: bytes | None = None,
) -> tuple[int, dict[str, str], bytes]:
    """Stdlib ASGI 3.0 HTTP caller (no httpx or TestClient required)."""
    query_string = ""
    if "?" in path:
        path, query_string = path.split("?", 1)

    if raw_body is not None:
        body_bytes = raw_body
    elif json_body is not None:
        body_bytes = json.dumps(json_body).encode("utf-8")
    else:
        body_bytes = b""

    req_headers: list[tuple[bytes, bytes]] = []
    has_content_type = False
    if headers:
        for key, val in headers.items():
            kl = key.lower()
            if kl == "content-type":
                has_content_type = True
            req_headers.append((kl.encode("latin-1"), val.encode("latin-1")))
    if json_body is not None and not has_content_type:
        req_headers.append((b"content-type", b"application/json"))
    req_headers.append((b"content-length", str(len(body_bytes)).encode("latin-1")))

    scope = {
        "type": "http",
        "asgi": {"version": "3.0", "spec_version": "2.3"},
        "http_version": "1.1",
        "method": method.upper(),
        "scheme": "http",
        "path": path,
        "raw_path": path.encode("ascii"),
        "query_string": query_string.encode("latin-1"),
        "root_path": "",
        "headers": req_headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8765),
    }

    body_sent = False

    async def receive() -> dict[str, object]:
        nonlocal body_sent
        if not body_sent:
            body_sent = True
            return {"type": "http.request", "body": body_bytes, "more_body": False}
        return {"type": "http.disconnect"}

    status_code = 500
    resp_headers: dict[str, str] = {}
    chunks: list[bytes] = []

    async def send(message: dict[str, object]) -> None:
        nonlocal status_code, resp_headers
        msg_type = message.get("type")
        if msg_type == "http.response.start":
            status_code = int(message["status"])  # type: ignore[arg-type]
            resp_headers = {
                k.decode("latin-1").lower(): v.decode("latin-1")
                for k, v in message.get("headers", [])  # type: ignore[union-attr]
            }
        elif msg_type == "http.response.body":
            chunk = message.get("body", b"")
            if isinstance(chunk, (bytes, bytearray)) and chunk:
                chunks.append(bytes(chunk))

    await app(scope, receive, send)
    return status_code, resp_headers, b"".join(chunks)


def _call_asgi(app, method: str, path: str, **kwargs) -> tuple[int, dict[str, str], dict | str]:
    status, headers, body = asyncio.run(_asgi_request(app, method, path, **kwargs))
    text = body.decode("utf-8") if body else ""
    try:
        parsed = json.loads(text) if text else {}
    except json.JSONDecodeError:
        parsed = text
    return status, headers, parsed


class TestCreditBudgetEstimator(unittest.TestCase):
    def test_resolve_ladder_valid_modes_and_models(self) -> None:
        self.assertEqual(credit_budget_estimator.resolve_ladder("NORMAL", "omni", "pro"), ("360p", "720p"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("NORMAL", "omni", "free"), ("360p", "none"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("HQ", "omni", "pro"), ("720p", "1080p"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("mandatory_hq", "omni", "plus"), ("720p", "1080p"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("ULTRA_4K", "omni", "ultra"), ("720p", "4K"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("4k", "omni", "ultra"), ("720p", "4K"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("NORMAL", "veo-lite", "pro"), ("720p", "none"))
        self.assertEqual(credit_budget_estimator.resolve_ladder("HQ", "Veo 3.1 Lite", "free"), ("720p", "none"))

    def test_resolve_ladder_plan_errors(self) -> None:
        with self.assertRaises(ValueError):
            credit_budget_estimator.resolve_ladder("HQ", "omni", "free")
        with self.assertRaises(ValueError):
            credit_budget_estimator.resolve_ladder("ULTRA_4K", "omni", "free")
        with self.assertRaises(ValueError):
            credit_budget_estimator.resolve_ladder("ULTRA_4K", "omni", "pro")
        with self.assertRaises(ValueError):
            credit_budget_estimator.resolve_ladder("ULTRA_4K", "omni", "plus")

    def test_cli_shot_unlimited_default_vs_explicit_max_credits(self) -> None:
        script = str(REPO_ROOT / "scripts" / "credit_budget_estimator.py")

        proc_normal = subprocess.run(
            [sys.executable, script, "shot", "--model", "omni", "--duration", "8", "--plan", "pro"],
            cwd=str(REPO_ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        normal_data = json.loads(proc_normal.stdout)
        self.assertEqual(normal_data["quality_mode"], "NORMAL")
        self.assertIsNone(normal_data["max_credits"])
        self.assertIsNone(normal_data["within_budget"])
        self.assertEqual(normal_data["shots"][0]["res"], "360p")
        self.assertEqual(normal_data["shots"][0]["upscale"], "720p")
        self.assertEqual(normal_data["shots"][0]["gen_cr"], 8)
        self.assertEqual(normal_data["shots"][0]["upscale_cr"], 0)

        proc_hq = subprocess.run(
            [sys.executable, script, "shot", "--model", "omni", "--duration", "8", "--quality-mode", "hq", "--plan", "pro"],
            cwd=str(REPO_ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        hq_data = json.loads(proc_hq.stdout)
        self.assertEqual(hq_data["quality_mode"], "HQ")
        self.assertIsNone(hq_data["within_budget"])
        self.assertEqual(hq_data["shots"][0]["res"], "720p")
        self.assertEqual(hq_data["shots"][0]["upscale"], "1080p")
        self.assertEqual(hq_data["shots"][0]["gen_cr"], 24)
        self.assertEqual(hq_data["shots"][0]["upscale_cr"], 0)

        proc_ok = subprocess.run(
            [sys.executable, script, "shot", "--model", "omni", "--duration", "8", "--plan", "pro", "--max-credits", "10"],
            cwd=str(REPO_ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        ok_data = json.loads(proc_ok.stdout)
        self.assertEqual(ok_data["max_credits"], 10)
        self.assertIs(ok_data["within_budget"], True)

        proc_over = subprocess.run(
            [sys.executable, script, "shot", "--model", "omni", "--duration", "8", "--plan", "pro", "--max-credits", "9"],
            cwd=str(REPO_ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        over_data = json.loads(proc_over.stdout)
        self.assertEqual(over_data["max_credits"], 9)
        self.assertIs(over_data["within_budget"], False)


class TestPreflightLint(unittest.TestCase):
    def _base_normal_draft(self) -> dict:
        return {
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Omni 1.2 Flash",
            "mode": "Ingredients",
            "quality_mode": "NORMAL",
            "plan_tier": "pro",
            "resolution": "360p",
            "duration_s": 8,
            "outputs": 1,
            "references": ["cast_sheet.png", "room_plate.png"],
            "prompt": "9:16 35mm handheld bathroom mirror shot. Use cast_sheet for face and room_plate for marble sink. Subject smiles into mirror. No music, subtle room tone only.",
            "target_filename": "S01_360p.mp4",
        }

    def test_working_cases_pass(self) -> None:
        # 1. Valid NORMAL 360p x1 draft
        r1 = preflight_lint.lint_packet(self._base_normal_draft())
        self.assertEqual(r1["verdict"], "PASS", r1["errors"])
        self.assertEqual(r1["estimated_credits"], 8)

        # 2. Valid HQ 720p x1 draft
        hq_pkt = {
            **self._base_normal_draft(),
            "quality_mode": "HQ",
            "resolution": "720p",
            "target_filename": "S01_720p.mp4",
        }
        r2 = preflight_lint.lint_packet(hq_pkt)
        self.assertEqual(r2["verdict"], "PASS", r2["errors"])
        self.assertEqual(r2["estimated_credits"], 24)
        self.assertEqual(r2["quality_mode"], "HQ")

        # 3. Valid Veo 3.1 Lite 8s Ingredients
        veo_pkt = {
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Veo 3.1 Lite",
            "mode": "Ingredients",
            "duration_s": 8,
            "resolution": "720p",
            "upscale_to": "none",
            "outputs": 1,
            "references": ["char.png", "bottle.png"],
            "prompt": "9:16 50mm tabletop shot of serum bottle on vanity. No music, gentle water tap foley.",
            "target_filename": "S02_lite_720p.mp4",
        }
        r3 = preflight_lint.lint_packet(veo_pkt)
        self.assertEqual(r3["verdict"], "PASS", r3["errors"])
        self.assertEqual(r3["estimated_credits"], 10)

        # 4. Valid Nano Banana 2.1 still (and Nano Banana 2 Lite)
        still_pkt = {
            "tool": "google_flow",
            "stage": "still",
            "model": "Nano Banana 2.1",
            "outputs": 1,
            "prompt": "3-panel cast sheet on #D9D9D9 light grey background, natural studio softbox.",
            "target_filename": "cast_sheet.png",
        }
        r4 = preflight_lint.lint_packet(still_pkt)
        self.assertEqual(r4["verdict"], "PASS", r4["errors"])
        r4b = preflight_lint.lint_packet({**still_pkt, "model": "Nano Banana 2 Lite"})
        self.assertEqual(r4b["verdict"], "PASS", r4b["errors"])

        # 5. Valid Gemini 3.8 Flash TTS (<250w, no prefixes/brackets)
        tts_pkt = {
            "tool": "google_ai_studio",
            "stage": "audio",
            "model": "Gemini 3.8 Flash TTS",
            "voice": "Aoede",
            "style": "Warm conversational morning pace",
            "text": "<warm> I stopped guessing my morning routine when I found a two-step cleanser that works in thirty seconds.",
            "target_filename": "vo_hook.wav",
        }
        r5 = preflight_lint.lint_packet(tts_pkt)
        self.assertEqual(r5["verdict"], "PASS", r5["errors"])

        # 6. Valid Lyria 3.5
        lyria_pkt = {
            "tool": "google_flow_music",
            "stage": "audio",
            "model": "Lyria 3.5",
            "instrumental": True,
            "allow_community_remix": False,
            "prompt": "Warm upbeat acoustic guitar and soft shaker bed, 108 BPM, instrumental only, no vocals.",
            "target_filename": "music_bed.wav",
        }
        r6 = preflight_lint.lint_packet(lyria_pkt)
        self.assertEqual(r6["verdict"], "PASS", r6["errors"])

    def test_broken_cases_fail(self) -> None:
        base = self._base_normal_draft()
        broken_cases: list[tuple[str, dict]] = []

        # Retired models
        for retired in ("Veo 3.1 Fast", "Veo 3.1 Quality", "Omni 1.1", "Veo Extend", "Nano Banana 2"):
            broken_cases.append((f"retired:{retired}", {**base, "model": retired}))

        # outputs=2 without override
        broken_cases.append(("outputs=2", {**base, "outputs": 2}))

        # NORMAL requesting 1080p upscale or 720p Omni draft
        broken_cases.append(("normal_1080p_draft", {**base, "upscale_to": "1080p"}))
        broken_cases.append(
            (
                "normal_1080p_upscale",
                {**base, "stage": "video_upscale", "source_res": "360p", "upscale_to": "1080p"},
            )
        )
        broken_cases.append(("normal_720p_draft", {**base, "resolution": "720p"}))

        # HQ on free plan
        broken_cases.append(("hq_free_plan", {**base, "quality_mode": "HQ", "resolution": "720p", "plan_tier": "free"}))

        # Frames + Ingredients mix
        broken_cases.append(("frames_plus_ingredients", {**base, "mode": "Frames + Ingredients"}))

        # XML reference tags
        broken_cases.append(("xml_first_frame", {**base, "prompt": "<FIRST_FRAME> hero smiles. No music."}))
        broken_cases.append(("xml_image_ref", {**base, "prompt": "Use <IMAGE_REF_1> here. No music."}))

        # Missing 'No music' on Flow video draft
        broken_cases.append(
            ("missing_no_music", {**base, "prompt": "9:16 35mm handheld mirror shot, room tone only."})
        )

        # Video Edit on clip_already_extended=True or edit_turn > 3
        broken_cases.append(
            ("video_edit_extended", {**base, "stage": "video_edit", "clip_already_extended": True})
        )
        broken_cases.append(("video_edit_turn4", {**base, "stage": "video_edit", "edit_turn": 4}))

        # >3 image refs on Flow Ingredients
        broken_cases.append(("too_many_img_refs", {**base, "references": ["1.png", "2.png", "3.png", "4.png"]}))

        # .wav upload ref on Flow
        broken_cases.append(("wav_on_flow", {**base, "references": ["cast.png", "vo.wav"]}))

        # Veo 3.1 Lite invalid duration 5s or 4s Ingredients
        broken_cases.append(
            (
                "veo_lite_5s",
                {
                    "tool": "google_flow",
                    "stage": "video_draft",
                    "model": "Veo 3.1 Lite",
                    "mode": "Frames",
                    "duration_s": 5,
                    "resolution": "720p",
                    "prompt": "Static bottle shot. No music.",
                    "target_filename": "bad5.mp4",
                },
            )
        )
        broken_cases.append(
            (
                "veo_lite_4s_ingredients",
                {
                    "tool": "google_flow",
                    "stage": "video_draft",
                    "model": "Veo 3.1 Lite",
                    "mode": "Ingredients",
                    "duration_s": 4,
                    "resolution": "720p",
                    "prompt": "Bottle held in hand. No music.",
                    "target_filename": "bad4.mp4",
                },
            )
        )

        # TTS >=250 words / Speaker 1: / [laughs] / Audio Profile
        tts_base = {
            "tool": "google_ai_studio",
            "stage": "audio",
            "model": "Gemini 3.8 Flash TTS",
            "text": "Good morning everyone.",
            "target_filename": "vo.wav",
        }
        broken_cases.append(("tts_250w", {**tts_base, "text": " ".join(["word"] * 250)}))
        broken_cases.append(("tts_speaker_prefix", {**tts_base, "text": "Speaker 1: Good morning."}))
        broken_cases.append(("tts_square_bracket", {**tts_base, "text": "[laughs] Good morning."}))
        broken_cases.append(
            ("tts_audio_profile", {**tts_base, "style": "Audio Profile: studio announcer", "text": "Hello."})
        )

        # Lyria missing instrumental or allow_community_remix=True
        lyria_base = {
            "tool": "google_flow_music",
            "stage": "audio",
            "model": "Lyria 3.5",
            "instrumental": True,
            "allow_community_remix": False,
            "prompt": "Warm beat, no vocals.",
            "target_filename": "bed.wav",
        }
        broken_cases.append(("lyria_missing_instrumental", {k: v for k, v in lyria_base.items() if k != "instrumental"}))
        broken_cases.append(("lyria_remix_true", {**lyria_base, "allow_community_remix": True}))

        # Spaces in target_filename
        broken_cases.append(("filename_spaces", {**base, "target_filename": "bad file name.mp4"}))

        # Exceeded optional max_credits
        broken_cases.append(("exceeded_max_credits", {**base, "max_credits": 10, "credits_spent_so_far": 5}))

        for label, pkt in broken_cases:
            with self.subTest(case=label):
                res = preflight_lint.lint_packet(pkt)
                self.assertEqual(res["verdict"], "FAIL", f"Expected FAIL for {label}, got {res}")
                self.assertTrue(res["errors"], f"Expected non-empty errors for {label}")


class TestVerifiers(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmpdir.name)
        self.rules_path = self.tmp / "rules.json"
        loaded = json.loads((REPO_ROOT / "verifiers" / "rules.json").read_text(encoding="utf-8"))
        base_rules = []
        for rule in loaded.get("rules", []):
            rid = str(rule.get("rule_id") or "").strip().upper()
            parts = rid.split("-")
            if len(parts) == 2 and parts[0] == "VR" and parts[1].isdigit() and int(parts[1]) <= 12:
                base_rules.append(rule)
        self.rules_path.write_text(
            json.dumps({"version": loaded.get("version", 1), "rules": base_rules}, indent=2) + "\n",
            encoding="utf-8",
        )
        self.failures_path = self.tmp / "observed_failures.tsv"
        self.failures_path.write_text(verifiers.FAILURES_HEADER, encoding="utf-8")

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_deterministic_vr001_to_vr006_pass_and_fail(self) -> None:
        portrait_360 = _synthesize_mp4(self.tmp / "portrait_360.mp4", width=360, height=640, fps=24, duration_s=2.0)
        landscape_720 = _synthesize_mp4(
            self.tmp / "landscape_720.mp4", width=1280, height=720, fps=24, duration_s=2.0, with_audio=True
        )
        no_audio_30fps = _synthesize_mp4(
            self.tmp / "no_audio_30fps.mp4", width=1280, height=720, fps=30, duration_s=2.0, with_audio=False
        )
        still_png = _synthesize_png(self.tmp / "still_9x16.png", width=720, height=1280)
        sheet_png = _synthesize_png(self.tmp / "sheet.png", width=1024, height=512)
        wav_ok = _synthesize_wav(self.tmp / "tts_ok.wav", sample_rate=24000, channels=1, sampwidth=2, amplitude=6000)
        wav_bad_rate = _synthesize_wav(self.tmp / "tts_44k.wav", sample_rate=44100, channels=1, sampwidth=2, amplitude=6000)
        wav_silent = _synthesize_wav(self.tmp / "tts_silent.wav", sample_rate=24000, channels=1, sampwidth=2, amplitude=0)

        # Portrait 360x640 video_draft PASS (with rubric verdicts supplied + drift_check generated)
        rep_p = verifiers.run_checks(
            scopes=["video_draft"],
            file_path=portrait_360,
            expected_res="360p",
            aspect="9:16",
            expected_duration=2.0,
            sheet_path=sheet_png,
            drift_out_path=self.tmp / "drift_out.jpg",
            rubric_verdicts={"VR-007": "PASS", "VR-009": "PASS", "VR-010": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_p["overall_verdict"], "PASS", rep_p)
        self.assertTrue(Path(rep_p["drift_check_path"]).is_file())

        # Landscape 1280x720 final_cut PASS (VR-001, VR-003, VR-005 deterministic + rubric)
        rep_fc = verifiers.run_checks(
            scopes=["final_cut"],
            file_path=landscape_720,
            aspect="16:9",
            rubric_verdicts={"VR-008": "PASS", "VR-009": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_fc["overall_verdict"], "PASS", rep_fc)

        # Still PNG PASS
        rep_still = verifiers.run_checks(
            scopes=["still"],
            file_path=still_png,
            aspect="9:16",
            rubric_verdicts={"VR-009": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_still["overall_verdict"], "PASS", rep_still)

        # Valid 24kHz mono 16-bit PCM WAV PASS (VR-001 + VR-006)
        rep_wav = verifiers.run_checks(scopes=["audio"], file_path=wav_ok, rules_path=self.rules_path)
        self.assertEqual(rep_wav["overall_verdict"], "PASS", rep_wav)

        # Failure cases: wrong resolution, wrong aspect, wrong duration
        rep_bad_v = verifiers.run_checks(
            scopes=["video_draft"],
            file_path=portrait_360,
            expected_res="720p",
            aspect="16:9",
            expected_duration=8.0,
            rubric_verdicts={"VR-007": "PASS", "VR-009": "PASS", "VR-010": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_bad_v["overall_verdict"], "FAIL")
        self.assertEqual(set(rep_bad_v["failed_rules"]), {"VR-002", "VR-003", "VR-004"})

        # Failure: final_cut missing audio & wrong fps
        rep_bad_fc = verifiers.run_checks(
            scopes=["final_cut"],
            file_path=no_audio_30fps,
            aspect="16:9",
            rubric_verdicts={"VR-008": "PASS", "VR-009": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_bad_fc["overall_verdict"], "FAIL")
        self.assertIn("VR-005", rep_bad_fc["failed_rules"])

        # Failure: wrong WAV sample rate & silent WAV
        rep_bad_wav = verifiers.run_checks(scopes=["audio"], file_path=wav_bad_rate, rules_path=self.rules_path)
        self.assertEqual(rep_bad_wav["overall_verdict"], "FAIL")
        self.assertIn("VR-006", rep_bad_wav["failed_rules"])

        rep_silent_wav = verifiers.run_checks(scopes=["audio"], file_path=wav_silent, rules_path=self.rules_path)
        self.assertEqual(rep_silent_wav["overall_verdict"], "FAIL")
        self.assertIn("VR-006", rep_silent_wav["failed_rules"])

    def test_missing_file_and_unfilled_rubric_return_blocked(self) -> None:
        missing = self.tmp / "does_not_exist.mp4"
        rep_missing = verifiers.run_checks(
            scopes=["video_draft"],
            file_path=missing,
            expected_res="360p",
            aspect="9:16",
            expected_duration=2.0,
            rubric_verdicts={"VR-007": "PASS", "VR-009": "PASS", "VR-010": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_missing["overall_verdict"], "BLOCKED")
        self.assertNotEqual(rep_missing["overall_verdict"], "PASS")
        self.assertIn("VR-001", rep_missing["blocked_rules"])

        valid_mp4 = _synthesize_mp4(self.tmp / "ok.mp4", width=360, height=640, fps=24, duration_s=2.0)
        rep_unfilled = verifiers.run_checks(
            scopes=["video_draft"],
            file_path=valid_mp4,
            expected_res="360p",
            aspect="9:16",
            expected_duration=2.0,
            rubric_verdicts=None,
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_unfilled["overall_verdict"], "BLOCKED")
        self.assertEqual(set(rep_unfilled["blocked_rules"]), {"VR-007", "VR-009", "VR-010"})

        # Prompt & resources scopes: BLOCKED when omitted, PASS when supplied
        rep_pr_blocked = verifiers.run_checks(scopes=["prompt", "resources"], file_path=valid_mp4, rules_path=self.rules_path)
        self.assertEqual(rep_pr_blocked["overall_verdict"], "BLOCKED")
        self.assertEqual(set(rep_pr_blocked["blocked_rules"]), {"VR-011", "VR-012"})

        rep_pr_pass = verifiers.run_checks(
            scopes=["prompt", "resources"],
            file_path=valid_mp4,
            rubric_verdicts={"VR-011": "PASS", "VR-012": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_pr_pass["overall_verdict"], "PASS")

    def test_learn_rule_evaluates_immediately_and_csv_roundtrip(self) -> None:
        valid_mp4 = _synthesize_mp4(self.tmp / "ok.mp4", width=360, height=640, fps=24, duration_s=2.0)
        learned = verifiers.learn_rule(
            feedback="Top caption clipped by TikTok UI overlay",
            cause="Text placed inside top 14% safe zone",
            scope="resources,ugc",
            kind="rubric",
            request_id="REQ-100",
            shot_id="S01",
            asset_ref="renders/S01.mp4",
            rules_path=self.rules_path,
            failures_path=self.failures_path,
        )
        self.assertEqual(learned["promoted_rule_id"], "VR-101")
        tsv_lines = self.failures_path.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(tsv_lines), 2)
        self.assertIn("VR-101", tsv_lines[1])

        # Very next run_checks on 'ugc' evaluates VR-101
        rep_blocked = verifiers.run_checks(
            scopes=["ugc"],
            file_path=valid_mp4,
            rubric_verdicts={"VR-008": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_blocked["overall_verdict"], "BLOCKED")
        self.assertIn("VR-101", rep_blocked["blocked_rules"])

        rep_pass = verifiers.run_checks(
            scopes=["ugc"],
            file_path=valid_mp4,
            rubric_verdicts={"VR-008": "PASS", "VR-101": "PASS"},
            rules_path=self.rules_path,
        )
        self.assertEqual(rep_pass["overall_verdict"], "PASS")
        self.assertIn("VR-101", [r["rule_id"] for r in rep_pass["results"]])

        # Toggle & CSV export/import round-trip
        rows = verifiers.export_verifiers_rows(self.rules_path, include_header=True)
        self.assertEqual(rows[0], verifiers.VERIFIER_CSV_HEADERS)
        # Toggle VR-101 to disabled in exported rows and add VR-102
        for row in rows[1:]:
            if row[0] == "VR-101":
                row[1] = "disabled"
        rows.append(
            [
                "VR-102",
                "active",
                "prompt",
                "rubric",
                "No brand watermark text",
                "Check prompt excludes corner watermarks.",
                "REQ-100",
                "Saw watermark text",
                "2026-12-04T00:00:00Z",
            ]
        )
        merged = verifiers.import_verifiers_rows(rows, rules_path=self.rules_path)
        by_id = {r["rule_id"]: r for r in merged}
        self.assertEqual(by_id["VR-001"]["plugin_name"], "file_readable")  # preserved existing metadata
        self.assertEqual(by_id["VR-101"]["status"], "disabled")
        self.assertIn("VR-102", by_id)

        verifiers.toggle_rule("VR-101", status="active", rules_path=self.rules_path)
        reloaded = {r["rule_id"]: r for r in verifiers.load_rules(self.rules_path)}
        self.assertEqual(reloaded["VR-101"]["status"], "active")


class TestMuseRelayAndWorkspaceSync(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmpdir.name)
        self.state_dir = self.tmp / "state"

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def _draft_packet(self, *, req_id: str = "REQ-1", quality_mode: str = "NORMAL", attempt: int = 1) -> dict:
        res = "360p" if quality_mode == "NORMAL" else "720p"
        return {
            "request_id": req_id,
            "shot_id": "S01",
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Omni 1.2 Flash",
            "mode": "Ingredients",
            "quality_mode": quality_mode,
            "plan_tier": "pro",
            "resolution": res,
            "duration_s": 8,
            "outputs": 1,
            "attempt": attempt,
            "references": ["cast_sheet.png"],
            "prompt": "9:16 35mm medium shot at sunlit mirror. No music, room tone only.",
            "target_filename": f"S01_{res}.mp4",
        }

    def test_compile_muse_instruction_and_fallback_chain(self) -> None:
        pkt = self._draft_packet()
        inst = muse_relay.compile_muse_instruction(pkt, upload_folder_url="https://drive.google.com/drive/folders/abc")
        self.assertIn("https://flow.google.com", inst)
        self.assertIn("Outputs = x1", inst)
        self.assertIn("S01_360p.mp4", inst)
        self.assertIn("DO NOT REWRITE", inst)
        self.assertIn(pkt["prompt"], inst)
        self.assertIn("BLOCKED: <CODE>", inst)

        # Fallback chain with clean env: skips muse-gadget & webhook, lands on manual
        clean_env = {"PATH": "/usr/bin:/bin"}
        res_manual = muse_relay.dispatch_job(
            pkt,
            upload_folder_url="https://drive.google.com/drive/folders/abc",
            state_dir=self.state_dir,
            env=clean_env,
        )
        self.assertTrue(res_manual["dispatched"])
        self.assertEqual(res_manual["transport_used"], "manual")
        self.assertIn("muse-gadget", res_manual["skipped"])
        self.assertIn("webhook", res_manual["skipped"])
        self.assertIn("sheet", res_manual["skipped"])
        self.assertTrue(Path(res_manual["card_path"]).is_file())

        # Fallback chain with sheet backend configured: skips muse-gadget & webhook, lands on sheet
        written: list[dict] = []
        res_sheet = muse_relay.dispatch_job(
            pkt,
            state_dir=self.state_dir,
            sheet_writer=lambda rec: written.append(rec) or "ok",
            env=clean_env,
        )
        self.assertTrue(res_sheet["dispatched"])
        self.assertEqual(res_sheet["transport_used"], "sheet")
        self.assertIn("muse-gadget", res_sheet["skipped"])
        self.assertIn("webhook", res_sheet["skipped"])
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0]["status"], "READY_FOR_MUSE")

        # Dedicated video_upscale instruction must target Upscale button and NOT Click Generate
        upscale_pkt = {
            **pkt,
            "stage": "video_upscale",
            "source_res": "360p",
            "resolution": "720p",
            "upscale_to": "720p",
            "source_clip": "https://drive.google.com/file/d/fid_360/view",
            "target_filename": "S01_720p.mp4",
        }
        up_inst = muse_relay.compile_muse_instruction(
            upscale_pkt, upload_folder_url="https://drive.google.com/drive/folders/abc"
        )
        self.assertIn("DO NOT generate a new video", up_inst)
        self.assertIn("Upscale", up_inst)
        self.assertIn("720p", up_inst)
        self.assertIn("S01_720p.mp4", up_inst)
        self.assertIn("BLOCKED: <CODE>", up_inst)
        self.assertNotIn("Click Generate", up_inst)

        # Dict reference with Drive URL must extract file_id and mention Google Drive connector
        drive_pkt = {
            **pkt,
            "references": [
                {
                    "slot": "Start Frame (First Frame)",
                    "type": "image",
                    "filename": "S02_start_v2.png",
                    "url": "https://drive.google.com/file/d/1Qjidr-WJ32KeHww39PcMlhQVQ3Cg9Yc1/view",
                    "role": "Keep hero cup locked",
                }
            ],
        }
        drive_inst = muse_relay.compile_muse_instruction(
            drive_pkt,
            upload_folder_url="https://drive.google.com/drive/folders/1Gg7djXQGgANUDCOrTkoV1MwUYl2mfNns",
        )
        self.assertIn("file_id=1Qjidr-WJ32KeHww39PcMlhQVQ3Cg9Yc1", drive_inst)
        self.assertIn("folder_id=1Gg7djXQGgANUDCOrTkoV1MwUYl2mfNns", drive_inst)
        self.assertIn("Google Drive connector", drive_inst)
        self.assertIn("NOT browser drive.google.com", drive_inst)

        upscale_pkt = {
            **drive_pkt,
            "stage": "video_upscale",
            "source_res": "360p",
            "resolution": "720p",
            "upscale_to": "720p",
            "target_filename": "S02_720p.mp4",
            "flow_project_url": "https://flow.google.com/project/proj-999",
        }
        upscale_inst = muse_relay.compile_muse_instruction(
            upscale_pkt,
            upload_folder_url="https://drive.google.com/drive/folders/1Gg7djXQGgANUDCOrTkoV1MwUYl2mfNns",
        )
        self.assertIn("1. Open exact URL: https://flow.google.com/project/proj-999", upscale_inst)
        self.assertIn("columns `G`", upscale_inst)
        self.assertNotIn("Mode =", upscale_inst)
        self.assertNotIn("Start Frame (First Frame)", upscale_inst)

    def test_workbook_lifecycle_upscale_blocker_retry_pause_and_trace(self) -> None:
        store = workspace_sync.WorkbookStore(state_dir=self.state_dir, backend="local-json")
        clean_env = {"PATH": "/usr/bin:/bin"}
        tsv_path = self.state_dir / "REQ-N" / "decisions.tsv"

        # 1. init-request & NORMAL PASS -> auto-queues 720p upscale (lint-valid!)
        store.submit_request({"request_id": "REQ-N", "quality_mode": "NORMAL", "plan_tier": "pro"})
        pkt_n = self._draft_packet(req_id="REQ-N", quality_mode="NORMAL")
        disp_n = workspace_sync.enqueue_and_dispatch(store, pkt_n, state_dir=self.state_dir, tsv_path=tsv_path, env=clean_env)
        job_id_n = disp_n["job"]["job_id"]
        self.assertEqual(disp_n["job"]["status"], "READY_FOR_MUSE")

        ret_n = workspace_sync.record_muse_return(
            store,
            job_id_n,
            file_id="fid_360",
            file_url="https://drive.google.com/file/d/fid_360/view",
            credits_actual=8,
            blocker_reason="flow_project_url=https://flow.google.com/project/proj-n",
        )
        self.assertEqual(ret_n["status"], "ASSET_READY")
        self.assertEqual(store.get_request("REQ-N")["credits_used"], 8)

        ver_n = workspace_sync.complete_verification(store, job_id_n, report={"overall_verdict": "PASS"}, base_packet=pkt_n)
        self.assertEqual(ver_n["action"], "upscale_queued")
        up_job_n = ver_n["next_job"]
        self.assertEqual(up_job_n["job_id"], f"{job_id_n}_upscale")
        self.assertEqual(up_job_n["resolution"], "720p")
        up_pkt_n = json.loads(up_job_n["packet_json"])
        self.assertEqual(up_pkt_n.get("flow_project_url"), "https://flow.google.com/project/proj-n")
        self.assertNotIn("references", up_pkt_n)
        self.assertEqual(up_pkt_n.get("source_clip"), "https://flow.google.com/project/proj-n")
        lint_up_n = preflight_lint.lint_packet(up_pkt_n)
        self.assertEqual(lint_up_n["verdict"], "PASS", lint_up_n["errors"])

        # 2. HQ draft PASS -> auto-queues 1080p upscale (lint-valid!)
        store.submit_request({"request_id": "REQ-HQ", "quality_mode": "HQ", "plan_tier": "pro"})
        pkt_hq = self._draft_packet(req_id="REQ-HQ", quality_mode="HQ")
        disp_hq = workspace_sync.enqueue_and_dispatch(store, pkt_hq, state_dir=self.state_dir, env=clean_env)
        job_id_hq = disp_hq["job"]["job_id"]
        workspace_sync.record_muse_return(store, job_id_hq, file_id="fid_720", credits_actual=24)
        ver_hq = workspace_sync.complete_verification(store, job_id_hq, report={"overall_verdict": "PASS"}, base_packet=pkt_hq)
        self.assertEqual(ver_hq["action"], "upscale_queued")
        up_job_hq = ver_hq["next_job"]
        self.assertEqual(up_job_hq["job_id"], f"{job_id_hq}_upscale")
        self.assertEqual(up_job_hq["resolution"], "1080p")
        lint_up_hq = preflight_lint.lint_packet(json.loads(up_job_hq["packet_json"]))
        self.assertEqual(lint_up_hq["verdict"], "PASS", lint_up_hq["errors"])

        # 3. CAPTCHA_GATE blocker -> BLOCKED on both job and request
        store.submit_request({"request_id": "REQ-CAP", "quality_mode": "NORMAL", "plan_tier": "pro"})
        disp_cap = workspace_sync.enqueue_and_dispatch(
            store, self._draft_packet(req_id="REQ-CAP"), state_dir=self.state_dir, env=clean_env
        )
        job_cap_id = disp_cap["job"]["job_id"]
        blocked_job = workspace_sync.record_muse_return(
            store, job_cap_id, blocker_code="CAPTCHA_GATE", blocker_reason="Turnstile challenge"
        )
        self.assertEqual(blocked_job["status"], "BLOCKED")
        self.assertEqual(blocked_job["blocker_code"], "CAPTCHA_GATE")
        self.assertEqual(store.get_request("REQ-CAP")["status"], "BLOCKED")
        self.assertIn("CAPTCHA_GATE", store.get_request("REQ-CAP")["blocker_reason"])

        # 4. 2 consecutive verifier failures -> BLOCKED (TWO_ATTEMPT_LIMIT)
        store.submit_request({"request_id": "REQ-RETRY", "quality_mode": "NORMAL", "plan_tier": "pro"})
        pkt_a1 = self._draft_packet(req_id="REQ-RETRY", attempt=1)
        d1 = workspace_sync.enqueue_and_dispatch(store, pkt_a1, state_dir=self.state_dir, env=clean_env)
        workspace_sync.record_muse_return(store, d1["job"]["job_id"], file_id="f1")
        v1 = workspace_sync.complete_verification(
            store,
            d1["job"]["job_id"],
            report={"overall_verdict": "FAIL", "failed_rules": ["VR-007"]},
            base_packet=pkt_a1,
            max_attempts=2,
        )
        self.assertEqual(v1["action"], "retry")
        self.assertEqual(v1["next_attempt"], 2)

        pkt_a2 = self._draft_packet(req_id="REQ-RETRY", attempt=2)
        d2 = workspace_sync.enqueue_and_dispatch(store, pkt_a2, state_dir=self.state_dir, env=clean_env)
        workspace_sync.record_muse_return(store, d2["job"]["job_id"], file_id="f2")
        v2 = workspace_sync.complete_verification(
            store,
            d2["job"]["job_id"],
            report={"overall_verdict": "FAIL", "failed_rules": ["VR-007"]},
            base_packet=pkt_a2,
            max_attempts=2,
        )
        self.assertEqual(v2["action"], "blocked")
        self.assertEqual(v2["blocker_code"], "TWO_ATTEMPT_LIMIT")
        self.assertEqual(store.get_job(d2["job"]["job_id"])["status"], "BLOCKED")
        self.assertEqual(store.get_request("REQ-RETRY")["status"], "BLOCKED")

        # 5. pause_request -> pickup_request (RESUME.md)
        pause_res = workspace_sync.pause_request(store, "REQ-N", self.state_dir, "Waiting for client note")
        self.assertEqual(pause_res["status"], "PAUSED")
        self.assertTrue(Path(pause_res["resume_path"]).is_file())
        self.assertIn(up_job_n["job_id"], pause_res["paused_jobs"])

        # 6. append_decision tab/newline sanitization
        workspace_sync.append_decision(
            tsv_path,
            request_id="REQ-N",
            shot_id="S01",
            job_id=job_id_n,
            decision="verify\tpass",
            reason="Line 1\nLine 2\twith tab",
        )
        with tsv_path.open("r", encoding="utf-8", newline="") as fh:
            tsv_rows = list(csv.reader(fh, delimiter="\t"))
        self.assertEqual(len(tsv_rows[0]), 7)
        for row in tsv_rows[1:]:
            self.assertEqual(len(row), 7)
            for cell in row:
                self.assertNotIn("\n", cell)
                self.assertNotIn("\t", cell)

        pickup_res = workspace_sync.pickup_request(store, "REQ-N", self.state_dir)
        self.assertEqual(pickup_res["request"]["status"], "PAUSED")
        self.assertTrue(any(j["job_id"] == job_id_n for j in pickup_res["completed_jobs"]))
        self.assertTrue(any(j["job_id"] == up_job_n["job_id"] for j in pickup_res["pending_jobs"]))
        self.assertTrue(pickup_res["recent_decisions"])
        self.assertIn("Waiting for client note", pickup_res["resume_note"])

        # 7. write_run_trace writes all 6 sections
        trace_path = self.state_dir / "REQ-N" / "run_trace.md"
        workspace_sync.write_run_trace(
            trace_path,
            request_row=store.get_request("REQ-N"),
            resources=[{"name": "cast_sheet.png", "status": "reused"}],
            prompts=[{"shot_id": "S01", "model": "Omni 1.2 Flash", "prompt": pkt_n["prompt"]}],
            jobs=store.list_jobs(request_id="REQ-N"),
            verifier_reports=[{"job_id": job_id_n, "overall_verdict": "PASS", "results": [{"rule_id": "VR-001", "verdict": "PASS", "detail": "ok"}]}],
            feedback_notes=[{"feedback": "Clean motion", "promoted_rule_id": ""}],
        )
        trace_text = trace_path.read_text(encoding="utf-8")
        for heading in (
            "## 1. Form Input",
            "## 2. Resources Searched & Used",
            "## 3. Generated Stills & Prompts Sent",
            "## 4. Muse Handoffs & Returned Assets",
            "## 5. Verifier Results",
            "## 6. Post-Review Feedback Notes",
        ):
            self.assertIn(heading, trace_text)


class TestMuseBridgeASGI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmpdir.name)
        self.token = "test-secret-token-123"
        self.auth = {"Authorization": f"Bearer {self.token}"}
        self.app = muse_bridge.create_app(
            state_dir=self.tmp / "bridge_state",
            token=self.token,
            allow_insecure_dev=False,
            allowed_repo_roots=[REPO_ROOT],
        )

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def _valid_packet(self, *, job_id: str = "REQ-B_S01_video_draft_a1") -> dict:
        return {
            "job_id": job_id,
            "request_id": "REQ-B",
            "shot_id": "S01",
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Omni 1.2 Flash",
            "quality_mode": "NORMAL",
            "resolution": "360p",
            "duration_s": 8,
            "outputs": 1,
            "prompt": "9:16 bathroom vanity shot. No music, room tone only.",
            "target_filename": "S01_360p.mp4",
        }

    def test_health_auth_jobs_mcp_and_tasks(self) -> None:
        # 1. GET /health -> 200
        st, _, data = _call_asgi(self.app, "GET", "/health")
        self.assertEqual(st, 200)
        self.assertEqual(data["status"], "ok")

        # 2. Missing / wrong Bearer token on /jobs/next & /mcp -> 401
        for path, method, body in (
            ("/jobs/next", "GET", None),
            ("/mcp", "POST", {"jsonrpc": "2.0", "id": 1, "method": "initialize"}),
        ):
            st_no, _, _ = _call_asgi(self.app, method, path, json_body=body)
            self.assertEqual(st_no, 401)
            st_bad, _, _ = _call_asgi(
                self.app, method, path, headers={"Authorization": "Bearer wrong-token"}, json_body=body
            )
            self.assertEqual(st_bad, 401)

        # 3. POST /jobs rejects invalid packet (400) and accepts valid packet (200)
        invalid_pkt = {"tool": "google_flow", "stage": "video_draft", "model": "Omni 1.1", "target_filename": "bad.mp4"}
        st_inv, _, inv_data = _call_asgi(self.app, "POST", "/jobs", headers=self.auth, json_body={"packet": invalid_pkt})
        self.assertEqual(st_inv, 400)
        self.assertEqual(inv_data["blocker_code"], "LINT_ERROR")

        pkt1 = self._valid_packet(job_id="JOB-REST-1")
        st_ok, _, ok_data = _call_asgi(self.app, "POST", "/jobs", headers=self.auth, json_body={"packet": pkt1})
        self.assertEqual(st_ok, 200)
        self.assertEqual(ok_data["job"]["job_id"], "JOB-REST-1")

        # 4. GET /jobs/next -> claim -> complete
        st_next, _, next_data = _call_asgi(self.app, "GET", "/jobs/next?request_id=REQ-B", headers=self.auth)
        self.assertEqual(st_next, 200)
        self.assertEqual(next_data["job"]["job_id"], "JOB-REST-1")

        st_cl, _, cl_data = _call_asgi(
            self.app, "POST", "/jobs/JOB-REST-1/claim", headers=self.auth, json_body={"worker": "muse-test"}
        )
        self.assertEqual(st_cl, 200)
        self.assertEqual(cl_data["job"]["status"], "IN_PROGRESS")

        st_co, _, co_data = _call_asgi(
            self.app,
            "POST",
            "/jobs/JOB-REST-1/complete",
            headers=self.auth,
            json_body={"file_id": "drive-1", "file_url": "https://drive.google.com/file/d/drive-1/view", "credits_actual": 8},
        )
        self.assertEqual(st_co, 200)
        self.assertEqual(co_data["job"]["status"], "ASSET_READY")

        # Second job for /blocked test
        pkt2 = self._valid_packet(job_id="JOB-REST-2")
        st_ok2, _, _ = _call_asgi(self.app, "POST", "/jobs", headers=self.auth, json_body=pkt2)
        self.assertEqual(st_ok2, 200)
        st_bl, _, bl_data = _call_asgi(
            self.app,
            "POST",
            "/jobs/JOB-REST-2/blocked",
            headers=self.auth,
            json_body={"blocker_code": "CAPTCHA_GATE", "blocker_reason": "Security check"},
        )
        self.assertEqual(st_bl, 200)
        self.assertEqual(bl_data["job"]["status"], "BLOCKED")
        self.assertEqual(bl_data["job"]["blocker_code"], "CAPTCHA_GATE")

        # 5. POST /mcp JSON-RPC 2.0 initialize, tools/list, tools/call
        st_init, _, init_data = _call_asgi(
            self.app, "POST", "/mcp", headers=self.auth, json_body={"jsonrpc": "2.0", "id": 1, "method": "initialize"}
        )
        self.assertEqual(st_init, 200)
        self.assertIn("protocolVersion", init_data["result"])

        st_list, _, list_data = _call_asgi(
            self.app, "POST", "/mcp", headers=self.auth, json_body={"jsonrpc": "2.0", "id": 2, "method": "tools/list"}
        )
        self.assertEqual(st_list, 200)
        tool_names = {t["name"] for t in list_data["result"]["tools"]}
        self.assertTrue({"get_next_job", "claim_job", "submit_job_result", "report_job_blocker"}.issubset(tool_names))

        # Enqueue two MCP jobs and exercise all 4 job tools
        for jid in ("JOB-MCP-1", "JOB-MCP-2"):
            st_j, _, _ = _call_asgi(
                self.app, "POST", "/jobs", headers=self.auth, json_body={"packet": self._valid_packet(job_id=jid)}
            )
            self.assertEqual(st_j, 200)

        def _mcp_call(req_id: int, name: str, arguments: dict) -> dict:
            st_c, _, rpc_resp = _call_asgi(
                self.app,
                "POST",
                "/mcp",
                headers=self.auth,
                json_body={
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "method": "tools/call",
                    "params": {"name": name, "arguments": arguments},
                },
            )
            self.assertEqual(st_c, 200)
            self.assertFalse(rpc_resp["result"]["isError"], rpc_resp)
            return json.loads(rpc_resp["result"]["content"][0]["text"])

        nxt = _mcp_call(3, "get_next_job", {"request_id": "REQ-B"})
        self.assertEqual(nxt["job"]["job_id"], "JOB-MCP-1")

        clm = _mcp_call(4, "claim_job", {"job_id": "JOB-MCP-1", "worker": "muse-mcp"})
        self.assertEqual(clm["job"]["status"], "IN_PROGRESS")

        sub = _mcp_call(5, "submit_job_result", {"job_id": "JOB-MCP-1", "file_id": "f-mcp", "credits_actual": 8})
        self.assertEqual(sub["job"]["status"], "ASSET_READY")

        blk = _mcp_call(
            6,
            "report_job_blocker",
            {"job_id": "JOB-MCP-2", "blocker_code": "QUOTA_EXHAUSTED", "blocker_reason": "Daily limit"},
        )
        self.assertEqual(blk["job"]["status"], "BLOCKED")
        self.assertEqual(blk["job"]["blocker_code"], "QUOTA_EXHAUSTED")

        # 6. POST /tasks rejects disallowed agent name with 400 and outside cwd with 400
        st_task_bad, _, _ = _call_asgi(
            self.app,
            "POST",
            "/tasks",
            headers=self.auth,
            json_body={"agent": "bash", "prompt": "rm -rf /"},
        )
        self.assertEqual(st_task_bad, 400)

        st_task_cwd, _, _ = _call_asgi(
            self.app,
            "POST",
            "/tasks",
            headers=self.auth,
            json_body={"agent": "antigravity", "prompt": "status", "cwd": "/tmp"},
        )
        self.assertEqual(st_task_cwd, 400)

        # Graceful missing CLI binary handling when agent & cwd are valid
        if shutil.which("agy") is None:
            st_task_missing, _, missing_data = _call_asgi(
                self.app,
                "POST",
                "/tasks",
                headers=self.auth,
                json_body={"agent": "antigravity", "prompt": "status", "cwd": str(REPO_ROOT)},
            )
            self.assertEqual(st_task_missing, 200)
            self.assertEqual(missing_data["status"], "failed")
            self.assertEqual(missing_data["returncode"], 127)


class TestCrossModuleCLIsAndSchemas(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmpdir.name)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_sheet_csv_templates_match_code_schemas(self) -> None:
        with (REPO_ROOT / "templates" / "sheets" / "01_Requests.csv").open("r", encoding="utf-8", newline="") as fh:
            req_rows = list(csv.reader(fh))
        self.assertEqual(req_rows[0], workspace_sync.REQUEST_COLUMNS)
        self.assertGreaterEqual(len(req_rows), 2)

        with (REPO_ROOT / "templates" / "sheets" / "02_Jobs.csv").open("r", encoding="utf-8", newline="") as fh:
            job_rows = list(csv.reader(fh))
        self.assertEqual(job_rows[0], workspace_sync.JOB_COLUMNS)

        with (REPO_ROOT / "templates" / "sheets" / "03_Verifiers.csv").open("r", encoding="utf-8", newline="") as fh:
            ver_rows = list(csv.reader(fh))
        self.assertEqual(ver_rows[0], verifiers.VERIFIER_CSV_HEADERS)
        self.assertEqual(ver_rows[0], workspace_sync.VERIFIER_COLUMNS)
        ids = [r[0] for r in ver_rows[1:]]
        self.assertEqual(ids, [f"VR-{i:03d}" for i in range(1, 13)])

    def test_workspace_sync_cli_init_request_ultra_4k_veo_lite_and_blocked_report(self) -> None:
        state_dir = self.tmp / "cli_state"
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "workspace_sync.py"),
                "--backend",
                "local-json",
                "--env-file",
                str(self.tmp / "isolated.env"),
                "--state-dir",
                str(state_dir),
                "init-request",
                "--request",
                "REQ-CLI-01",
                "--what-i-want",
                "15s vertical skincare demo",
            ],
            cwd=str(REPO_ROOT),
            check=True,
            capture_output=True,
            text=True,
        )
        init_row = json.loads(proc.stdout)
        self.assertEqual(init_row["request_id"], "REQ-CLI-01")
        self.assertEqual(init_row["quality_mode"], "NORMAL")
        self.assertEqual(init_row["autonomy_mode"], "FULL_AUTO")
        self.assertEqual(init_row["plan_tier"], "pro")
        self.assertIsNone(init_row["max_credits"])

        store = workspace_sync.WorkbookStore(state_dir=state_dir, backend="local-json")
        clean_env = {"PATH": "/usr/bin:/bin"}

        # ULTRA_4K draft PASS -> queues 4K upscale (lint-valid)
        store.submit_request({"request_id": "REQ-U4K", "quality_mode": "ULTRA_4K", "plan_tier": "ultra"})
        pkt_u4k = {
            "request_id": "REQ-U4K",
            "shot_id": "S01",
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Omni 1.2 Flash",
            "mode": "Ingredients",
            "quality_mode": "ULTRA_4K",
            "plan_tier": "ultra",
            "resolution": "720p",
            "duration_s": 8,
            "outputs": 1,
            "references": ["cast.png"],
            "prompt": "9:16 35mm product reveal. No music, room tone only.",
            "target_filename": "S01_720p.mp4",
        }
        d_u4k = workspace_sync.enqueue_and_dispatch(store, pkt_u4k, state_dir=state_dir, env=clean_env)
        workspace_sync.record_muse_return(store, d_u4k["job"]["job_id"], file_id="fid_u4k")
        v_u4k = workspace_sync.complete_verification(
            store, d_u4k["job"]["job_id"], report={"overall_verdict": "PASS"}, base_packet=pkt_u4k
        )
        self.assertEqual(v_u4k["action"], "upscale_queued")
        self.assertEqual(v_u4k["next_job"]["resolution"], "4K")
        self.assertEqual(preflight_lint.lint_packet(json.loads(v_u4k["next_job"]["packet_json"]))["verdict"], "PASS")

        # Veo 3.1 Lite draft PASS -> done (no upscale)
        store.submit_request({"request_id": "REQ-LITE", "quality_mode": "NORMAL", "plan_tier": "pro"})
        pkt_lite = {
            "request_id": "REQ-LITE",
            "shot_id": "S01",
            "tool": "google_flow",
            "stage": "video_draft",
            "model": "Veo 3.1 Lite",
            "mode": "Ingredients",
            "plan_tier": "pro",
            "resolution": "720p",
            "duration_s": 8,
            "outputs": 1,
            "references": ["cast.png"],
            "prompt": "9:16 35mm ambient vanity shot. No music.",
            "target_filename": "S01_lite.mp4",
        }
        d_lite = workspace_sync.enqueue_and_dispatch(store, pkt_lite, state_dir=state_dir, env=clean_env)
        workspace_sync.record_muse_return(store, d_lite["job"]["job_id"], file_id="fid_lite")
        v_lite = workspace_sync.complete_verification(
            store, d_lite["job"]["job_id"], report={"overall_verdict": "PASS"}, base_packet=pkt_lite
        )
        self.assertEqual(v_lite["action"], "done")
        self.assertIsNone(v_lite["next_job"])

        # Verifier BLOCKED report propagates blocked_rules to job.failed_rules
        rules_copy = self.tmp / "rules.json"
        shutil.copy2(REPO_ROOT / "verifiers" / "rules.json", rules_copy)
        mp4 = _synthesize_mp4(self.tmp / "sample.mp4", width=360, height=640, fps=24, duration_s=2.0)
        blocked_report = verifiers.run_checks(
            scopes=["video_draft"],
            file_path=mp4,
            expected_res="360p",
            aspect="9:16",
            expected_duration=2.0,
            rubric_verdicts=None,
            rules_path=rules_copy,
        )
        self.assertEqual(blocked_report["overall_verdict"], "BLOCKED")

        store.submit_request({"request_id": "REQ-BLK", "quality_mode": "NORMAL", "plan_tier": "pro"})
        pkt_blk = {
            **pkt_u4k,
            "request_id": "REQ-BLK",
            "quality_mode": "NORMAL",
            "plan_tier": "pro",
            "resolution": "360p",
            "target_filename": "S01_360p.mp4",
        }
        d_blk = workspace_sync.enqueue_and_dispatch(store, pkt_blk, state_dir=state_dir, env=clean_env)
        workspace_sync.record_muse_return(store, d_blk["job"]["job_id"], file_id="fid_blk")
        v_blk = workspace_sync.complete_verification(
            store, d_blk["job"]["job_id"], report=blocked_report, base_packet=pkt_blk
        )
        self.assertEqual(v_blk["action"], "blocked")
        self.assertEqual(v_blk["blocker_code"], "VERIFIER_FAILED")
        saved_blk_job = store.get_job(d_blk["job"]["job_id"])
        self.assertIn("VR-007", saved_blk_job["failed_rules"])

    def test_gsheets_batch_writes_row_lookup_and_pull(self) -> None:
        state_dir = self.tmp / "gs_state"
        rules_copy = self.tmp / "rules.json"
        shutil.copy2(REPO_ROOT / "verifiers" / "rules.json", rules_copy)

        captured_batches: list[dict[str, object]] = []
        sheet_requests_col_a = [["request_id"], ["REQ-001"]]
        sheet_jobs_col_a = [["job_id"]]

        def fake_which(name: str) -> str | None:
            if name == "gsheets":
                return "/opt/antigravity/bin/gsheets"
            return shutil.which(name)

        def fake_run(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if cmd[:3] == ["gsheets", "auth", "status"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="Authentication Status: Logged in\n", stderr="")
            if cmd[:3] == ["gsheets", "readonly", "read"]:
                rng = cmd[4]
                if rng == "Requests!A:A":
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(sheet_requests_col_a), stderr="")
                if rng == "Jobs!A:A":
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(sheet_jobs_col_a), stderr="")
                if rng == "Requests!A:R":
                    rows = [
                        workspace_sync.REQUEST_COLUMNS,
                        [
                            "REQ-001", "2026-12-04T00:00:00Z", "Product promo, with comma", "Line 1\nLine 2",
                            "https://drive.google.com/drive/folders/abc", "ugc", "9:16", "mandatory-hq",
                            "FULL_AUTO", "pro", "", "IN_PROGRESS", "50%", "24", "", "", "", "",
                        ],
                        [
                            "REQ-002", "2026-12-04T01:00:00Z", "New form row", "", "", "ugc", "9:16",
                            "NORMAL", "FULL_AUTO", "pro", "40", "QUEUED", "0%", "0", "", "", "", "",
                        ],
                    ]
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"values": rows}), stderr="")
                if rng == "Jobs!A:S":
                    rows = [
                        workspace_sync.JOB_COLUMNS,
                        [
                            "REQ-001_S01_a1", "REQ-001", "S01", "video_draft", "1", "sheet", "ASSET_READY",
                            "S01_720p.mp4", "https://drive.google.com/drive/folders/renders",
                            "1. Open flow.google.com", '{"request_id":"REQ-001"}', "fid_99",
                            "https://drive.google.com/file/d/fid_99/view", "24", "", "", "", "", "2026-12-04T00:05:00Z",
                        ],
                    ]
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(rows), stderr="")
                if rng == "Verifiers!A:I":
                    rows = [
                        workspace_sync.VERIFIER_COLUMNS,
                        [
                            "VR-008", "disabled", "ugc,final_cut", "rubric",
                            "9:16 safe zones clear (top 14%, bottom 35%, sides 6%)",
                            "Disabled for landscape test", "REQ-001", "Turn off for 16:9", "2026-12-04T00:00:00Z",
                        ],
                        [
                            "VR-105", "active", "prompt", "rubric", "Ban fake urgency",
                            "Reject countdown timer claims.", "REQ-001", "Saw fake countdown", "2026-12-04T02:00:00Z",
                        ],
                    ]
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(rows), stderr="")
            if cmd[:3] == ["gsheets", "mutate", "batch"]:
                f_idx = cmd.index("-f") + 1
                batch_file = Path(cmd[f_idx])
                ops = json.loads(batch_file.read_text(encoding="utf-8"))
                captured_batches.append({"cmd": cmd, "ops": ops})
                return subprocess.CompletedProcess(cmd, 0, stdout='{"ok": true}', stderr="")
            raise AssertionError(f"Unexpected gsheets command: {cmd}")

        with unittest.mock.patch.object(workspace_sync.shutil, "which", side_effect=fake_which), \
             unittest.mock.patch.object(workspace_sync.subprocess, "run", side_effect=fake_run):
            store = workspace_sync.WorkbookStore(state_dir=state_dir, backend="gsheets", sheet_id="SHEET_XYZ")

            # Existing REQ-001 in column A row 2 -> must emit write to Requests!A2:R2 (with 'data', not 'values')
            store.submit_request({
                "request_id": "REQ-001",
                "what_i_want": "Ad with, commas",
                "prompt_notes": "Line A\nLine B",
                "quality_mode": "HQ",
            })
            # New job -> must emit append to Jobs!A1
            store.upsert_job({
                "job_id": "REQ-001_S01_a1",
                "request_id": "REQ-001",
                "shot_id": "S01",
                "packet_json": {"hello": "world, test"},
            })
            # Pull back from live Sheet + merge verifiers
            pulled = store.pull_from_gsheets(rules_path=rules_copy, merge_verifiers=True)

        self.assertEqual(len(captured_batches), 2)
        op_req = captured_batches[0]["ops"][0]
        self.assertEqual(op_req["op"], "write")
        self.assertEqual(op_req["range"], "Requests!A2:R2")
        self.assertIn("data", op_req)
        self.assertNotIn("values", op_req)
        self.assertEqual(op_req["data"][0][2], "Ad with, commas")
        self.assertIn("Line B", op_req["data"][0][3])
        self.assertIn("--value-input", captured_batches[0]["cmd"])
        self.assertIn("RAW", captured_batches[0]["cmd"])

        op_job = captured_batches[1]["ops"][0]
        self.assertEqual(op_job["op"], "append")
        self.assertEqual(op_job["range"], "Jobs!A1")
        self.assertIn("data", op_job)

        self.assertEqual(pulled["requests_pulled"], 2)
        self.assertEqual(pulled["jobs_pulled"], 1)
        self.assertEqual(pulled["verifiers_pulled"], 2)
        req1 = store.get_request("REQ-001")
        req2 = store.get_request("REQ-002")
        self.assertEqual(req1["quality_mode"], "HQ")
        self.assertIsNone(req1["max_credits"])
        self.assertEqual(req2["max_credits"], 40)
        self.assertEqual(store.get_job("REQ-001_S01_a1")["returned_file_id"], "fid_99")

        merged_rules = {r["rule_id"]: r for r in verifiers.load_rules(rules_copy)}
        self.assertEqual(merged_rules["VR-008"]["status"], "disabled")
        self.assertIn("VR-105", merged_rules)

    def test_drive_readonly_guard_and_bootstrap_drive_root(self) -> None:
        def fake_which(name: str) -> str | None:
            if name == "gdrive":
                return "/opt/antigravity/bin/gdrive"
            return shutil.which(name)

        # Case 1: Read-only folder raises PermissionError before any mkdir
        def fake_run_ro(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if cmd[:3] == ["gdrive", "readonly", "capabilities"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout=json.dumps({"canDownload": True, "canListChildren": True}), stderr=""
                )
            raise AssertionError(f"Should not execute {cmd} after read-only capability failure")

        bus = workspace_sync.DriveBus(root_id="READONLY_ID", dry_run=False)
        with unittest.mock.patch.object(workspace_sync.shutil, "which", side_effect=fake_which), \
             unittest.mock.patch.object(workspace_sync.subprocess, "run", side_effect=fake_run_ro):
            with self.assertRaises(PermissionError) as ctx:
                bus.ensure_project_tree("REQ-001")
        self.assertIn("bootstrap-drive", str(ctx.exception))

        # Case 2: bootstrap_drive_root creates folder when search returns [] (handles plain text ID too)
        def fake_run_create(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if cmd[:3] == ["gdrive", "readonly", "search"]:
                return subprocess.CompletedProcess(cmd, 0, stdout="[]", stderr="")
            if cmd[:3] == ["gdrive", "mutate", "mkdir"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout="Created folder AI Filmmaking Director — Productions (ID: folder_new_123)\n", stderr=""
                )
            raise AssertionError(f"Unexpected cmd: {cmd}")

        with unittest.mock.patch.object(workspace_sync.shutil, "which", side_effect=fake_which), \
             unittest.mock.patch.object(workspace_sync.subprocess, "run", side_effect=fake_run_create):
            created = workspace_sync.bootstrap_drive_root("AI Filmmaking Director — Productions")
        self.assertTrue(created["created"])
        self.assertEqual(created["folder_id"], "folder_new_123")

        # Case 3: bootstrap_drive_root reuses existing writable folder
        def fake_run_reuse(cmd: list[str], **kwargs: object) -> subprocess.CompletedProcess[str]:
            if cmd[:3] == ["gdrive", "readonly", "search"]:
                return subprocess.CompletedProcess(
                    cmd, 0, stdout=json.dumps([{"id": "folder_ro_1", "name": "Prod"}, {"id": "folder_rw_2", "name": "Prod"}]), stderr=""
                )
            if cmd[:3] == ["gdrive", "readonly", "capabilities"]:
                fid = cmd[3]
                if fid == "folder_ro_1":
                    return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"canListChildren": True}), stderr="")
                return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps({"canAddChildren": True}), stderr="")
            raise AssertionError(f"Unexpected cmd: {cmd}")

        with unittest.mock.patch.object(workspace_sync.shutil, "which", side_effect=fake_which), \
             unittest.mock.patch.object(workspace_sync.subprocess, "run", side_effect=fake_run_reuse):
            reused = workspace_sync.bootstrap_drive_root("Prod")
        self.assertFalse(reused["created"])
        self.assertEqual(reused["folder_id"], "folder_rw_2")

    def test_muse_relay_health_reads_env_file(self) -> None:
        env_path = self.tmp / "relay.env"
        env_path.write_text(
            "DIRECTOR_SHEET_BACKEND=gsheets\nDIRECTOR_MUSE_TRANSPORTS=sheet,manual\n",
            encoding="utf-8",
        )
        clean_proc_env = {k: v for k, v in os.environ.items() if not k.startswith(("DIRECTOR_", "MUSE_"))}
        proc = subprocess.run(
            [
                sys.executable,
                str(REPO_ROOT / "scripts" / "muse_relay.py"),
                "--env-file",
                str(env_path),
                "health",
            ],
            cwd=str(REPO_ROOT),
            env=clean_proc_env,
            check=True,
            capture_output=True,
            text=True,
        )
        report = json.loads(proc.stdout)
        self.assertEqual(list(report.keys()), ["sheet", "manual"])
        self.assertTrue(report["sheet"]["healthy"])
        self.assertTrue(report["manual"]["healthy"])


if __name__ == "__main__":
    unittest.main()
