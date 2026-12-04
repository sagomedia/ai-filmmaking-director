# Google Creative Stack — Verified Model, Credit & Boundary Specification (Dec 2026)

> **Purpose:** Reference specification synthesized from official Google Flow, Google AI Studio, and Google Flow Music documentation plus live ecosystem verification (checked December 2026). All rules in `SKILL.md` and `references/` enforce these exact limits and pricing tables.

---

## 1. Four-Workspace Architecture

| Workspace | Surface | Primary Models / Engines | Primary Production Role |
| :--- | :--- | :--- | :--- |
| **1. Antigravity (Local VM)** | Local runtime & toolchain | `generate_image` (≤3 `ImagePaths`), `view_file` (≤100 MB media inspection), Python 3.12 (`Pillow`, `PyAV`, `Playwright`), `ffmpeg`, headless `Blender` (`bpy`) / `Three.js` | Script/shot-bible brain, B&W storyboards, `X/Y%` blocking maps, 3D greybox & colored-block previz, Binary Drift Checks, bounding-box paste-back, 4-layer `-14 LUFS` finishing assembly (`0` Flow credits) |
| **2. Google Flow — Images** | `flow.google.com` | `Nano Banana 2.1`, `Nano Banana Pro`, `Nano Banana 2 Lite` | 3-panel `#D9D9D9` character sheets, empty `3/4` & reverse location plates, wardrobe/SKU boards, Mask/Ink-based Start→End keyframe edits (`0` Flow video credits) |
| **3. Google Flow — Video** | `flow.google.com` (Web & App; `Frames` on Omni 1.2 & `Omni Extend` are Web-only) | `Gemini Omni 1.2 Flash` (default), `Veo 3.1 Lite` | Hero acting & English lip-sync (`Ingredients`), Start/End keyframe transitions (`Frames`), surgical `Video Edit`, `Omni Extend`, and flat-rate `720p` B-roll (`Veo 3.1 Lite`) |
| **4. Google AI Studio & Flow Music** | `aistudio.google.com` / `flowmusic.app` | `Gemini 3.8 Flash TTS`, `Gemini 3.8 Flash-Lite TTS`; `Lyria 3.5` (`lyria-3-pro-preview`, `lyria-3-clip-preview`) | Persistent cast VO/off-camera acting stems (`24 kHz` mono WAV) + BPM-locked 3-marker underscore & 4-stem exports (`Drums`, `Bass`, `Other`, `Vocals`) |

---

## 2. Google Flow Video Models, Lifecycle & Credit Math

### 2.1 Model Lifecycle Transitions (Late 2026)
- **Retired November 5, 2026:** `Veo Extend` (replaced by **`Omni Extend`** on `Omni 1.2 Flash`, Plus/Pro/Ultra Web-only).
- **Retiring December 5, 2026:** `Veo 3.1 Fast`, `Veo 3.1 Quality`, and `Omni Flash 1.1`. (Veo 3.1 preview API models in AI Studio shut down October 22, 2026.)
- **Active Supported Models (Post-Dec 5, 2026):** **`Gemini Omni 1.2 Flash`** (default flagship) and **`Veo 3.1 Lite`** (low-cost `720p` baseline).

### 2.2 Detailed Capability & Cost Matrix

| Feature / Spec | `Gemini Omni 1.2 Flash` | `Veo 3.1 Lite` |
| :--- | :--- | :--- |
| **Supported Durations** | `3–10s` (Free) · `3–15s` (Plus / Pro / Ultra) | Fixed **`4s`, `6s`, or `8s`** |
| **Resolutions** | `360p`, `720p`; upscale to `1080p` (Plus+) or `4K` (Ultra) | `720p` in Flow |
| **Modes Supported** | `Text to Video`, `Frames` (**Web-only**: `3–10s` First+Last, `3–15s` First-only Plus+), `Ingredients` (`3–15s`), `Video Edit` (`Materials`), `Omni Extend` (Plus+ Web-only) | `Text to Video`, `Frames` (`4/6/8s`, First or First+Last), `Ingredients` (**`8s` only**, ≤3 image refs; no video refs) |
| **Credit Rate (`x1` Output)** | **Standard (`1–10s`):** `1 cr/s` @ `360p` · `3 cr/s` @ `720p`<br>**Extended (`11–15s`):** **`2 cr/extra s`** @ `360p` (`15s = 20 cr`) · **`6 cr/extra s`** @ `720p` (`15s = 60 cr`) | **`10 credits/clip` flat** (`5 cr` on Ultra; `0 cr` Lower Priority queue on `$199.99` Ultra 20x / family plan managers) |
| **`Omni Extend` Cost** | `+3–10s` per turn (up to `30s` total; reads final `10s` only): `1 cr/s` @ `360p` · `3 cr/s` @ `720p` added | Not supported |
| **`Video Edit` Cost** | `1 cr/s` (`360p`) · `3 cr/s` (`720p`) up to `10s`; double rate `11–15s` | Not supported |
| **Upscale Cost** | **`1080p` (`720p` too):** **`0 cr`** for `1–10s` on Plus/Pro/Ultra (`+1 cr/extra s` for `11–15s`)<br>**`4K` (Ultra-only):** **`50 cr`** (`1–10s`), `+5 cr/extra s` (`15s = 75 cr`).<br>*Supported paths:* `360p→720p/1080p`, `720p→1080p/4K` (`360p→4K` and `1080p→4K` excluded). | No Flow upscale (`720p` native) |
| **Reference Caps** | Flow UI sweet spot: **`2–3` images** (`+ ≤1` video `≤3s`). Spec/API max: `6` images (`≤3/char` for `2` chars) + up to `3` `≤3s` videos (`1` video for `11–15s`). | Up to `3` reference images (`8s` `Ingredients` only) |
| **Aspect & Frame Rate** | `16:9` / `9:16`, `24 fps`; native single-pass audio (**English** fully evaluated) | `16:9` / `9:16`, native audio |

