# AI Filmmaking Director

An end-to-end AI filmmaking, commercial, UGC/social ad, music video, and narrative production skill (`ai-filmmaking-director`) designed for **human-in-the-loop, credit-disciplined directing** across **Antigravity** and the **Google Creative Stack** — bundled with its complete verified **research library**, **zero-credit QC/previz/assembly CLI scripts**, and **project bible starter templates**.

Instead of dumping an entire unverified film's prompts in one turn, this skill locks character/location/voice continuity bibles upfront, prototypes storyboards, blocking maps, and 3D previz locally at zero video-credit cost, drafts motion cheaply at `360p x1`, runs automated frame-drift checks, and finishes with selective `1080p`/`4K` upscales and local `ffmpeg` assembly.

---

## Repository Structure

```text
ai-filmmaking-director/
├── SKILL.md                                                 # Core skill entrypoint & Handoff Card spec
├── README.md                                                # Repository guide & CLI quickstart
├── LICENSE                                                  # MIT License
├── .gitignore
├── references/                                              # Skill runtime playbooks (loaded on demand)
│   ├── decision-engine-and-patterns.md                      # 6-axis Decision Tree, 6 Format Profiles, Mechanisms #1-#7
│   ├── google-stack-prompt-playbooks.md                     # Prompt formulas & Python/Blender/ffmpeg playbooks
│   └── troubleshooting-and-iteration.md                     # V1->V2 critique protocol, 20 fixes & 3 full walkthroughs
├── research/                                                # Primary-source specs & creator technique synthesis
│   ├── 01-google-creative-stack-official-specs.md           # Flow, Omni 1.2, Veo 3.1 Lite, Nano Banana, Gemini 3.8 TTS, Lyria 3.5 specs & sources
│   ├── 02-creator-techniques-and-methodology-synthesis.md   # 30+ creator methods mapped to Mechanisms #1-#7
│   └── 03-cinematography-audio-and-format-knowledge-base.md # Optics, beat/dialogue math, anti-slop rules & 4-layer mixing
├── scripts/                                                 # Runnable zero-credit local QC, previz & post tools
│   ├── drift_check.py                                       # Binary Drift Check & 12-frame Motion-Leak Strip (PyAV + Pillow)
│   ├── image_utils.py                                       # 50% align blend, headless panel mask, paste-back & grid-previz MP4
│   ├── credit_budget_estimator.py                           # Flow credit calculator & 2.2-2.8 wps dialogue Lane A/B checker
│   ├── post_pipeline.py                                     # ffmpeg cut detection, 0.7x fight previz, Dutch tilt, Lyria trim & -14 LUFS J-cut mix
│   └── previz_blender.py                                    # Headless Blender (bpy) 3D greybox + Red Ball proxy previz
└── templates/
    └── project_bible/                                       # Starter templates for multi-shot productions
        ├── 01-continuity-and-entity-ledger.md               # Palette, 180° geography & Duo Contrast Matrix
        ├── 02-voice-cast-and-audio-bible.md                 # Two-Lane Voice Cast & Lyria 3.5 3-marker brief
        └── 03-shot-list-and-handoff-tracker.md              # Shot ledger & V1->V2 critique log
```

---

## Supported Production Stack

- **Antigravity (Local VM, `0` Flow Credits):** `generate_image`, `view_file` inspection, Python (`Pillow`, `PyAV`, `Playwright`), `ffmpeg`, and headless `Blender` (`bpy`) / `Three.js` greybox previz.
- **Google Flow — Images (`flow.google.com`):** `Nano Banana 2.1`, `Nano Banana Pro`, and `Nano Banana 2 Lite` (`0` video credits; rolling 24h image quota).
- **Google Flow — Video (`flow.google.com`):** `Gemini Omni 1.2 Flash` (`Ingredients`, `Frames`, `Video Edit`, `Omni Extend`, `@Voice` / `Characters` / `@me`) and `Veo 3.1 Lite` (`4/6/8s` `720p` flat-rate takes).
- **Google AI Studio:** `Gemini 3.8 Flash TTS` & `Flash-Lite TTS` (`24 kHz` mono WAV stems, `<angle-bracket>` tags, `speech_metadata.style`).
- **Google Flow Music (`flowmusic.app`):** `Lyria 3.5` (BPM/3-marker cues, WAV + 4-stem export).

