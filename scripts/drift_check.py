#!/usr/bin/env python3
"""Zero-credit visual QC utilities using PyAV + Pillow.

Subcommands:
  binary      Stack canonical Character/Product Sheet above 6 evenly spaced draft frames
              (mikesoops Binary Drift Check).
  leak-strip  Stack 12 evenly spaced frames of a 3D/phone previz clip above 12 frames
              of the Flow draft clip (SuccessWiki Previz Motion-Leak Strip).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import av
from PIL import Image, ImageDraw


def _decode_sampled_frames(video_path: Path, count: int) -> tuple[list[int], list[Image.Image]]:
    container = av.open(str(video_path))
    frames = [f.to_image().convert("RGB") for f in container.decode(video=0)]
    container.close()
    if not frames:
        raise ValueError(f"No video frames found in {video_path}")
    if count <= 1 or len(frames) == 1:
        return [0], [frames[0]]
    idxs = [int(round(i * (len(frames) - 1) / (count - 1))) for i in range(count)]
    return idxs, [frames[i] for i in idxs]


def build_binary_drift_check(
    sheet_path: Path,
    video_path: Path,
    out_path: Path,
    count: int = 6,
    tile_width: int = 480,
    cols: int = 3,
) -> Path:
    idxs, sampled = _decode_sampled_frames(video_path, count)
    sample_w, sample_h = sampled[0].size
    tile_h = max(1, int(round(tile_width * sample_h / sample_w)))
    rows = (len(sampled) + cols - 1) // cols
    canvas_w = tile_width * cols

    sheet = Image.open(sheet_path).convert("RGB")
    sheet_h = max(1, int(round(sheet.height * canvas_w / sheet.width)))
    sheet_resized = sheet.resize((canvas_w, sheet_h), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (canvas_w, sheet_h + tile_h * rows), (20, 20, 20))
    canvas.paste(sheet_resized, (0, 0))
    draw = ImageDraw.Draw(canvas)

    for k, fr in enumerate(sampled):
        r, c = divmod(k, cols)
        x, y = c * tile_width, sheet_h + r * tile_h
        canvas.paste(fr.resize((tile_width, tile_h), Image.Resampling.LANCZOS), (x, y))
        label = f"F{idxs[k]}"
        draw.rectangle([x + 6, y + 6, x + 12 + len(label) * 7, y + 24], fill=(0, 0, 0))
        draw.text((x + 10, y + 9), label, fill=(255, 230, 0))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, quality=92)
    return out_path


def build_motion_leak_strip(
    previz_path: Path,
    draft_path: Path,
    out_path: Path,
    count: int = 12,
    tile_width: int = 320,
) -> Path:
    p_idxs, p_frames = _decode_sampled_frames(previz_path, count)
    d_idxs, d_frames = _decode_sampled_frames(draft_path, count)

    p_h = max(1, int(round(tile_width * p_frames[0].height / p_frames[0].width)))
    d_h = max(1, int(round(tile_width * d_frames[0].height / d_frames[0].width)))
    canvas_w = tile_width * count

    canvas = Image.new("RGB", (canvas_w, p_h + d_h), (16, 16, 16))
    draw = ImageDraw.Draw(canvas)

    for k, fr in enumerate(p_frames):
        x = k * tile_width
        canvas.paste(fr.resize((tile_width, p_h), Image.Resampling.LANCZOS), (x, 0))
        draw.text((x + 8, 8), f"PREVIZ F{p_idxs[k]}", fill=(255, 220, 80))

    for k, fr in enumerate(d_frames):
        x = k * tile_width
        canvas.paste(fr.resize((tile_width, d_h), Image.Resampling.LANCZOS), (x, p_h))
        draw.text((x + 8, p_h + 8), f"DRAFT F{d_idxs[k]}", fill=(120, 240, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, quality=92)
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Antigravity zero-credit video QC tools.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_bin = sub.add_parser("binary", help="Stack character sheet over 6 draft frames.")
    p_bin.add_argument("--sheet", type=Path, required=True, help="Canonical character/product sheet image.")
    p_bin.add_argument("--video", type=Path, required=True, help="Flow draft MP4/MOV video.")
    p_bin.add_argument("--out", type=Path, default=Path("qc_binary_drift_check.jpg"), help="Output image path.")
    p_bin.add_argument("--frames", type=int, default=6, help="Number of sampled frames (default: 6).")
    p_bin.add_argument("--tile-width", type=int, default=480, help="Tile width in pixels (default: 480).")

    p_strip = sub.add_parser("leak-strip", help="12-frame previz vs draft comparison strip.")
    p_strip.add_argument("--previz", type=Path, required=True, help="3D or phone previz MP4.")
    p_strip.add_argument("--draft", type=Path, required=True, help="Flow draft MP4.")
    p_strip.add_argument("--out", type=Path, default=Path("qc_motion_leak_strip.jpg"), help="Output image path.")
    p_strip.add_argument("--count", type=int, default=12, help="Frames per strip row (default: 12).")
    p_strip.add_argument("--tile-width", type=int, default=320, help="Tile width in pixels (default: 320).")

    args = parser.parse_args(argv)
    if args.cmd == "binary":
        out = build_binary_drift_check(
            sheet_path=args.sheet,
            video_path=args.video,
            out_path=args.out,
            count=args.frames,
            tile_width=args.tile_width,
        )
        print(f"Saved Binary Drift Check to {out} — inspect via view_file; reject immediately on face/wardrobe drift.")
    elif args.cmd == "leak-strip":
        out = build_motion_leak_strip(
            previz_path=args.previz,
            draft_path=args.draft,
            out_path=args.out,
            count=args.count,
            tile_width=args.tile_width,
        )
        print(f"Saved Motion-Leak Strip to {out} — inspect via view_file for stiff proxy motion or clay bleed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
