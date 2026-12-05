# Meta Muse — 1-Page Google Stack & Drive/Sheets UI Cheatsheet

Stateless click reference for [`browser-runner`](MUSE_RUNNER_PROMPT.md). Never alter Antigravity's prompt text or bypass login / 2FA / CAPTCHA / Meta Sentinel gates.

---

## 1. Google Flow (`https://flow.google.com`)

### Global Prompt-Bar Controls (Check Every Run)
- **Output Multiplier:** Click settings icon in prompt bar -> switch **`x2` -> `x1`** (mandatory default).
- **Aspect Ratio:** Set **`16:9`** or **`9:16`** in prompt-bar Settings (text alone cannot override).
- **Flow Agent Safety (if opened):** `Confirm before generating = Always`, `Outputs = x1`, `Agent Instructions` includes `"no text, no titles, no signatures"`.

### Image Generation (`0` Flow Video Credits; Rolling 24h Image Quota)
| Model | Exact Controls | Typical Job |
| :--- | :--- | :--- |
| **`Nano Banana 2.1`** | Mode: Image · Res: `1K` / `2K` / `4K` · **Mask / Ink Edit** brush for localized edits | Default cast/plate edits, Start->End frame edits, `#D9D9D9` boards |
| **`Nano Banana Pro`** | Mode: Image · Res: `1K` / `2K` / `4K` | 3-panel master cast sheets, 4-5 char merges, dense typography |
| **`Nano Banana 2 Lite`** | Mode: Image · Res: `1K` ONLY | Fast single-shot rough drafts only |

### Video Generation (`Omni 1.2 Flash` & `Veo 3.1 Lite`)
- **`Omni 1.2 Flash` — Modes (Mutually Exclusive!):**
  - **`Ingredients`**: Attach **2-3 clean image refs** (`+ <=1` muted video ref `<=3s`). Bind voices under `Ingredients -> Voices` (`Create New Voice` / `@Voice: Name` / `Character Cards`). Never use `<FIRST_FRAME>` / `<IMAGE_REF_N>` tags.
  - **`Frames` (Web-only)**: Select **`First`** or **`First and last`** (`3-10s` for Start+End; `3-15s` Plus+ Start-only). **Cannot combine with `Ingredients`.**
  - **`Save frame` Rule**: Pausing a clip does NOT add a frame to assets. Hover the generated clip -> click **`Save frame`** -> then pick it in `Frames`.
  - **`Video Edit` (`Materials`)**: Upload/add clip via `+` -> click **`⋮ -> Add to prompt`** (`<=15s`, max `3` turns). **Never run `Insert`/`Remove`/`Camera` on an already-extended clip** (and uploaded-clip edits are unavailable in EEA/UK/CH).
  - **`Omni Extend` (Plus+ Web-only)**: Click **`+`** on the generated clip timeline (`+3-10s`, reads final `10s`, drops `@Voice`—follow Antigravity's restated prompt).
- **`Veo 3.1 Lite`**: Fixed **`4s` / `6s` / `8s`** at **`720p`** (`Ingredients` is **`8s` ONLY** with `<=3` image refs; `Frames` `4/6/8s`; no `Video Edit` or `Extend`; no Flow upscale).

### Resolution Ladder & Upscale Clicks
| Quality Mode | Draft Click | Upscale Click (After Antigravity `PASS`) | Forbidden |
| :--- | :--- | :--- | :--- |
| **`NORMAL` (default)** | `Omni`: **`360p`**, **`x1`** (`Veo Lite`: `720p`) | **`360p -> 720p`** button on locked clip | Do NOT upscale to `1080p` or `4K` in `NORMAL` |
| **`HQ`** (`MANDATORY_HQ`) | `Omni`: **`720p`**, **`x1`** | **`720p -> 1080p`** button | Not available on `free` plan |
| **`ULTRA_4K`** | `Omni`: **`720p`**, **`x1`** | **`720p -> 4K`** button (`Ultra` only) | `360p -> 4K` and `1080p -> 4K` unsupported |

---

## 2. Google AI Studio (`https://aistudio.google.com`) — TTS

1. Open **Speech Playground / Audio** -> select **`Gemini 3.8 Flash TTS`** (or **`Gemini 3.8 Flash-Lite TTS`**).
2. **Voice Selection:** Select the exact named prebuilt Studio/Playground voice (`Aoede`, `Leda`, `Sulafat`, `Callirrhoe`, `Puck`, `Algenib`, `Charon`, etc.) or exact `voice_...` ID specified (only use `Voice Design` / `Voice Remixing` if card specifies Paid Tier 1+).
3. **`speech_metadata.style` / Style Box:** Paste ONLY the short `2-5` word delivery cue given (or leave blank if empty). **Never paste `Audio Profile` or `Director's Notes` paragraphs.**
4. **Verbatim Text Box:** Paste Antigravity's text literally (keep `<laugh>`, `<sigh>`, `<short pause>`, `|backchannel|`, `/IPA/`, `ALL CAPS` untouched; do NOT add `Speaker 1:` or `[brackets]`).
5. **Run & Export:** Wait for synthesis -> download **`24 kHz` mono 16-bit PCM WAV** as exact `target_filename`.

---

## 3. Google Flow Music (`https://flowmusic.app`) — `Lyria 3.5`

1. Confirm **`flowmusic.app`** (no hyphen; tick Google One benefits on first login if applicable).
2. Select **`Lyria 3.5`** (or `lyria-3-pro-preview` / `lyria-3-clip-preview` if specified).
3. Optional mood refs: `Add -> Photos` (only if card lists reference stills).
4. **Mandatory Toggles (before Generate):**
   - **`Instrumental`**: **`ON`** (unless card explicitly says `allow_vocals: true`).
   - **`Allow community remix`**: **`OFF`** (always off on private/client tracks).
5. Paste the exact 3-marker prompt verbatim -> Generate -> Download **WAV + 4 stems** (`Drums`, `Bass`, `Other`, `Vocals`) with exact `target_filename`.

---

## 4. Google Drive Connector & Google Sheets (`docs.google.com`)

- **Drive Upload / Download (Connector ONLY):** Use your **Google Drive connector** with the exact `file_id` (for downloads) or `folder_id` from `upload_folder_url` (for uploads). Never open `drive.google.com` in the browser when Flow runs under a different Google account.
- **`Jobs` Sheet Update (`sheet` mode only — NEVER shift/clear `H:K`):** Find row by `job_id` (`col A`):
  - **On success:** Write ONLY `G` (`status=ASSET_READY`), `L` (`returned_file_id`), `M` (`returned_file_url`), `N` (`credits_est`), `R` (`flow_project_url=<Flow URL>` if Flow), and `S` (`updated_at`).
  - **On blocker:** Write ONLY `G` (`status=BLOCKED`), `Q` (`blocker_code`: `AUTH_REQUIRED` | `CAPTCHA_GATE` | `QUOTA_EXHAUSTED` | `MISSING_ASSET` | `UI_DRIFT` | `TIMEOUT`), `R` (`blocker_reason`), and `S` (`updated_at`).
  - Never edit `Requests` user columns or `Verifiers` rows.
