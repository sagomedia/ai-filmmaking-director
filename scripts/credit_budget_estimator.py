#!/usr/bin/env python3
"""Google Flow credit budget & spoken dialogue pacing calculator.

Enforces the exact verified pricing & pacing rules in SKILL.md:
- Omni 1.2 Flash:
    * 360p: 1 cr/s (1-10s), +2 cr/s (11-15s)
    * 720p: 3 cr/s (1-10s), +6 cr/s (11-15s)
    * 1080p upscale (Plus+): 0 cr (1-10s), +1 cr/extra s (11-15s)
    * 4K upscale (Ultra): 50 cr (1-10s), +5 cr/extra s (11-15s), 720p source only
- Veo 3.1 Lite (4/6/8s 720p): 10 cr flat (5 cr Ultra)
- Dialogue math: 2.2-2.8 wps + 20% breath/reaction handle, <=25w / 10s Lane A ceiling.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


def omni_credits(duration_s: int, resolution: str, outputs: int = 1) -> int:
    if not 1 <= duration_s <= 15:
        raise ValueError("Omni 1.2 Flash duration must be 1..15 seconds.")
    if resolution == "360p":
        base = min(duration_s, 10) * 1 + max(0, duration_s - 10) * 2
    elif resolution == "720p":
        base = min(duration_s, 10) * 3 + max(0, duration_s - 10) * 6
    else:
        raise ValueError("Omni draft resolution must be '360p' or '720p'.")
    return base * outputs


def upscale_credits(duration_s: int, source_res: str, target_res: str, plan: str) -> int:
    if target_res == "none":
        return 0
    if plan == "free":
        raise ValueError("Upscaling requires Google AI Plus, Pro, or Ultra.")
    if target_res in {"720p", "1080p"}:
        if source_res == "720p" and target_res == "720p":
            return 0
        return max(0, duration_s - 10) * 1
    if target_res == "4K":
        if plan != "ultra":
            raise ValueError("4K upscaling requires Google AI Ultra.")
        if source_res != "720p":
            raise ValueError("4K upscale requires a 720p source (360p->4K & 1080p->4K excluded).")
        return 50 + max(0, duration_s - 10) * 5
    raise ValueError("target_res must be 'none', '720p', '1080p', or '4K'.")


def veo_lite_credits(duration_s: int, plan: str, outputs: int = 1) -> int:
    if duration_s not in {4, 6, 8}:
        raise ValueError("Veo 3.1 Lite only supports 4s, 6s, or 8s clips.")
    per_clip = 5 if plan == "ultra" else 10
    return per_clip * outputs


def evaluate_dialogue(text: str, duration_s: int, wps: float = 2.5) -> dict[str, object]:
    words = [w for w in text.strip().split() if w]
    word_count = len(words)
    usable_s = duration_s * 0.80  # 20% handle for pre-settle & post-blink
    recommended_max = int(usable_s * wps)
    hard_max = int(duration_s * 2.5) if duration_s <= 10 else int(duration_s * 2.6)
    has_quotes = '"' in text or "'" in text and ('"' in text)
    if duration_s > 10 or word_count > 25:
        lane = "Lane B (Gemini 3.8 Flash TTS + silent OTS/insert/J-L cut)"
    elif word_count <= recommended_max:
        lane = "Lane A (Flow @Voice on-camera OK) or Lane B"
    else:
        lane = "Trim words or split to Lane B (exceeds 20% breath handle)"
    return {
        "duration_s": duration_s,
        "word_count": word_count,
        "target_words_with_20pct_handle": recommended_max,
        "hard_ceiling_words": min(hard_max, 25) if duration_s <= 10 else hard_max,
        "estimated_spoken_s_at_wps": round(word_count / wps, 2),
        "quote_warning": '"' in text,
        "recommended_lane": lane,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Google Flow credit & dialogue budget calculator.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_shot = sub.add_parser("shot", help="Estimate credits for one shot or JSON shot list.")
    p_shot.add_argument("--model", choices=["omni", "veo-lite"], default="omni")
    p_shot.add_argument("--duration", type=int, default=8, help="Duration in seconds (default: 8).")
    p_shot.add_argument("--res", choices=["360p", "720p"], default="360p")
    p_shot.add_argument("--upscale", choices=["none", "720p", "1080p", "4K"], default="1080p")
    p_shot.add_argument("--plan", choices=["free", "plus", "pro", "ultra"], default="pro")
    p_shot.add_argument("--outputs", type=int, default=1, help="Outputs per request (always prefer 1!).")
    p_shot.add_argument("--buffer", type=float, default=0.20, help="V2 iteration reserve fraction (default: 0.20).")
    p_shot.add_argument("--manifest", type=Path, default=None, help="Optional JSON array of shot dicts.")

    p_dlg = sub.add_parser("dialogue", help="Check word count vs clip length & Lane A/B fit.")
    p_dlg.add_argument("--duration", type=int, required=True)
    p_dlg.add_argument("--text", required=True)
    p_dlg.add_argument("--wps", type=float, default=2.5)

    args = parser.parse_args(argv)
    if args.cmd == "shot":
        shots = (
            json.loads(args.manifest.read_text(encoding="utf-8"))
            if args.manifest
            else [
                {
                    "id": "shot_01",
                    "model": args.model,
                    "duration": args.duration,
                    "res": args.res,
                    "upscale": args.upscale,
                    "outputs": args.outputs,
                }
            ]
        )
        total = 0
        rows = []
        for s in shots:
            m = s.get("model", "omni")
            dur = int(s["duration"])
            out_n = int(s.get("outputs", 1))
            if m == "omni":
                res = s.get("res", "360p")
                up = s.get("upscale", "1080p" if args.plan != "free" else "none")
                gen_cr = omni_credits(dur, res, out_n)
                up_cr = upscale_credits(dur, res, up, args.plan)
                c = gen_cr + up_cr
            else:
                c = veo_lite_credits(dur, args.plan, out_n)
                gen_cr, up_cr = c, 0
            total += c
            rows.append({"id": s.get("id", "shot"), "model": m, "duration": dur, "gen_cr": gen_cr, "upscale_cr": up_cr, "subtotal": c})
        reserve = int(round(total * args.buffer))
        result = {
            "plan": args.plan,
            "shots": rows,
            "base_credits": total,
            "v2_buffer_credits": reserve,
            "recommended_budget_credits": total + reserve,
        }
        print(json.dumps(result, indent=2))
    elif args.cmd == "dialogue":
        print(json.dumps(evaluate_dialogue(args.text, args.duration, args.wps), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