### 2.3 Google Flow Plan Tiers & Expiration Rules

| Tier | Price | Daily Allowance | Monthly Allowance | Top-Ups & Restrictions |
| :--- | :--- | :--- | :--- | :--- |
| **Free** | `$0` | `50 cr/day` (resets 24h after first spend; **no rollover**) | None | Max `10s` Omni clips; no `Extend`, no `1080p`/`4K` upscale, no custom Flow Tool creation; possible peak-hour video limit (`~14:00–17:00 UTC`). |
| **Google AI Plus** | `$4.99/mo` | `50 cr/day` | `+200 cr/mo` (**no rollover**) | Unlocks `11–15s` Omni, `Omni Extend`, `0 cr` `1080p` upscale (`≤10s`), Flow Tool creation. Cannot purchase extra AI credit packs. |
| **Google AI Pro** | `$19.99/mo` | `50 cr/day` | `+1,000 cr/mo` (**no rollover**) | Everything in Plus + eligible to buy Google One AI credit packs (`2,500`/`5,000`/`20,000`; packs may carry expiry; not available in Japan). |
| **Google AI Ultra** | `$99.99` / `$199.99/mo` | `50 cr/day` | `+10,000` / `+25,000 cr/mo` | `4K` video & image upscaling, `5 cr` `Veo 3.1 Lite` (`0 cr` Lower Priority on `$199.99` tier), highest `Nano Banana Pro` daily limits. |

> **Credit-Burn Trap #1 (`x2` Output Multiplier):** Flow bills **per generated video, not per prompt request**, and defaults to `x2` outputs. Always switch **`x2 → x1`** before generating unless deliberately A/B testing an acting beat. Failed generations refund credits within ~1 hour.

---

## 3. Google Flow Image Models (`Nano Banana` Family)

Image generation and upscaling inside Google Flow consume **`0` Flow video credits**, drawing instead from a **rolling 24-hour daily image quota** starting at the first request.

| Model | Underlying Engine | Resolutions | Daily Quota (Flow) | Max Refs & Strengths |
| :--- | :--- | :--- | :--- | :--- |
| **`Nano Banana 2 Lite`** | `gemini-3.1-flash-lite-image` | `1K` only | Shared w/ `2.1`: `400/day` (Free) · `1,000/day` (Plus+) | Fast (~4–5s) rough drafts; **not** tuned for multi-ref or multi-turn edits. |
| **`Nano Banana 2.1`** | `gemini-nano-banana-2.1` (released Oct 6, 2026) | `1K`, `2K`, `4K` | Shared w/ `2 Lite`: `400/day` (Free) · `1,000/day` (Plus+) | **Mask/Ink-Based Editing**, Web + Image Search grounding, Thinking (`Minimal`/`Medium`/`High`), up to `14` API refs (`4` chars + `10` objs) + video input. Default production workhorse. |
| **`Nano Banana Pro`** | `gemini-3-pro-image` | `1K`, `2K`, `4K` | `20/day` (Free) · `100/day` (Plus/Pro) · `500/day` (Ultra) | Highest multi-subject reasoning, up to `14` API refs (`5` chars + `6` objs + `3` style refs), dense typography/UI. Ration quota for master sheets & complex merges. |

- **Flow Image Upscaling:** `2K` (`200/day` all plans); `4K` (`200/day` Ultra-only).
- **Lifecycle Note:** `Nano Banana 2` (`gemini-3.1-flash-image`) deprecated Oct 6, 2026; original `Nano Banana` (`gemini-2.5-flash-image`) scheduled shutdown Mar 15, 2027.

---

## 4. Hard Flow Platform, Audio & Regional Boundaries

