#!/usr/bin/env python3
"""Zero-credit Pillow + PyAV image preparation and verification helpers.

Subcommands:
  align        50% alpha pixel-alignment overlay check (abbaskhaskhaili <=1-2px tolerance).
  headless     Erase Panel 1 head region on a 3-panel #D9D9D9 sheet so only 1 face exists.
  paste-back   Bounding-box high-DPI paste-back preserving unedited areas & resolution.
  grid-previz  Render 0-credit asymmetric % editorial layout card PNG (and optional MP4).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import av
from PIL import Image, ImageDraw

DEFAULT_GRID_LAYOUT = [
    {"left": 3.7, "top": 11.5, "width": 33.1, "height": 37.9, "color": [220, 80, 80], "label": "1: CU Face"},
    {"left": 39.3, "top": 11.5, "width": 33.3, "height": 37.9, "color": [80, 160, 220], "label": "2: Inverted Angle"},
    {"left": 75.4, "top": 11.5, "width": 21.9, "height": 80.2, "color": [90, 190, 120], "label": "3: Tall Full-Body"},
    {"left": 3.7, "top": 53.5, "width": 33.1, "height": 38.1, "color": [220, 175, 70], "label": "4: Tiny Wide"},
    {"left": 39.3, "top": 53.5, "width": 33.3, "height": 38.1, "color": [170, 100, 210], "label": "5: Half Body"},
]


def cmd_align(base: Path, edited: Path, out: Path, alpha: float = 0.5) -> Path:
    a = Image.open(base).convert("RGB")
    b = Image.open(edited).convert("RGB").resize(a.size, Image.Resampling.LANCZOS)
    blended = Image.blend(a, b, alpha)
    out.parent.mkdir(parents=True, exist_ok=True)
    blended.save(out)
    return out


def cmd_headless(
    sheet: Path,
    out: Path,
    width_frac: float = 0.34,
    height_frac: float = 0.24,
    bg_rgb: tuple[int, int, int] = (217, 217, 217),
) -> Path:
    im = Image.open(sheet).convert("RGB")
    w, h = im.size
    ImageDraw.Draw(im).rectangle([0, 0, int(w * width_frac), int(h * height_frac)], fill=bg_rgb)
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out)
    return out


def cmd_paste_back(master: Path, edited: Path, box: tuple[int, int, int, int], out: Path) -> Path:
    m_im = Image.open(master).convert("RGBA")
    e_im = Image.open(edited).convert("RGBA").resize(m_im.size, Image.Resampling.LANCZOS)
    patch = e_im.crop(box)
    m_im.paste(patch, box)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() in {".jpg", ".jpeg"}:
        m_im.convert("RGB").save(out, quality=95)
    else:
        m_im.save(out)
    return out


def cmd_grid_previz(
    out_png: Path,
    out_mp4: Path | None = None,
    width: int = 1920,
    height: int = 1080,
    fps: int = 24,
    duration: float = 3.0,
    layout_json: Path | None = None,
) -> tuple[Path, Path | None]:
    cells = json.loads(layout_json.read_text(encoding="utf-8")) if layout_json else DEFAULT_GRID_LAYOUT
    img = Image.new("RGB", (width, height), (12, 12, 14))
    draw = ImageDraw.Draw(img)
    for cell in cells:
        x0 = int(round(cell["left"] / 100.0 * width))
        y0 = int(round(cell["top"] / 100.0 * height))
        x1 = x0 + int(round(cell["width"] / 100.0 * width))
        y1 = y0 + int(round(cell["height"] / 100.0 * height))
        color = tuple(cell["color"])
        draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=color)
        draw.text((x0 + 18, y0 + 18), cell["label"], fill=(255, 255, 255))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)

    if out_mp4 is not None:
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        total_frames = max(1, int(round(fps * duration)))
        container = av.open(str(out_mp4), mode="w")
        stream = container.add_stream("h264", rate=fps)
        stream.width = width
        stream.height = height
        stream.pix_fmt = "yuv420p"
        for i in range(total_frames):
            frame_img = img.copy()
            bar_w = int((i + 1) / total_frames * width)
            ImageDraw.Draw(frame_img).rectangle([0, 0, bar_w, 6], fill=(255, 255, 255))
            vf = av.VideoFrame.from_image(frame_img)
            for packet in stream.encode(vf):
                container.mux(packet)
        for packet in stream.encode():
            container.mux(packet)
        container.close()

    return out_png, out_mp4


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Antigravity zero-credit Pillow image & layout helpers.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_al = sub.add_parser("align", help="50% pixel alignment blend check.")
    p_al.add_argument("--base", type=Path, required=True)
    p_al.add_argument("--edited", type=Path, required=True)
    p_al.add_argument("--out", type=Path, default=Path("qc_align_overlay.png"))
    p_al.add_argument("--alpha", type=float, default=0.5)

    p_hl = sub.add_parser("headless", help="Mask Panel 1 head area on 3-panel #D9D9D9 sheet.")
    p_hl.add_argument("--sheet", type=Path, required=True)
    p_hl.add_argument("--out", type=Path, default=Path("sheet_headless.png"))
    p_hl.add_argument("--width-frac", type=float, default=0.34)
    p_hl.add_argument("--height-frac", type=float, default=0.24)
    p_hl.add_argument("--bg", default="217,217,217", help="Comma-separated RGB (default: 217,217,217)")

    p_pb = sub.add_parser("paste-back", help="Bounding-box poster/OLED text paste-back.")
    p_pb.add_argument("--master", type=Path, required=True)
    p_pb.add_argument("--edited", type=Path, required=True)
    p_pb.add_argument("--box", required=True, help="x0,y0,x1,y1 pixel coordinates on master image")
    p_pb.add_argument("--out", type=Path, default=Path("poster_paste_back.png"))

    p_gp = sub.add_parser("grid-previz", help="Generate asymmetric % editorial layout card & optional MP4.")
    p_gp.add_argument("--out-png", type=Path, default=Path("layout_previz.png"))
    p_gp.add_argument("--out-mp4", type=Path, default=None)
    p_gp.add_argument("--width", type=int, default=1920)
    p_gp.add_argument("--height", type=int, default=1080)
    p_gp.add_argument("--fps", type=int, default=24)
    p_gp.add_argument("--duration", type=float, default=3.0)
    p_gp.add_argument("--layout", type=Path, default=None, help="Optional JSON list of {left,top,width,height,color,label}.")

    args = parser.parse_args(argv)
    if args.cmd == "align":
        out = cmd_align(args.base, args.edited, args.out, args.alpha)
        print(f"Saved alignment blend to {out}")
    elif args.cmd == "headless":
        rgb = tuple(int(v.strip()) for v in args.bg.split(","))
        if len(rgb) != 3:
            raise ValueError("--bg must have 3 comma-separated ints")
        out = cmd_headless(args.sheet, args.out, args.width_frac, args.height_frac, rgb)  # type: ignore[arg-type]
        print(f"Saved headless-masked character sheet to {out}")
    elif args.cmd == "paste-back":
        coords = tuple(int(v.strip()) for v in args.box.split(","))
        if len(coords) != 4:
            raise ValueError("--box must be x0,y0,x1,y1")
        out = cmd_paste_back(args.master, args.edited, coords, args.out)  # type: ignore[arg-type]
        print(f"Saved bounding-box paste-back master to {out}")
    elif args.cmd == "grid-previz":
        png, mp4 = cmd_grid_previz(
            args.out_png, args.out_mp4, args.width, args.height, args.fps, args.duration, args.layout
        )
        print(f"Saved grid previz PNG: {png}" + (f" | MP4: {mp4}" if mp4 else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