---

## Core Mechanisms (`#1`–`#7`)

1. **Multi-Beat Scripted Scene (`Ingredients` + Cut/`Extend` Seams)** — `8`-slot prompt architecture with strict reference extraction firewalls and timecoded beats.
2. **Single-Job Reference + Multi-Shot Continuity ("One Face, 20 Shots")** — Entity Ledger, 3-panel/8-view character sheets (`1` face panel), reverse location plates, `X/Y%` overhead blocking, and automated Binary Drift Checks.
3. **First-Frame → Last-Frame Keyframe Interpolation (`Frames`)** — Match cuts, hidden occluder/portal cuts, and frozen bullet-time orbits built by editing End Frames from Start Frames.
4. **Previz Lock (3D Greybox & Phone-Camera Motion Reference)** — Grounded Blender/`Three.js` capsule + red-sphere proxies or phone previz routed into `Frames`, `<=3s` `Ingredients`, or `<=15s` `Video Edit`.
5. **Contact-Sheet, Grid-Collage & Wardrobe Board Method** — `#D9D9D9` garment/SKU boards, bounding-box poster paste-backs, and `%`-coordinate editorial video grids.
6. **Two-Lane Voice-First Casting & Audio Architecture** — Lane A (`Flow @Voice`) for direct on-camera English lip-sync + Lane B (`Gemini 3.8 Flash TTS` + `Lyria 3.5` stems + `ffmpeg` J/L-cuts & `-14 LUFS` sidechain mix).
7. **Circular Draft → Surgical `Video Edit` → Upscale** — Draft `360p x1`, iterate via bounded `Video Edit`s or V2 diffs, and upscale verified `<=10s` winners to `1080p` (`0` credits on Plus+) or `4K`.

---

## CLI Scripts Quickstart (`0` Flow Credits)

```bash
# 1. Estimate Flow credits & 20% V2 reserve for a shot
python3 scripts/credit_budget_estimator.py shot --model omni --duration 8 --res 360p --upscale 1080p --plan pro

# 2. Check spoken word density (2.2–2.8 wps + 20% handle) & Lane A vs Lane B fit
python3 scripts/credit_budget_estimator.py dialogue --duration 8 --text "You left the lid loose, darling."

# 3. Binary Drift Check: stack character sheet above 6 sampled draft frames
python3 scripts/drift_check.py binary --sheet assets/char_sheet.png --video renders/v1_360p.mp4 --out logs/drift.jpg

# 4. 12-Frame Previz Motion-Leak Strip (previz vs Flow draft)
python3 scripts/drift_check.py leak-strip --previz previz/previz_3s.mp4 --draft renders/v1_360p.mp4 --out logs/leak.jpg

# 5. Asymmetric % editorial layout card & 0-credit colored-block MP4 preview
python3 scripts/image_utils.py grid-previz --out-png previz/layout.png --out-mp4 previz/layout.mp4

# 6. Bounding-box poster/OLED paste-back (preserves full master resolution)
python3 scripts/image_utils.py paste-back --master assets/master.png --edited assets/edited.png --box 280,1840,1420,2060 --out assets/final.png

# 7. Headless Blender 3D greybox + Red Ball proxy previz
blender -b -P scripts/previz_blender.py -- --out-dir ./previz --duration 3.0 --lens 35 --vehicle-sphere

# 8. Preview / run ffmpeg 4-layer J-cut & -14 LUFS assembly (--dry-run prints command)
python3 scripts/post_pipeline.py --dry-run assemble-jcut --shot-a a.mp4 --shot-b b.mp4 --foley foley.wav --vo vo.wav --music mus.wav --out master_final.mp4
```

---

## Skill Installation

Clone this repository directly into your agent's skills directory (for example, Antigravity's `~/.gemini/skills/`):

```bash
git clone https://github.com/sagomedia/ai-filmmaking-director.git ~/.gemini/skills/ai-filmmaking-director
```

### Optional Local Dependencies

```bash
# Python helpers (Pillow & PyAV are used by drift_check.py & image_utils.py)
pip install pillow av playwright

# System tools for post_pipeline.py & previz_blender.py
sudo apt-get update && sudo apt-get install -y ffmpeg blender
```

---

## Author & License

Created by **Gokula Krishnan** & **Sago Automation**.  
Licensed under the [MIT License](LICENSE).
