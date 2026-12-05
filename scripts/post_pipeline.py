#!/usr/bin/env python3
"""Local zero-credit ffmpeg pre-processing & 4-layer finishing pipeline helper.

Supports --dry-run on any command so you can preview the exact ffmpeg command line
before executing it locally (requires `ffmpeg` on PATH when running without --dry-run).
"""

from __future__ import annotations

import argparse
from pathlib import Path
import shlex
import shutil
import subprocess
import sys


def _run_ffmpeg(cmd: list[str], dry_run: bool = False, capture: bool = False) -> subprocess.CompletedProcess[str] | None:
    print("+", " ".join(shlex.quote(c) for c in cmd))
    if dry_run:
        return None
    if shutil.which(cmd[0]) is None:
        raise RuntimeError("`ffmpeg` not found on PATH. Install via: sudo apt-get update && sudo apt-get install -y ffmpeg")
    return subprocess.run(cmd, check=True, text=True, capture_output=capture)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Antigravity ffmpeg pre-prep & finishing assembly tools.")
    parser.add_argument("--dry-run", action="store_true", help="Print ffmpeg command without executing.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cut = sub.add_parser("detect-cuts", help="Detect internal cuts (scdet=t=4) to avoid 1-frame bleeds.")
    p_cut.add_argument("--input", type=Path, required=True)

    p_trim = sub.add_parser("trim", help="Hard trim dead start/tail drift ('Generate Long, Cut Short').")
    p_trim.add_argument("--input", type=Path, required=True)
    p_trim.add_argument("--start", type=float, default=0.35)
    p_trim.add_argument("--end", type=float, required=True)
    p_trim.add_argument("--out", type=Path, required=True)

    p_ref = sub.add_parser("slice-ref", help="Extract local WAV + muted <=3.0s Omni Ingredients clip.")
    p_ref.add_argument("--input", type=Path, required=True)
    p_ref.add_argument("--start", type=float, default=0.0)
    p_ref.add_argument("--duration", type=float, default=3.0)
    p_ref.add_argument("--out-video", type=Path, default=Path("ref_beat_3s.mp4"))
    p_ref.add_argument("--out-audio", type=Path, default=Path("master_phone_audio.wav"))

    p_sl = sub.add_parser("slowmo-fight", help="Prepare 0.7x slowed previz (<=15s) or restore 1.43x realtime.")
    p_sl.add_argument("--input", type=Path, required=True)
    p_sl.add_argument("--out", type=Path, required=True)
    p_sl.add_argument("--mode", choices=["slow", "restore"], default="slow")
    p_sl.add_argument("--max-in", type=float, default=10.5)

    p_da = sub.add_parser("dutch-angle", help="Zero-credit 18-deg Dutch angle + 160% crop.")
    p_da.add_argument("--input", type=Path, required=True)
    p_da.add_argument("--out", type=Path, required=True)
    p_da.add_argument("--aspect", choices=["16:9", "9:16"], default="9:16")

    p_um = sub.add_parser("unmirror", help="Horizontally flip selfie-mirrored video.")
    p_um.add_argument("--input", type=Path, required=True)
    p_um.add_argument("--out", type=Path, required=True)

    p_ly = sub.add_parser("trim-lyria", help="Strip Lyria 3.5 ~1s leading and ~2s trailing silence.")
    p_ly.add_argument("--input", type=Path, required=True)
    p_ly.add_argument("--out", type=Path, required=True)

    p_ph = sub.add_parser("phone-eq", help="Apply 400-3200 Hz telephone/hologram bandpass filter to TTS WAV.")
    p_ph.add_argument("--input", type=Path, required=True)
    p_ph.add_argument("--out", type=Path, required=True)

    p_as = sub.add_parser("assemble-jcut", help="Join 2 shots with J-cut VO, sidechain ducking, 24fps grain & -14 LUFS.")
    p_as.add_argument("--shot-a", type=Path, required=True)
    p_as.add_argument("--shot-b", type=Path, required=True)
    p_as.add_argument("--foley", type=Path, required=True)
    p_as.add_argument("--vo", type=Path, required=True)
    p_as.add_argument("--music", type=Path, required=True)
    p_as.add_argument("--out", type=Path, default=Path("master_final.mp4"))
    p_as.add_argument("--dur-a", type=float, default=3.0)
    p_as.add_argument("--dur-b", type=float, default=3.0)
    p_as.add_argument("--vo-delay-ms", type=int, default=2200)
    p_as.add_argument("--music-db", type=int, default=-18)
    p_as.add_argument("--lut", type=Path, default=None, help="Optional .cube 3D LUT file applied once before grain.")

    args = parser.parse_args(argv)
    if args.cmd == "detect-cuts":
        res = _run_ffmpeg(["ffmpeg", "-i", str(args.input), "-vf", "scdet=t=4,showinfo", "-f", "null", "-"], args.dry_run, capture=True)
        if res is not None:
            for line in res.stderr.splitlines():
                if "lavfi.scd" in line or "pts_time" in line:
                    print(line)
    elif args.cmd == "trim":
        _run_ffmpeg([
            "ffmpeg", "-y", "-ss", str(args.start), "-to", str(args.end), "-i", str(args.input),
            "-c:v", "libx264", "-crf", "16", "-c:a", "aac", str(args.out),
        ], args.dry_run)
    elif args.cmd == "slice-ref":
        if args.duration > 3.0:
            raise ValueError("Omni Ingredients caps reference_videos at <= 3.0s.")
        _run_ffmpeg(["ffmpeg", "-y", "-i", str(args.input), "-vn", "-c:a", "pcm_s16le", str(args.out_audio)], args.dry_run)
        _run_ffmpeg([
            "ffmpeg", "-y", "-ss", str(args.start), "-t", str(args.duration), "-i", str(args.input),
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(args.out_video),
        ], args.dry_run)
    elif args.cmd == "slowmo-fight":
        if args.mode == "slow":
            _run_ffmpeg([
                "ffmpeg", "-y", "-i", str(args.input), "-t", str(args.max_in),
                "-vf", "setpts=PTS/0.7,scale=-2:720", "-an", "-r", "24", str(args.out),
            ], args.dry_run)
        else:
            _run_ffmpeg([
                "ffmpeg", "-y", "-i", str(args.input), "-vf", "setpts=0.7*PTS", "-an", "-r", "24", str(args.out),
            ], args.dry_run)
    elif args.cmd == "dutch-angle":
        dims = "1920:1080" if args.aspect == "16:9" else "1080:1920"
        _run_ffmpeg([
            "ffmpeg", "-y", "-i", str(args.input),
            "-vf", f"rotate=18*PI/180:bilinear=1,crop=iw/1.6:ih/1.6,scale={dims}", "-c:a", "copy", str(args.out),
        ], args.dry_run)
    elif args.cmd == "unmirror":
        _run_ffmpeg(["ffmpeg", "-y", "-i", str(args.input), "-vf", "hflip", "-c:a", "copy", str(args.out)], args.dry_run)
    elif args.cmd == "trim-lyria":
        _run_ffmpeg([
            "ffmpeg", "-y", "-i", str(args.input),
            "-af", "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB,areverse",
            str(args.out),
        ], args.dry_run)
    elif args.cmd == "phone-eq":
        _run_ffmpeg([
            "ffmpeg", "-y", "-i", str(args.input),
            "-af", "highpass=f=400,lowpass=f=3200,acompressor,volume=0.9", str(args.out),
        ], args.dry_run)
    elif args.cmd == "assemble-jcut":
        total = args.dur_a + args.dur_b
        fade_out_st = max(0.0, total - 0.8)
        lut_part = f"lut3d=file={args.lut}," if args.lut else ""
        fc = (
            f"[0:v]trim=0:{args.dur_a},setpts=PTS-STARTPTS[va]; "
            f"[1:v]trim=0:{args.dur_b},setpts=PTS-STARTPTS[vb]; "
            f"[va][vb]concat=n=2:v=1:a=0,fps=24,setsar=1,{lut_part}noise=c0s=9:c0f=t+u[vout]; "
            f"[2:a]volume=0.8[afoley]; "
            f"[3:a]adelay={args.vo_delay_ms}|{args.vo_delay_ms},asplit=2[vo_mix][vo_sc]; "
            f"[4:a]volume={args.music_db}dB,afade=t=in:st=0:d=0.4,afade=t=out:st={fade_out_st:.2f}:d=0.8[mus]; "
            f"[mus][vo_sc]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=450:knee=4[mus_duck]; "
            f"[afoley][vo_mix][mus_duck]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11,aresample=48000,alimiter=limit=0.891:attack=2:release=50[aout]"
        )
        _run_ffmpeg([
            "ffmpeg", "-y",
            "-i", str(args.shot_a), "-i", str(args.shot_b),
            "-i", str(args.foley), "-i", str(args.vo), "-i", str(args.music),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
            "-video_track_timescale", "12288", "-c:a", "aac", "-ar", "48000", "-b:a", "256k",
            str(args.out),
        ], args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