Every workflow in `ai-filmmaking-director` is engineered around these confirmed Flow constraints:
1. **Cannot Mix `Frames` + `Ingredients`:** Flow's UI separates them into mutually exclusive modes. To lock *both* exact composition and recurring cast/props, composite them in `Nano Banana 2.1`/`Pro` (`0` video cr) first, then pass the resulting still into **`Frames`**.
2. **`Save frame` Requirement:** Pausing a generated Flow video does not make that frame selectable in `Frames` or `Ingredients`. You must hover over the frame and click **`Save frame`** to save it to your project assets.
3. **No External `.wav` / `.mp3` Uploads:** Neither Google Flow nor the public Gemini API accepts external audio file uploads (`1s` audio refs are Enterprise Vertex AI allowlist-only).
4. **Reference Video Audio Ignored:** Audio tracks inside uploaded `Ingredients` `reference_videos` (`≤3s`) are ignored by `Omni 1.2 Flash`.
5. **No Voice Editing or Dubbing of Uploaded Videos:** Prohibited in **all regions** by Flow policy (you can edit visual/background elements or non-speech audio, never change/add spoken words on uploaded footage).
6. **Regional Edit & `@me` Blocks:** Editing **user-uploaded** videos and using **`@me`** personal avatar are unavailable in the **EEA, Switzerland, and the United Kingdom** (editing Flow-generated clips remains available globally).
7. **Extended-Clip Edit Lockout:** **`Insert`, `Remove`, and `Camera` edits cannot run on a clip that has already been extended** (`Omni Extend`). Apply all object/camera edits *before* extending, or revert via the clip's `History` panel (`Save to Project`).
8. **`Video Edit` Audio Drift & `@Voice` Drop:** Each conversational `Video Edit` turn (`3` max) re-generates audio with **`~45 ms` (`~1` frame)** drift; **`@Voice` drops out** across `Omni Extend` hops (`Extend` reads only the final `10s`).
9. **Deprecation of `<FIRST_FRAME>` / `<IMAGE_REF_N>` XML Tags:** `Omni 1.2 Flash` uses plain-English slot descriptions or `@AssetName` tokens—legacy bracketed XML reference tags degrade prompt adherence.

---

## 5. Google AI Studio — `Gemini 3.8 Flash TTS` & `Flash-Lite TTS`

Released **September 23, 2026** (with **Voice Remixing** added **November 4, 2026**):

| Attribute | `gemini-3.8-flash-tts` | `gemini-3.8-flash-lite-tts` |
| :--- | :--- | :--- |
| **Role** | Hero narration, expressive character acting, regional accents, tough `/IPA/` | Animatic timing drafts, high-volume localization, low-latency agents (~700ms vs ~1,900ms TTFB) |
| **Languages** | **130+** languages & minority dialects | **101** languages (excludes Finnish, Swedish, Thai, Lithuanian, Slovenian) |
| **Token Limits & Output** | `8,192` input / `16,384` output tokens (~10m 55s audio); **24 kHz mono 16-bit signed LE RIFF WAV** | Identical schema & WAV format |
| **API Pricing** | `$0.50 / 1M` text input · `$9.00 / 1M` audio output through Dec 31, 2026 (**`$18.00 / 1M` starting Jan 1, 2027**); AI Studio Playground free | `$0.50 / 1M` text input · `$6.00 / 1M` audio output through Dec 31, 2026 (**`$12.00 / 1M` starting Jan 1, 2027**) |

### Voice Casting, Prompting & Stability Rules
- **Free-Tier vs. Paid Tier Gate:** Free AI Studio / Speech Playground accounts use the **30 curated prebuilt voices** (`Aoede`, `Leda`, `Sulafat`, `Callirrhoe`, `Puck`, `Algenib`, `Charon`, `Fenrir`, etc.) + **2,000+ Extended Voice Library** (`GET /v1beta/voices`, ~70 surfaced in basic Playground dropdown). **`Voice Design`**, **`Voice Remixing`**, and **`store=True` persistent `voice_...` IDs** require Paid Tier 1+ (`200` stored voices max/project, `1-year` TTL; stateless `voicekey_...` expires in `7 days`).
- **30s Consented Voice Replication:** Requires `10–30s` clean casual speech + verbatim spoken `consent_audio` on the exact same mic/room; **blocked in Illinois, Texas, EEA, UK, Switzerland, and India**; emits both **SynthID** and **C2PA** credentials.
- **Migration Breaking Rules (3.1 → 3.8):**
  - `text` is read **100% verbatim** — remove speaker prefixes and stage directions (`"Speaker 1:"`, `"[laughs]"`).
  - Use **English `<angle-bracket>` vocal tags** (`<breath>`, `<heavy breath>`, `<exhales>`, `<pant>`, `<sigh>`, `<laugh>`, `<chuckle>`, `<giggle>`, `<snicker>`, `<gasp>`, `<cough>`, `<throat-clearing>`, `<groan>`, `<short pause>`, `<long pause>`, `<tsk>`), `ALL CAPS` stress, `/IPA/` pronunciation, and `|backchannel|` pipes (`flash-tts`).
  - Put **`2–5` word turn delivery cues** in **`speech_metadata.style`** (`"quiet, wry"`, `"whispering"`). **Never paste long `Audio Profile` or `Director's Notes` paragraphs** (causes voice drift!).
  - **Chunk Safety (`<250 words` / `<30s`):** Long calls exceeding `~290` words split internally and cause `0.8–2.1 dB` booth/loudness jumps; 2-speaker single-call mode risks Line-5 speaker bleed beyond `4` turns (cap at `2–4` turns or synthesize each character individually and stitch in `ffmpeg`).

