# Autonomous Director Loop, Stateless Muse Hands & Compounding Verifiers

> **Role in `ai-filmmaking-director`:** Load this playbook whenever running Google Sheet / Drive production queues (`FULL_AUTO`, `SEMI_AUTO`, `SAFE`), dispatching jobs to Meta Muse (`muse_relay.py` / `muse_bridge.py`), executing deterministic + visual verifiers (`verifiers.py`), maintaining `logs/run_trace.md`, or encoding human review feedback into permanent verifier rules (`verifiers.py learn`).

---

## 1. System Architecture: Sole Brain vs. Stateless Browser Hands

The autonomous pipeline cleanly separates **creative reasoning & verification** (Antigravity) from **browser click execution** (Meta Muse):

```text
You / Google Form
   │  (fills ONLY the `Requests` tab)
   ▼
Google Sheet (`Requests` | `Jobs` | `Verifiers`)  ◄────────────────────────────┐
   │                                                                           │
   ▼                                                                           │
Antigravity = SOLE BRAIN & CONTEXT HOLDER                                      │
   • Filmmaking skill (`SKILL.md`, `references/*`) + Continuity/Voice Bibles   │
   • Drive inspection (`gdrive`, `VR-012`) & zero-credit stills (`generate_image`)
   • 8-slot prompt compilation + `preflight_lint.py`                           │
   • `verifiers.py` + `drift_check.py` + `view_file` + `post_pipeline.py`      │
   • `logs/run_trace.md` + `.director_state/<REQUEST_ID>/decisions.tsv`        │
   │                                                                           │
   │  `scripts/muse_relay.py` (`muse-gadget` -> `webhook` -> `sheet` -> `manual`)
   ▼                                                                           │
Meta Muse = STATELESS BROWSER HANDS (`muse_pack/MUSE_RUNNER_PROMPT.md`)        │
   • Receives ONE self-contained numbered instruction per job                  │
   • Runs literal clicks on `flow.google.com`, `aistudio.google.com`, `flowmusic.app`
   • Uploads output to Drive -> returns Drive file ID + link + credits/settings │
   • NEVER holds creative history, NEVER rewrites prompts, NEVER bypasses gates │
   │                                                                           │
   ▼                                                                           │
Google Drive (`UGC AD CLIPS/productions/<REQUEST_ID>/...`) ────────────────────┘
   │
   ▼
User Review (`final/` + `logs/run_trace.md`) ──▶ `verifiers.py learn` (`VR-101+`)
```

### Strict Ownership Boundaries

| Component | Exact Responsibilities | Strictly Forbidden |
| :--- | :--- | :--- |
| **Antigravity (Sole Brain)** | Hold project context, Continuity & Voice Bibles, inspect existing Drive assets (`VR-012`), run `generate_image` / Blender previz (`0` Flow cr), compile `8`-slot plain-English prompts, lint via `preflight_lint.py`, dispatch via `muse_relay.py`, inspect returned media via `verifiers.py` + `drift_check.py` + `view_file`, maintain `logs/run_trace.md`, run `ffmpeg` assembly, and record learned rules via `verifiers.py learn`. | Never dump unverified whole-film prompts, never bypass `preflight_lint.py` before dispatch, never auto-mark `PASS` without reading returned media, and never ask Muse to improvise creative changes. |
| **Meta Muse (Stateless Browser Hands)** | Execute numbered steps literally on `flow.google.com`, `aistudio.google.com`, or `flowmusic.app`; enforce `Outputs = x1`; attach listed Drive references; paste verbatim prompt; download as `target_filename`; upload to `upload_folder_url`; reply with Drive file ID + link + observed settings + observed credits (or update `Jobs` row in `sheet` mode). | Never rewrite or "improve" prompts, never retain multi-shot creative memory, never guess missing references, and never attempt to bypass Google login, 2FA, CAPTCHA, or Meta Sentinel popups. |

### `muse_relay.py` Transport Priority Chain

When Antigravity dispatches a lint-clean job, `scripts/muse_relay.py` walks the configured transports in order and dispatches via the first healthy transport:

1. **`muse-gadget`** (`MuseGadgetTransport`): Uses local Linux `musegadget send-user-msg` over `MUSEGADGET_SOCK` (`/run/musegadget/musegadget.sock`).
2. **`webhook`** (`WebhookTransport`): Sends authenticated JSON `POST {MUSE_BRIDGE_URL}/jobs` (`Authorization: Bearer <MUSE_BRIDGE_TOKEN>`) to `scripts/muse_bridge.py` (which exposes REST + JSON-RPC `/mcp` tools for remote Muse).
3. **`sheet`** (`SheetBusTransport`): Writes/updates the `Jobs` tab row (`READY_FOR_MUSE`) in the 3-tab workbook for a Sheet-polling Muse session.
4. **`manual`** (`ManualTransport`): Always healthy fallback—writes `.director_state/<REQUEST_ID>/cards/<JOB_ID>.md` (and surfaces the Standardized Copy-Paste Handoff Card in chat).

> [!IMPORTANT]
> **Honest Sentinel & Security Gate Boundary:** Meta Muse's host-side **Sentinel** enforces action confirmations outside the agent and cannot be auto-approved by Antigravity or any script. Whenever Muse encounters a Google login wall, 2FA prompt, CAPTCHA/anti-bot check, daily quota exhaustion, missing Drive file, or changed UI button, it MUST stop immediately and reply `BLOCKED: <CODE> — <reason>`. Configure Meta's official `Settings -> Permissions -> Ask for some actions` allowlist strictly for the 5 workspace domains (`flow.google.com`, `aistudio.google.com`, `flowmusic.app`, `drive.google.com`, `docs.google.com`) as documented in `PORTABLE_SETUP.md`.

---

## 2. Resolution Ladder, Credit Accounting & Operating Modes

### Credit Governance (Updated)

- **No Default Hard Credit Cap:** `max_credits` defaults to **`None`** (unlimited) so multi-shot productions are never blocked arbitrarily. A user may optionally specify an integer `max_credits` on a `Requests` row (or `--max-credits` CLI flag) when a strict budget ceiling is desired.
- **Full Spend Transparency:** Every job logs `credits_est` in `Jobs`, actual observed credits in `Requests.credits_used`, and per-shot credit breakdowns in `logs/run_trace.md`.

### Resolution Ladder (`resolve_ladder` + `preflight_lint.py` Enforced)

| Quality Mode (`quality_mode`) | Flow Model | Draft / Gen Stage | Verification Gate (Mandatory Before Upscale) | Upscale Target | Plan & Rate Rules (`1–10s`, `Outputs = x1`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`NORMAL`** *(default)* | `Omni 1.2 Flash` | **`360p x1`** (`1 cr/s`) | `verifiers.py check` + `drift_check.py` + `view_file` | **`360p -> 720p`** (`0 cr` Plus+) | **Do NOT upscale to `1080p` or `4K` in `NORMAL` mode.** On `free` plan, upscale target is `none`. |
| **`HQ`** (`MANDATORY_HQ` opt-in) | `Omni 1.2 Flash` | **`720p x1`** (`3 cr/s`) | `verifiers.py check` + `drift_check.py` + `view_file` | **`720p -> 1080p`** (`0 cr` Plus+) | Requires explicit `HQ` / `MANDATORY_HQ` opt-in. `free` plan rejected. |
| **`ULTRA_4K`** (explicit opt-in) | `Omni 1.2 Flash` | **`720p x1`** (`3 cr/s`) | `verifiers.py check` + `drift_check.py` + `view_file` | **`720p -> 4K`** (`50 cr` Ultra-only) | Requires `plan_tier == ultra`. `360p -> 4K` and `1080p -> 4K` are excluded by Flow. |
| *Simple B-Roll / Ambient* | `Veo 3.1 Lite` | **`720p` flat** (`4/6/8s`) | `verifiers.py check` + `view_file` | **`none`** (native `720p`) | **`10 cr/clip`** (`5 cr` Ultra). `8s` only for `Ingredients` (`<=3` image refs). No Flow upscale. |

### Invariant Rules Across All Modes

1. **`Outputs = x1`:** Always enforce `outputs = 1` unless `allow_multi_output_reason` is explicitly recorded.
2. **`<=10s` Beat Discipline:** Keep clips `1–10s` (`11–15s` doubles per-second Omni billing and requires explicit `allow_extended_rate`).
3. **Two-Attempt Stop Rule (`max_attempts = 2`):** Never roll Attempt 3 with the same prompt/mechanism. After 2 failed attempts on a shot, **STOP** (`TWO_ATTEMPT_LIMIT`) or execute a deliberate Mechanism Pivot (`#3 Frames`, `#4 Previz`, `#6 Lane B TTS`).

### Operating Modes & Blocker Codes

| Mode (`autonomy_mode`) | Execution Behavior | When Execution Pauses / Stops |
| :--- | :--- | :--- |
| **`FULL_AUTO`** *(default for Sheet `Requests`)* | Bounded end-to-end orchestration from `Requests` intake -> Drive inspection & tree creation -> bibles/stills -> `preflight_lint.py` -> `muse_relay.py` -> `verifiers.py check` -> ladder upscale -> `post_pipeline.py` (`ffmpeg`) -> `logs/run_trace.md` + `Requests` update. | Stops cleanly as **`BLOCKED`** on `TWO_ATTEMPT_LIMIT`, `AUTH_REQUIRED`, `CAPTCHA_GATE`, `QUOTA_EXHAUSTED`, `MISSING_ASSET`, `TIMEOUT`, `UI_DRIFT`, `VERIFIER_FAILED`, `LINT_ERROR`, `BUDGET_EXCEEDED` *(only if optional `max_credits` set)*, or `MANUAL_PAUSE`. |
| **`SEMI_AUTO`** | Autonomous preparation and draft execution with human approval pauses at key milestones. | Pauses (`PAUSED`) after Continuity/Voice Bibles + master stills lock, and after V1 draft verification before upscaling or final assembly. |
| **`SAFE`** | Antigravity prepares bibles, free local stills (`generate_image`), and linted Handoff Cards, pausing before every Flow video dispatch. | Pauses before every Flow video job (`READY_FOR_MUSE` / Manual Handoff Card approval required prior to spend). |
| **Manual Handoff Card Fallback** | Used whenever `muse-gadget`, `webhook`, and `sheet` are unavailable or user runs interactively in chat. | Outputs the Standardized Copy-Paste Handoff Card (also saved to `.director_state/<REQUEST_ID>/cards/<JOB_ID>.md`) and waits for returned Drive link or local file. |

**Canonical Job Status Lifecycle:**
`QUEUED` -> `READY_FOR_MUSE` -> `IN_PROGRESS` -> `ASSET_READY` -> `PASS` / `FAIL` -> `DONE` *(or `BLOCKED` / `PAUSED`)*

---

## 3. 3-Tab Google Sheet + Drive Bus + Mandatory `run_trace.md`

### 3-Tab Workbook Contract (`templates/sheets/`)

| Tab (`CSV Template`) | Owner | Purpose & Schema |
| :--- | :--- | :--- |
| **`Requests`** (`01_Requests.csv`) | **User / Google Form** *(inputs)* · **Antigravity** *(status/output cols)* | The **only tab the user fills**. Inputs: `request_id, timestamp, what_i_want, prompt_notes, asset_or_drive_links, format, aspect_ratio, quality_mode, autonomy_mode, plan_tier, max_credits`. Outputs maintained by Antigravity: `status, progress, credits_used, drive_folder_url, final_video_url, trace_url, blocker_reason`. |
| **`Jobs`** (`02_Jobs.csv`) | **Antigravity <-> Meta Muse** | Stateless job queue: `job_id, request_id, shot_id, step, attempt, transport, status, target_filename, upload_folder_url, exact_muse_instruction, packet_json, returned_file_id, returned_file_url, credits_est, verifier_verdict, failed_rules, blocker_code, blocker_reason, updated_at`. |
| **`Verifiers`** (`03_Verifiers.csv`) | **Antigravity** *(mirrored from `verifiers/rules.json`)* | Active and retired quality checks (`rule_id, status, scope, kind, title, check_instruction, source_request, user_feedback, created_at`) covering `VR-001`..`VR-012` + learned `VR-101+`. |

### Google Drive Workspace Bus (`UGC AD CLIPS/`)

All production artifacts for a request live inside Drive folder `135Vtvsbq27QE2IQqVmfBps87P8yDOr9U` (`UGC AD CLIPS/`):

```text
UGC AD CLIPS/ (id: 135Vtvsbq27QE2IQqVmfBps87P8yDOr9U)
└── productions/
    └── <REQUEST_ID>/
        ├── inputs/    # Original user uploads & pulled source references
        ├── assets/    # Approved cast sheets, empty location plates, SKU boards, keyframes
        ├── previz/    # 0-credit storyboards, X/Y maps, Blender/Three.js playblasts, layout cards
        ├── audio/     # Gemini 3.8 TTS 24kHz WAVs, Lyria 3.5 stems, foley
        ├── renders/   # Downloaded Flow drafts & upscaled clips
        ├── logs/      # Binary drift sheets, leak strips, verifier reports, run_trace.md
        └── final/     # Master 24fps -14 LUFS finished cuts
```

> **Resource Search Discipline (`VR-012`):** Never generate duplicate characters, products, or B-roll blindly. Always inspect `asset_or_drive_links` and list existing files in Drive (`gdrive readonly ls 135Vtvsbq27QE2IQqVmfBps87P8yDOr9U`) first, check resolution/aspect/relevance via `view_file`, and log both **selected** and **skipped** candidates in `run_trace.md`.

### Mandatory 6-Section `logs/run_trace.md`

Every request writes and continuously updates `logs/run_trace.md` (via `scripts/workspace_sync.py write-trace`) and uploads/mirrors it to `UGC AD CLIPS/productions/<REQUEST_ID>/logs/run_trace.md`. It MUST contain all six sections:

1. **Form Input** — Exact `Requests` row parameters (`request_id`, `what_i_want`, `prompt_notes`, `format`, `aspect_ratio`, `quality_mode`, `autonomy_mode`, `plan_tier`, optional `max_credits`).
2. **Resources Searched & Used** — Drive folders/IDs queried, existing clips/images evaluated, why each candidate was selected or rejected (`VR-012`).
3. **Generated Stills & Prompts Sent** — Local `generate_image` / Blender previz files + `Nano Banana` / Flow / TTS / `Lyria 3.5` prompts, `preflight_lint.py` verdicts, and reference firewalls.
4. **Muse Handoffs & Returned Assets** — Every `Jobs` row (`job_id`, `attempt`, `transport`, `target_filename`, returned Drive ID/URL, observed settings, credits spent, or `BLOCKED` code).
5. **Verifier Results** — Exact `verifiers.py check` results (`VR-001`..`VR-012` + `VR-101+`), `drift_check.py` / `image_utils.py` artifact paths, and retry/pivot decisions.
6. **Post-Review Feedback Notes** — User inspection notes on the final cut or `run_trace.md`, plus any newly minted `VR-101+` rule IDs added via `verifiers.py learn`.

---

## 4. Core Engineering Principles (Lauren Tan / `pstack` Discipline)

Follow these six operational principles on every production run:

1. **Evidence Before Confidence:** Never mark a shot or final cut `PASS` from prompt intent or optimistic assumptions. Every asset must pass deterministic checks (`verifiers.py check` — which returns `BLOCKED` if a file is missing) and human-equivalent inspection (`view_file` Muted + Audio-Only passes, plus `drift_check.py` on character/previz shots).
2. **Encode Failures Into Verifiers:** Whenever a clip fails QC or a user spots any flaw in a finished video, prompt, or Drive search, never fix it only once in chat—encode the failure into `verifiers/observed_failures.tsv` and mint an active rule (`VR-101+`) in `verifiers/rules.json` via `verifiers.py learn`.
3. **Single State Owner:** Antigravity is the single source of truth for creative context, `project_bible/`, `.director_state/workbook.json` (and Sheet `Requests`/`Jobs`/`Verifiers`), `decisions.tsv`, and `logs/run_trace.md`. Meta Muse stays 100% stateless.
4. **Shortest Path:** Fix timing, trims, Dutch tilts, poster paste-backs, and audio ducking locally at `0` Flow credits (`ffmpeg`/`Pillow`) first; fix look/labels/end-frames in `Nano Banana 2.1` (`0` video cr) second; use bounded `Video Edit` third; re-roll at `360p x1` fourth; and pivot mechanism after `2` failures.
5. **Unslop:** Ban vague quality buzzwords (`"cinematic"`, `"ultra-realistic"`, `"8K"`), prohibit whole-film prompt dumps, enforce the `8`-slot prompt order with plain-English reference firewalls, lock exact entity counts, and require `Outputs = x1`.
6. **Boundary Discipline:** Respect every Google Creative Stack platform limit (no audio uploads to Flow, no mixing `Frames` + `Ingredients`, no `Insert`/`Remove`/`Camera` on extended clips, `<=10s` beats, `<250w` TTS chunks, `Instrumental: ON` in Lyria) and every security boundary (never bypass Sentinel, CAPTCHA, or 2FA).

---

## 5. Verbatim Checklist Playbooks

### Playbook 1: `Sheet Queue Run` (`FULL_AUTO` End-to-End Queue Execution)

```markdown
- [ ] 1. Pull pending request row from `Requests` (`status` in `QUEUED` / new row) or `workspace_sync.py init-request`.
- [ ] 2. Validate `quality_mode` (`NORMAL` default | `HQ` | `ULTRA_4K`), `autonomy_mode` (`FULL_AUTO` default), `plan_tier`, and optional `max_credits` (`None` = unlimited).
- [ ] 3. Provision Drive tree `UGC AD CLIPS/productions/<REQUEST_ID>/{inputs,assets,previz,audio,renders,logs,final}` (`workspace_sync.py ensure-drive`).
- [ ] 4. Search & inspect existing Drive assets referenced in `asset_or_drive_links` and `135Vtvsbq27QE2IQqVmfBps87P8yDOr9U` (`gdrive readonly ls` + `view_file`); record selected vs. skipped assets (`VR-012`) for `run_trace.md` Section 2.
- [ ] 5. Build `project_bible/` (Entity Ledger, Room Map, Voice Cast Bible, Shot List) and prototype `0`-credit storyboards / X-Y maps / 3D previz (`generate_image`, `previz_blender.py`, `image_utils.py`).
- [ ] 6. If `autonomy_mode == SAFE` or `SEMI_AUTO` milestone reached, run `workspace_sync.py pause` and wait for user approval.
- [ ] 7. Execute shots sequentially via **Playbook 2 (`Single Shot V1`)** and **Playbook 3 (`V2 Critique & Fix`)** until all shots pass verification and resolution-ladder upscaling (`NORMAL`: `360p->720p`; `HQ`: `720p->1080p`; `ULTRA_4K`: `720p->4K`).
- [ ] 8. Assemble master cut locally (`post_pipeline.py`: `detect-cuts`, `trim`, `trim-lyria`, `assemble-jcut` at `24 fps`, `-14 LUFS`), then run **Playbook 4 (`Fresh-Eye Critique (/interrogate)`)**.
- [ ] 9. Run `verifiers.py check --scope final_cut` (plus `--scope ugc` if `9:16` social) and final `view_file` AV check.
- [ ] 10. Upload `final/` master + `logs/run_trace.md` (`workspace_sync.py write-trace`) to Drive, update `Requests` row (`status = DONE`, `credits_used`, `drive_folder_url`, `final_video_url`, `trace_url`), or stop cleanly with `status = BLOCKED` + `blocker_reason` if halted.
```

### Playbook 2: `Single Shot V1`

```markdown
- [ ] 1. Route shot through Decisions Tree Gates 1-6 (`references/decision-engine-and-patterns.md`) to lock Mechanism (`#1-#7`), model (`Omni 1.2 Flash` / `Veo 3.1 Lite` / `Nano Banana` / `Gemini 3.8 TTS` / `Lyria 3.5`), duration (`<=10s`), and resolution from `resolve_ladder(quality_mode, model, plan)`.
- [ ] 2. Confirm all upstream references (`<=3` clean images, optional `<=3s` muted video ref) exist locally or on Drive and passed `view_file` check (`VR-012`).
- [ ] 3. Compile verbatim prompt using 8-slot order, plain-English reference firewalls, exact entity counts, colon dialogue (`<=25w` / `2.2-2.8 wps`), quotes only for signage, and `"No music, room tone and subtle foley only"` on raw video drafts.
- [ ] 4. Build job packet JSON (`target_filename` without spaces, `outputs = 1`, `attempt = 1`) and run `python3 scripts/preflight_lint.py --packet <packet.json>`. Fix any `FAIL` errors before proceeding.
- [ ] 5. If `autonomy_mode == SAFE`, output Manual Handoff Card and pause for user sign-off; otherwise run `workspace_sync.py dispatch-job` (which calls `muse_relay.py` across `muse-gadget -> webhook -> sheet -> manual`).
- [ ] 6. On Muse return (Drive file ID/URL or `BLOCKED`), call `workspace_sync.py record-return`. If `BLOCKED` (`AUTH_REQUIRED`, `CAPTCHA_GATE`, `QUOTA_EXHAUSTED`, `MISSING_ASSET`, `UI_DRIFT`, `TIMEOUT`), propagate `BLOCKED` to request and stop cleanly.
- [ ] 7. Download asset locally (`gdrive readonly download`), generate `drift_check.py binary` (or `leak-strip`) sheet when applicable, inspect via `view_file` (Pass A Muted + Pass B Audio-Only), and record rubric verdicts (`VR-007`..`VR-012` + `VR-101+`).
- [ ] 8. Run `verifiers.py check` + `workspace_sync.py verify-job`. On `PASS`: if `video_draft` and `resolve_ladder` returns upscale target (`720p` for `NORMAL`, `1080p` for `HQ`, `4K` for `ULTRA_4K`), dispatch the queued `_upscale` job cleanly.
```

### Playbook 3: `V2 Critique & Fix`

```markdown
- [ ] 1. Inspect returned V1 media via `view_file` (Pass A Muted + Pass B Audio-Only) and `drift_check.py`. Never re-roll blindly.
- [ ] 2. List **Locked Wins** (anchor traits, room geometry, timing, foley that passed and must stay intact).
- [ ] 3. Isolate **Single Root Cause** across the 5 layers (`Space/Blocking`, `Identity/Props`, `Performance/Physics`, `Localized Detail/Look`, `Audio/Voice/Sync`).
- [ ] 4. Choose the cheapest fix lever:
      - Path A: `0`-cr `ffmpeg` / `Pillow` fix (`trim`, `dutch-angle`, `paste-back`, `phone-eq`, `trim-lyria`)
      - Path B: `0`-video-cr `Nano Banana 2.1` still edit -> `Frames`
      - Path C: Bounded `Omni Video Edit` (only if un-extended, calm shot, `<=3` turns)
      - Path D: Single-lever `V2` prompt diff (`attempt = 2`, same draft resolution)
      - Path E: **Mechanism Pivot** (`#3 Frames`, `#4 Previz`, `#6 Lane B TTS`)
- [ ] 5. Enforce the **Two-Attempt Stop Rule**: if `attempt >= 2` already failed on the same mechanism, do NOT dispatch `attempt = 3`; stop as `BLOCKED: TWO_ATTEMPT_LIMIT` (or log a Mechanism Pivot in `decisions.tsv` if approved for the request).
- [ ] 6. Record decision in `decisions.tsv` (`workspace_sync.py` / `append_decision`), lint V2 packet via `preflight_lint.py`, dispatch via `muse_relay.py`, and re-verify via Playbook 2 Steps 6-8.
```

### Playbook 4: `Fresh-Eye Critique (/interrogate)`

Run this adversarial self-review pass on the assembled timeline (or before firing paid upscales) as if seeing the cut for the first time with zero sunk-cost bias. Sort **every** finding explicitly into one of four buckets:

```markdown
- [ ] 1. Watch the candidate cut end-to-end via `view_file` once muted (visuals/safe-zones/continuity) and once eyes-closed (audio/pacing/ducking/clicks).
- [ ] 2. Audit `logs/run_trace.md` against `Requests.what_i_want` and `Verifiers` active rules (`VR-001`..`VR-012` + `VR-101+`).
- [ ] 3. Sort EVERY finding into the 4 mandatory triage buckets:
      - **`act on`** — Concrete defect or verifier risk that MUST be fixed before delivery (e.g., `9:16` safe-zone collision, frame-0 freeze, drifted face, music drowning VO, wrong Drive clip used).
      - **`consider`** — Meaningful creative/pacing upgrade worth executing if within budget/turn scope (e.g., tighter `0.8s` J-cut, Dutch tilt `0`-cr punch-up).
      - **`noted`** — Minor artifact logged in `run_trace.md` for future monitoring without re-rendering now.
      - **`dismissed`** — Checked suspect item confirmed clean or intentional (record why so future reviewers don't re-flag it).
- [ ] 4. Execute all `act on` items (and approved `consider` items) before delivering `final/` and marking `Requests` `DONE`.
```

### Playbook 5: `Review & Learn Verifier (/reflect)`

```markdown
- [ ] 1. Gather all user comments on the finished cut, individual shots, prompts, or `logs/run_trace.md` (Section 2 Drive search, Section 3 prompts, Section 4 Muse handoffs).
- [ ] 2. For every user-identified issue (video defect, prompt flaw, audio flaw, or wrong Drive clip searched/used), isolate the generalized failure pattern and target `scope`.
- [ ] 3. Run `python3 scripts/verifiers.py learn ...` to append `verifiers/observed_failures.tsv` and mint an active `VR-101+` rule in `verifiers/rules.json`.
- [ ] 4. Sync the new rule to the Sheet `Verifiers` tab (`verifiers.py export-csv` + `workspace_sync.py sync-verifiers`).
- [ ] 5. Append the user feedback and new `VR-101+` rule ID to Section 6 (`Post-Review Feedback Notes`) of `logs/run_trace.md`.
- [ ] 6. Commit `verifiers/rules.json` and `verifiers/observed_failures.tsv` to Git so every future run and machine inherits the check automatically.
```

### Playbook 6: `Pause Safely`

```markdown
- [ ] 1. Do not leave any job half-written in `Jobs` or unlogged in `run_trace.md`.
- [ ] 2. Flush current `run_trace.md` (`workspace_sync.py write-trace`) with exact Drive IDs, prompts sent, and credits spent so far.
- [ ] 3. Run `workspace_sync.py pause --request <REQUEST_ID> --note "<exact stopping point & next action>"` to mark active `QUEUED`/`READY_FOR_MUSE` jobs `PAUSED`, update `Requests.status = PAUSED`, and write `.director_state/<REQUEST_ID>/RESUME.md`.
- [ ] 4. Report paused state, credits spent, and exact resume instruction cleanly.
```

### Playbook 7: `Session Pickup`

```markdown
- [ ] 1. Run `python3 scripts/workspace_sync.py pickup --request <REQUEST_ID>` to load `workbook.json`, `RESUME.md`, completed/pending/blocked jobs, and recent `decisions.tsv` entries.
- [ ] 2. Inspect `logs/run_trace.md` and `verifiers/rules.json` (in case new `VR-101+` rules were added since pause).
- [ ] 3. If Muse completed a `READY_FOR_MUSE` / `IN_PROGRESS` job while away, call `record-return` and run Playbook 2 Steps 6-8 before dispatching anything new.
- [ ] 4. Resume from the first `PENDING` / `PAUSED` step—never re-run already `DONE` shots or re-spend credits on verified assets.
```

---

## 6. Compounding Verifiers & Exact "Learn From User Review" Protocol

### Baseline Verifier Suite (`VR-001`..`VR-012`)

Every run checks active rules in `verifiers/rules.json` (mirrored to Sheet `Verifiers` tab). `verifiers.py check` aggregates verdicts conservatively: **`FAIL`** if any active rule fails, else **`BLOCKED`** if any active rule is missing evidence (`file_path` missing or `rubric` verdict not yet supplied via `view_file` inspection), else **`PASS`**.

| Rule ID | Kind | Scope | What It Verifies |
| :--- | :--- | :--- | :--- |
| **`VR-001`** | `deterministic` | `all` | Returned file exists, is readable, and has non-zero bytes (`BLOCKED` if missing). |
| **`VR-002`** | `deterministic` | `video_draft,video_upscale` | `min(width, height)` matches ladder target (`360p`±16, `720p`±16, `1080p`±16, `4K`±32) for both `16:9` and `9:16`. |
| **`VR-003`** | `deterministic` | `still,video_draft,video_upscale,final_cut` | Output aspect ratio (`16:9`, `9:16`, `W:H`) matches target within `4%` tolerance. |
| **`VR-004`** | `deterministic` | `video_draft,video_upscale` | Clip duration via PyAV matches requested duration within `±0.6s`. |
| **`VR-005`** | `deterministic` | `final_cut` | Final master cut is normalized to `24 fps` (`±0.5`) and has `>=1` audio stream. |
| **`VR-006`** | `deterministic` | `audio` | `Gemini 3.8 TTS` WAV is `24000 Hz`, `1` channel (mono), `16-bit` PCM (`sampwidth=2`), with non-zero RMS signal. |
| **`VR-007`** | `rubric` | `video_draft,video_upscale` | Identity, wardrobe, and exact entity count match cast/product sheet (verified via `drift_check.py binary` + `view_file`). |
| **`VR-008`** | `rubric` | `ugc,final_cut` | `9:16` safe zones are clear of clipped captions/faces/CTAs (top `14%`, bottom `35%`, sides `6%`). |
| **`VR-009`** | `rubric` | `still,video_draft,video_upscale,final_cut` | Zero unwanted watermarks, corner logos, or garbled signage/product text. |
| **`VR-010`** | `rubric` | `video_draft` | Raw Flow draft has room tone/foley only (no unwanted music) and clean lip-sync/audio. |
| **`VR-011`** | `rubric` | `prompt` | Prompt follows `8`-slot order, plain-English reference firewalls, and zero AI slop buzzwords. |
| **`VR-012`** | `rubric` | `resources` | Existing Drive folders/assets were searched & visually inspected before generating duplicates or attaching low-quality clips. |

### Exact "Learn From User Review" Protocol (`VR-101+`)

Whenever the user inspects a finished video or `logs/run_trace.md` and points out **any** problem—whether a **visual/audio video defect**, a **prompt flaw**, or a **wrong/missed Drive clip searched or used**—run this exact 4-step loop immediately:

1. **Map Defect to Scope & Root Cause:**
   - Visual/motion/framing flaw on draft or upscale -> `scope: "video_draft,video_upscale"` or `"final_cut"`
   - Safe-zone / UGC platform issue -> `scope: "ugc,final_cut"`
   - Prompt phrasing / missing firewall / wrong word budget -> `scope: "prompt"`
   - Wrong, blurry, unverified, or missed Drive clip in `run_trace.md` Section 2 -> `scope: "resources"`
2. **Mint Permanent Rule (`VR-101+`) & Log Failure Row:**
   Run `scripts/verifiers.py learn` (which appends `verifiers/observed_failures.tsv` AND adds a new active rule `VR-101+` to `verifiers/rules.json`):
   ```bash
   python3 scripts/verifiers.py learn \
     --request-id REQ-2026-042 \
     --shot-id S02 \
     --scope resources \
     --title "Verify raw UGC clip aspect and lighting before Ingredients attach" \
     --instruction "Check Drive clip orientation and overcast daylight match before attaching as Ingredient; log skipped clips in run_trace.md." \
     --feedback "Used blurry landscape testimonial clip instead of portrait kitchen B-roll in UGC AD CLIPS" \
     --cause "Selected first Drive search hit by filename without view_file or aspect check" \
     --asset-ref "drive:1AbCdEfGhIjKlMnOp"
   ```
3. **Sync to Sheet `Verifiers` Tab & Update `logs/run_trace.md`:**
   ```bash
   python3 scripts/verifiers.py export-csv --out templates/sheets/03_Verifiers.csv
   python3 scripts/workspace_sync.py --state-dir .director_state sync-verifiers --csv-out templates/sheets/03_Verifiers.csv
   ```
   Record the user review comment and newly created `VR-101+` rule ID in Section 6 (`Post-Review Feedback Notes`) of `logs/run_trace.md`.
4. **Persist in Git:**
   Commit `verifiers/rules.json`, `verifiers/observed_failures.tsv`, and `templates/sheets/03_Verifiers.csv` so every future request—and any newly provisioned laptop or Muse account—automatically enforces the learned check!
