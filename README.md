# AI Filmmaking Director

An end-to-end AI filmmaking, commercial, UGC/social ad, music video, and narrative production skill (`ai-filmmaking-director`) designed around a **Sole Brain vs. Stateless Browser Hands** architecture across **Antigravity**, **Meta Muse**, and the **Google Creative Stack** — bundled with **autonomous Sheet/Drive orchestration**, **preflight & compounding verifiers**, **zero-credit QC/previz/assembly scripts**, **portable multi-laptop/multi-Muse setup**, and **project bible templates**.

Instead of dumping unverified film prompts in one turn or trusting browser agents with long creative memory, **Antigravity** holds all continuity bibles, storyboards, prompt engineering, linting, verification, `run_trace.md` logging, and `ffmpeg` assembly, while **Meta Muse** acts purely as stateless browser hands executing self-contained numbered click instructions and returning Google Drive links (or clean `BLOCKED` stops).

---

## Architecture & End-to-End Flow

```text
You (or Google Form)
   │  fills ONLY the `Requests` tab
   ▼
Google Sheet (`Requests` | `Jobs` | `Verifiers`)  ◄────────────────────────────────────┐
   │                                                                                   │
   ▼                                                                                   │
Antigravity Brain (Sole Context Holder)                                                │
   • Skill & Continuity/Voice Bibles (`SKILL.md`, `references/*`, `project_bible/`)    │
   • Drive asset search (`VR-012`) & zero-credit stills/previz (`generate_image`/bpy)  │
   • 8-slot prompt compilation + `preflight_lint.py`                                   │
   • `verifiers.py` + `drift_check.py` + `post_pipeline.py` (`ffmpeg`)                 │
   • `logs/run_trace.md` + `decisions.tsv`                                             │
   │                                                                                   │
   │  `scripts/muse_relay.py` (`muse-gadget` -> `webhook` -> `sheet` -> `manual`)      │
   ▼                                                                                   │
Meta Muse Browser Hands (`muse_pack/MUSE_RUNNER_PROMPT.md`, Stateless)                 │
   • Opens exact URL (`flow.google.com`, `aistudio.google.com`, `flowmusic.app`)       │
   • Enforces `Outputs = x1`, ladder settings, ref attachments, verbatim prompt        │
   • Uploads output to Drive -> returns Drive ID/URL + credits (or `BLOCKED: <CODE>`)  │
   │                                                                                   │
   ▼                                                                                   │
Google Drive (`UGC AD CLIPS/productions/<REQUEST_ID>/...`) ────────────────────────────┘
   │
   ▼
Review & Compounding Verifiers
   • Inspect `final/` + 6-section `logs/run_trace.md`
   • Any defect/prompt flaw/bad Drive pick -> `verifiers.py learn` -> `VR-101+` in Git & Sheet
```

---

## Repository Structure

```text
ai-filmmaking-director/
├── SKILL.md                                                 # Core skill entrypoint, Resolution Ladder & Handoff spec
├── README.md                                                # Architecture overview, portability & CLI quickstart
├── PORTABLE_SETUP.md                                        # 2-min laptop migration, 60s Muse switch, Sentinel & Sheet/Bridge guide
├── config.example.env                                       # Zero-secret environment template (copied to `.env` by setup.sh)
├── setup.sh                                                 # Idempotent bootstrapper (checks deps, creates .env, links skill, runs tests)
├── LICENSE                                                  # MIT License
├── .gitignore
├── muse_pack/                                               # Stateless Meta Muse browser-runner kit
│   ├── MUSE_RUNNER_PROMPT.md                                # Paste-once `browser-runner` skill prompt
│   ├── SITE_CHEATSHEET.md                                   # 1-page UI click reference (Flow, AI Studio, Flow Music, Drive/Sheets)
│   └── commands.d/                                          # Parameterized Linux `muse-gadget-sdk` command manifests
│       ├── run_director.json                                # Invokes `agy -p` inside `<REPO_PATH>`
│       └── check_status.json                                # Runs `scripts/workspace_sync.py status`
├── verifiers/                                               # Git-tracked compounding quality memory
│   ├── rules.json                                           # Baseline `VR-001`..`VR-012` + learned `VR-101+` verifier rules
│   └── observed_failures.tsv                                # Audit log of user-reported defects & promoted rule IDs
├── templates/
│   ├── project_bible/                                       # Starter templates for multi-shot productions
│   │   ├── 01-continuity-and-entity-ledger.md               # Palette, 180° geography & Duo Contrast Matrix
│   │   ├── 02-voice-cast-and-audio-bible.md                 # Two-Lane Voice Cast & Lyria 3.5 3-marker brief
│   │   └── 03-shot-list-and-handoff-tracker.md              # Shot ledger & V1->V2 critique log
│   └── sheets/                                              # 3-tab Google Sheet CSV schemas
│       ├── 01_Requests.csv                                  # User/Google Form intake tab (only tab user fills)
│       ├── 02_Jobs.csv                                      # Antigravity <-> Muse dispatch/return queue
│       └── 03_Verifiers.csv                                 # Mirror of `verifiers/rules.json`
├── references/                                              # Skill runtime playbooks (loaded on demand)
│   ├── autonomous-director-loop.md                          # Brain/Hands loop, 7 checklists, `/interrogate`, `/reflect`, `verifiers.py learn`
│   ├── decision-engine-and-patterns.md                      # 6-axis Decision Tree, 6 Format Profiles, Mechanisms #1-#7
│   ├── google-stack-prompt-playbooks.md                     # Prompt formulas & Python/Blender/ffmpeg playbooks
│   └── troubleshooting-and-iteration.md                     # V1->V2 critique protocol, 20 fixes & 3 full walkthroughs
├── research/                                                # Primary-source specs & creator technique synthesis
│   ├── 01-google-creative-stack-official-specs.md           # Flow, Omni 1.2, Veo 3.1 Lite, Nano Banana, Gemini 3.8 TTS, Lyria 3.5 specs & sources
│   ├── 02-creator-techniques-and-methodology-synthesis.md   # 30+ creator methods mapped to Mechanisms #1-#7
│   └── 03-cinematography-audio-and-format-knowledge-base.md # Optics, beat/dialogue math, anti-slop rules & 4-layer mixing
├── scripts/                                                 # Runnable zero-credit local QC, orchestration & post tools
│   ├── credit_budget_estimator.py                           # Resolution ladder resolver, Flow credit estimator & dialogue pacing check
│   ├── preflight_lint.py                                    # Hard pre-dispatch linter (models, ladders, x1, platform limits, prompt hygiene)
│   ├── verifiers.py                                         # Deterministic + rubric verification engine & `learn` rule compiler (`VR-101+`)
│   ├── muse_relay.py                                        # Stateless Muse instruction compiler & transport relay (`muse-gadget->webhook->sheet->manual`)
│   ├── workspace_sync.py                                    # 3-tab workbook store, Drive Bus, `run_trace.md` writer, pause/pickup state
│   ├── muse_bridge.py                                       # Optional bearer-authenticated FastAPI HTTP + JSON-RPC `/mcp` bridge
│   ├── drift_check.py                                       # Binary Drift Check & 12-frame Motion-Leak Strip (PyAV + Pillow)
│   ├── image_utils.py                                       # 50% align blend, headless panel mask, paste-back & grid-previz MP4
│   ├── post_pipeline.py                                     # ffmpeg cut detection, 0.7x fight previz, Dutch tilt, Lyria trim & -14 LUFS J-cut mix
│   └── previz_blender.py                                    # Headless Blender (bpy) 3D greybox + Red Ball proxy previz
└── tests/
    └── test_director_suite.py                               # Comprehensive automated verification suite
```

---

## Resolution Ladder & Credit Rules

- **No Default Hard Credit Cap:** `max_credits` defaults to **`None`** (unlimited unless explicitly set per `Requests` row or `--max-credits`). All estimated and observed credits are logged transparently across `Jobs`, `Requests.credits_used`, and `logs/run_trace.md`.
- **Mandatory Invariants:** `Outputs = x1`, **`<=10s`** beat discipline (`11–15s` double-rate requires explicit opt-in), and the **2-Attempt Stop Rule** (`TWO_ATTEMPT_LIMIT` / Mechanism Pivot after 2 failed attempts).

| Quality Mode (`quality_mode`) | Flow Model | Draft / Gen Stage | Mandatory Gate Before Upscale | Upscale Target | Plan & Rate Rules (`1–10s`, `x1`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`NORMAL`** *(default)* | `Omni 1.2 Flash` | **`360p x1`** (`1 cr/s`) | `verifiers.py` + `drift_check.py` + `view_file` | **`360p -> 720p`** (`0 cr` Plus+) | **Do NOT upscale to `1080p` or `4K` in `NORMAL`.** (`free` plan: `none`.) |
| **`HQ`** (`MANDATORY_HQ` opt-in) | `Omni 1.2 Flash` | **`720p x1`** (`3 cr/s`) | `verifiers.py` + `drift_check.py` + `view_file` | **`720p -> 1080p`** (`0 cr` Plus+) | Explicit opt-in only; rejected on `free` plan. |
| **`ULTRA_4K`** (explicit opt-in) | `Omni 1.2 Flash` | **`720p x1`** (`3 cr/s`) | `verifiers.py` + `drift_check.py` + `view_file` | **`720p -> 4K`** (`50 cr` Ultra) | Requires `plan_tier == ultra`. `360p->4K` & `1080p->4K` excluded. |
| *Simple B-Roll / Ambient* | `Veo 3.1 Lite` | **`720p` flat** (`4/6/8s`) | `verifiers.py` + `view_file` | **`none`** (native `720p`) | **`10 cr/clip`** (`5 cr` Ultra; `0 cr` Lower Priority Ultra 20x). No `Video Edit`/`Extend`. |

---

## Operating Modes & Workspace Bus

- **`FULL_AUTO` (Bounded Default for Sheet `Requests`):** Executes end-to-end from Sheet request intake through ladder upscale and `ffmpeg` assembly, stopping cleanly as `BLOCKED` on `TWO_ATTEMPT_LIMIT`, `AUTH_REQUIRED`, `CAPTCHA_GATE`, `QUOTA_EXHAUSTED`, `MISSING_ASSET`, `TIMEOUT`, `UI_DRIFT`, `VERIFIER_FAILED`, `LINT_ERROR`, `BUDGET_EXCEEDED` *(when optional `max_credits` is set)*, or `MANUAL_PAUSE`.
- **`SEMI_AUTO`:** Pauses for human review after Continuity/Voice Bibles + stills lock and after V1 draft checks before upscale/assembly.
- **`SAFE` & Manual Handoff Card Fallback:** Pauses before every Flow video dispatch (`manual` transport writes `.director_state/<REQUEST_ID>/cards/<JOB_ID>.md` and outputs Copy-Paste Handoff Cards in chat).
- **Drive Workspace Tree (`135Vtvsbq27QE2IQqVmfBps87P8yDOr9U`):** `UGC AD CLIPS/productions/<REQUEST_ID>/{inputs,assets,previz,audio,renders,logs,final}`, maintaining the 6-section `logs/run_trace.md` (Form Input, Resources Searched & Used, Generated Stills & Prompts Sent, Muse Handoffs & Returned Assets, Verifier Results, Post-Review Feedback Notes).

---

## Portability (New Laptop in 2 Min / New Muse in 60 Sec)

Full walkthrough in **[`PORTABLE_SETUP.md`](PORTABLE_SETUP.md)** and automated via **[`./setup.sh`](setup.sh)**:

- **Move to a Brand-New Laptop (2 Minutes):**
  1. `git clone https://github.com/sagomedia/ai-filmmaking-director.git && cd ai-filmmaking-director`
  2. `./setup.sh --install-deps` *(idempotent: checks Python `3.10+`, installs `pillow`/`av`/`fastapi`/`uvicorn`, creates `.env` from [`config.example.env`](config.example.env) without overwriting, links `~/.gemini/skills/ai-filmmaking-director`, and runs `tests/`)*
  3. Edit `.env` (`DIRECTOR_SHEET_ID`, optional `MUSE_BRIDGE_URL`/`MUSE_BRIDGE_TOKEN`) and reconnect Antigravity plugins (`gdrive`, `gsheets`, `github`).
  4. **Zero Lost Learning:** Your compounding rules in [`verifiers/rules.json`](verifiers/rules.json) and failure history in [`verifiers/observed_failures.tsv`](verifiers/observed_failures.tsv) travel automatically via Git.
- **Switch to a Different Meta Muse Account (60 Seconds):**
  1. Sign into Google once inside the new Muse browser.
  2. Apply Meta's official **`Settings -> Permissions -> Ask for some actions`** allowlist for ONLY the 5 Google Creative Stack / Drive / Sheets sites (see [`PORTABLE_SETUP.md`](PORTABLE_SETUP.md) Section 3—never attempt to bypass Meta Sentinel, 2FA, or CAPTCHA).
  3. Paste [`muse_pack/MUSE_RUNNER_PROMPT.md`](muse_pack/MUSE_RUNNER_PROMPT.md) (`"Save this as a skill called browser-runner"`). *(Optional Linux `muse-gadget-sdk`: `musegadget unpair && musegadget pair`.)*

---

## Supported Production Stack & Core Mechanisms (`#1`–`#7`)

- **Antigravity — Sole Brain (`0` Flow Credits):** `generate_image`, `view_file` inspection, Python (`Pillow`, `PyAV`, `FastAPI`, `Playwright`), `ffmpeg`, headless `Blender` (`bpy`) / `Three.js` greybox previz, linting, verifiers, and `run_trace.md`.
- **Google Flow (`flow.google.com`):** `Nano Banana 2.1`, `Nano Banana Pro`, `Nano Banana 2 Lite` (`0` video cr); `Gemini Omni 1.2 Flash` (`Ingredients`, `Frames`, `Video Edit`, `Omni Extend`, `@Voice` / `Characters` / `@me`); `Veo 3.1 Lite` (`4/6/8s` `720p` flat).
- **Google AI Studio & Flow Music:** `Gemini 3.8 Flash TTS` & `Flash-Lite TTS` (`24 kHz` mono WAV, `<angle-bracket>` tags, `speech_metadata.style`); `Lyria 3.5` (`flowmusic.app`, `Instrumental: ON`, `Allow community remix: OFF`, WAV + 4 stems).

**Mechanisms (`#1`–`#7`):** **#1** Multi-Beat Scripted Scene (`Ingredients` + seams) · **#2** Single-Job Ref + Multi-Shot Continuity ("One Face, 20 Shots") · **#3** `Frames` Start→End Interpolation & Match Cuts · **#4** Previz Lock (3D Greybox & Phone Ref) · **#5** Contact-Sheet, Grid-Collage & Wardrobe Boards · **#6** Two-Lane Voice-First Casting & Audio (`@Voice` + `Gemini 3.8 TTS` + `Lyria 3.5`) · **#7** Circular Draft → Surgical `Video Edit` → Ladder Upscale (`NORMAL` `720p`, `HQ` `1080p`, `ULTRA_4K` `4K`).

---

## CLI Scripts Quickstart (`0` Flow Credits)

```bash
# 1. Estimate Flow credits & 20% V2 reserve (NORMAL 360p->720p vs HQ 720p->1080p; no default cap)
python3 scripts/credit_budget_estimator.py shot --model omni --duration 8 --quality-mode normal --plan pro
python3 scripts/credit_budget_estimator.py shot --model omni --duration 8 --quality-mode hq --plan pro

# 2. Check spoken word density (2.2–2.8 wps + 20% handle) & Lane A vs Lane B fit
python3 scripts/credit_budget_estimator.py dialogue --duration 8 --text "You left the lid loose, darling."

# 3. Pre-flight lint a job packet before dispatching to Meta Muse
python3 scripts/preflight_lint.py --packet packet.json

# 4. Check Muse transport health, compile stateless instructions, or dispatch via fallback chain
python3 scripts/muse_relay.py health
python3 scripts/muse_relay.py compile --packet packet.json
python3 scripts/muse_relay.py dispatch --packet packet.json --upload-folder-url https://drive.google.com/drive/folders/135Vtvsbq27QE2IQqVmfBps87P8yDOr9U

# 5. Orchestrate 3-tab workbook, live Google Sheet, Drive bus, run_trace.md & pause/pickup
python3 scripts/workspace_sync.py bootstrap-drive --name "AI Filmmaking Director — Productions"
python3 scripts/workspace_sync.py bootstrap-sheet --title "AI Filmmaking Director — Control Sheet"
python3 scripts/workspace_sync.py --dry-run ensure-drive --request REQ-001
python3 scripts/workspace_sync.py init-request --request REQ-001 --what-i-want "15s UGC demo" --format ugc --aspect-ratio 9:16 --quality-mode NORMAL --autonomy-mode FULL_AUTO --plan-tier pro
python3 scripts/workspace_sync.py pull-sheet --merge-verifiers
python3 scripts/workspace_sync.py status
python3 scripts/workspace_sync.py write-trace --request REQ-001 --out logs/run_trace.md
python3 scripts/workspace_sync.py pause --request REQ-001 --note "Paused after V1 draft checks"
python3 scripts/workspace_sync.py pickup --request REQ-001

# 6. Run compounding verifiers & promote user-review defects into permanent VR-101+ rules
python3 scripts/verifiers.py list
python3 scripts/verifiers.py check --scope video_draft --file renders/v1_360p.mp4 --expected-res 360p --aspect 9:16 --expected-duration 8 --sheet assets/char_sheet.png
python3 scripts/verifiers.py learn --request-id REQ-001 --shot-id S02 --scope resources --title "Verify Drive clip aspect" --instruction "Inspect Drive clip orientation before attach" --feedback "Selected wrong landscape clip" --cause "Trusted filename without view_file" --asset-ref "drive:FILE_ID"
python3 scripts/verifiers.py export-csv --out templates/sheets/03_Verifiers.csv
python3 scripts/workspace_sync.py sync-verifiers --csv-out templates/sheets/03_Verifiers.csv

# 7. Optional FastAPI webhook / MCP bridge for remote Meta Muse hands
uvicorn scripts.muse_bridge:create_app --factory --host 127.0.0.1 --port 8765

# 8. Zero-credit visual QC, Pillow utilities, Blender previz & ffmpeg 4-layer assembly
python3 scripts/drift_check.py binary --sheet assets/char_sheet.png --video renders/v1_360p.mp4 --out logs/drift.jpg
python3 scripts/drift_check.py leak-strip --previz previz/previz_3s.mp4 --draft renders/v1_360p.mp4 --out logs/leak.jpg
python3 scripts/image_utils.py grid-previz --out-png previz/layout.png --out-mp4 previz/layout.mp4
python3 scripts/image_utils.py paste-back --master assets/master.png --edited assets/edited.png --box 280,1840,1420,2060 --out assets/final.png
blender -b -P scripts/previz_blender.py -- --out-dir ./previz --duration 3.0 --lens 35 --vehicle-sphere
python3 scripts/post_pipeline.py --dry-run assemble-jcut --shot-a a.mp4 --shot-b b.mp4 --foley foley.wav --vo vo.wav --music mus.wav --out master_final.mp4
```

---

## Skill Installation & Optional System Tools

Run the idempotent bootstrapper after cloning (see [`PORTABLE_SETUP.md`](PORTABLE_SETUP.md) for full details):

```bash
git clone https://github.com/sagomedia/ai-filmmaking-director.git
cd ai-filmmaking-director
./setup.sh --install-deps
```

```bash
# Optional local system packages for post_pipeline.py & previz_blender.py
sudo apt-get update && sudo apt-get install -y ffmpeg blender
```

---

## Author & License

Created by **Gokula Krishnan** & **Sago Automation**.  
Licensed under the [MIT License](LICENSE).
