# AI Filmmaking Director

An end-to-end AI filmmaking, commercial, UGC/social ad, music video, and narrative production skill (`ai-filmmaking-director`) designed for **human-in-the-loop, credit-disciplined directing** across **Antigravity** and the **Google Creative Stack**.

Instead of dumping an entire unverified film's prompts in one turn, this skill locks character/location/voice continuity bibles upfront, prototypes storyboards, blocking maps, and 3D previz locally at zero video-credit cost, drafts motion cheaply at `360p x1`, runs automated frame-drift checks, and finishes with selective `1080p`/`4K` upscales and local `ffmpeg` assembly.

---

## Repository Contents

| File | Purpose |
| :--- | :--- |
| [`SKILL.md`](SKILL.md) | Core skill entrypoint: workspace/model routing, zero-waste Flow credit guardrails, Turn-by-Turn Director Loop, Pattern Router (`#1`–`#7`), 6-Phase Production Loop, and Standardized Handoff Card format. |
| [`references/decision-engine-and-patterns.md`](references/decision-engine-and-patterns.md) | 6-axis Decision Tree, 6 Format Profiles (UGC, Commercial, Narrative/K-Drama/Sitcom, Stylized/Anime, Faceless, Music Video), deep blueprints for Mechanisms `#1`–`#7`, and cinematography/sound-craft standards. |
| [`references/google-stack-prompt-playbooks.md`](references/google-stack-prompt-playbooks.md) | Ready-to-use prompt formulas and local Python/`Pillow`/`PyAV`/Blender/`ffmpeg` scripts for Antigravity, `Nano Banana` (`2.1`/`Pro`/`2 Lite`), `Gemini Omni 1.2 Flash`, `Veo 3.1 Lite`, `Gemini 3.8 Flash TTS`, and `Lyria 3.5`. |
| [`references/troubleshooting-and-iteration.md`](references/troubleshooting-and-iteration.md) | Director Critique & V2 Improvisation protocol, Binary Drift Check & previz-leak strips, Edit vs. Re-Roll vs. Pivot matrix, 20 failure-mode fixes, and 3 end-to-end worked walkthroughs. |
| [`LICENSE`](LICENSE) | MIT License. |

---

## Supported Production Stack

- **Antigravity (Local VM, `0` Flow Credits):** `generate_image`, `view_file` inspection, Python (`Pillow`, `PyAV`, `Playwright`), `ffmpeg`, and headless `Blender` (`bpy`) / `Three.js` greybox previz.
- **Google Flow — Images (`flow.google.com`):** `Nano Banana 2.1`, `Nano Banana Pro`, and `Nano Banana 2 Lite` for 3-panel character sheets, empty `3/4` & reverse location plates, `#D9D9D9` wardrobe/SKU boards, and mask-edited Start/End frames.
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

## Installation

Clone this repository into your agent's skills directory (for example, Antigravity's `~/.gemini/skills/`):

```bash
git clone https://github.com/sagomedia/ai-filmmaking-director.git ~/.gemini/skills/ai-filmmaking-director
```

Or install/import [`SKILL.md`](SKILL.md) alongside the [`references/`](references/) folder in any `Agent Skills`-compatible environment.

---

## Local Tooling Prerequisites (Optional for Previz & Assembly)

```bash
# Python helpers (Pillow, PyAV, Playwright)
pip install pillow av playwright

# Video inspection, previz & finishing assembly
sudo apt-get update && sudo apt-get install -y ffmpeg blender
```

---

## Author & License

Created by **Gokula Krishnan** & **Sago Automation**.  
Licensed under the [MIT License](LICENSE).