---

## 6. Google Flow Music — `Lyria 3.5` (`flowmusic.app`)

- **Platform History & URL:** Formerly Riffusion → ProducerAI (acquired Feb 2026) → Google Flow Music (`flowmusic.app`, **no hyphen**) running **`Lyria 3.5`** since **July 29, 2026** (alongside Gemini API preview models `lyria-3-pro-preview` at `$0.08/req` and `lyria-3-clip-preview` at `$0.04/req`).
- **Plans & Benefits:** Free core tier + **Turntable** A/B bonus credits; Google One plans map to **Starter** (`3,000 cr/mo`, Plus), **Plus** (`10,000 cr/mo`, Pro), and **Member** (`30,000 cr/mo`, Ultra) at ~5 cr/song.
- **Capabilities Used in Filmmaking:**
  - Tracks up to **3 minutes**, up to **10 visual mood reference images**, **`Instrumental` toggle**, `Compose` layer edits, `Remix -> Replace section`, `Cover`, and **WAV/MP3/M4A + 4-stem downloads** (`Drums`, `Bass`, `Other`, `Vocals`).
  - **Known Quirks:** Generates singing vocals by default unless `Instrumental` toggle is ON + `"Instrumental only, no vocals. Leave room for narration."` is specified; interprets timestamps proportionally (often overshoots target length), adds **~1s leading and ~2s trailing near-silence**, and exports hot near `0 dBFS`.
  - **Clearance Hygiene:** Toggle **`Allow community remix` OFF** on client work; note SynthID watermarking and archive dated prompts/receipts (`Kogon v. Google` litigation regarding Lyria 3 training remains an open industry consideration).

---

## 7. Primary Sources & Documentation Index

- Google Flow Help — Models & Supported Features: `https://support.google.com/flow/answer/16352836?hl=en`
- Google Flow Help — Manage Credits & Plan Rules: `https://support.google.com/flow/answer/16526234?hl=en`
- Google Flow Help — Edit Videos & Scenebuilder (`Save frame`, `History`, `Extend`): `https://support.google.com/flow/answer/16935718?hl=en`
- Google Flow Help — Regional Availability & Upload Restrictions: `https://support.google.com/flow/answer/16353544?hl=en`
- AI Flow Matrix — Frames vs. Ingredients in Google Flow (`Omni 1.2 Flash` & `Veo 3.1 Lite`, Nov 16, 2026): `https://aiflowmatrix.com/google-flow-frames-vs-ingredients/`
- MetaCreations — Google Flow Review (`Omni Flash 1.2`, `Veo 3.1 Lite`, Dec 5 Retirements, Dec 2, 2026): `https://metacreations.com/ai-video/google-flow-review/`
- Zemith — Google Flow Pricing & Credit Math (Dec 3, 2026): `https://www.zemith.com/learn/google-flow-pricing`
- Kie.ai — Nano Banana 2.1 Mask-Based Editing Overview (Oct 6, 2026): `https://kie.ai/blog/what-is-nano-banana-2-1`
- Google AI Studio — Gemini 3.8 Flash TTS, Voice Design, Voice Remixing & Replication: `https://aistudio.google.com/docs/models/gemini-3.8-flash-tts`, `https://aistudio.google.com/docs/speech-generation`, `https://aistudio.google.com/docs/voice-remixing`
- Pexo — Gemini 3.8 Flash TTS Spec & Pricing Breakdown (Oct 6, 2026): `https://pexo.ai/blog/what-is-gemini-3-8-flash-tts-7671`
- Sonilo — Lyria 3.5 Flow Music 3-Marker Video Soundtrack Workflow (Sep 8, 2026): `https://sonilo.com/blog/guides/lyria-3-5-google-flow-music`
- Mubert — Google Flow Music Credits, Rights & Lyria 3.5 Analysis (Nov 23, 2026): `https://mubert.com/blog/google-flow-music-explained`
