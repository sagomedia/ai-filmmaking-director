# Decision Engine & Prompting Pattern Library (`ai-filmmaking-director`)

> **Strict Stack Boundary:** All workflows in this document run exclusively on the user's verified stack:
> - **Antigravity**: Script/shot-bible brain, `generate_image` (up to 3 `ImagePaths`, `0` Flow credits), `view_file` (images, video `.mp4/.mov/.webm`, audio `.wav/.mp3` up to `100 MB`), local Python (`Pillow`, `PyAV`, `Playwright`), `ffmpeg`, and `Blender` / `Three.js` greybox previz.
> - **Google Flow (`flow.google.com`)**: `Nano Banana 2.1` (default `1K–4K` + mask edits), `Nano Banana Pro` (quota-rationed complex multi-ref/text), `Nano Banana 2 Lite` (`1K` fast drafts), **`Gemini Omni 1.2 Flash`** (`3–10s` Free / `3–15s` Plus+; `360p`/`720p` → `1080p`/`4K`; `Text to Video`, `Frames`, `Ingredients`, `Video Edit`, `Omni Extend`, `@Voice` / `Characters` / `@me`), and **`Veo 3.1 Lite`** (`4/6/8s` at `720p`, `10 cr` flat / `5 cr` Ultra; `8s` only for `Ingredients`). *(Note: `Veo 3.1 Fast`, `Veo 3.1 Quality`, and `Omni 1.1` retire Dec 5, 2026; `Veo Extend` retired Nov 5, 2026.)*
> - **Google AI Studio**: **`Gemini 3.8 Flash TTS`** & **`Flash-Lite TTS`** (`Voice Design`, `Voice Remixing`, `2,000+` Extended Voice Library, `30s` Voice Replication, `24 kHz` mono WAV).
> - **Google Flow Music (`flowmusic.app`)**: **`Lyria 3.5`** (`30s–3m` music, BPM/3-marker cues, `4-stem` export).

---

## 1. Master Decision Engine

Never route a project by guesswork or prompt a complex scene straight from raw text. Evaluate every scene or shot across **6 routing axes**, walk the **Decision Tree**, and lock the **Format Profile** before generating a single paid video frame.

### 1.1 The 6 Routing Axes

| Axis | State / Tier | Routing Directive & Hard Constraint |
| :--- | :--- | :--- |
| **1. Shot Duration & Action Density** | **A. Micro-beat (`3–4s`)**<br>**B. Sweet Spot (`4–6s`)**<br>**C. Multi-Beat (`7–10s`)**<br>**D. Extended (`11–15s` or `16–30s`)** | • **`3–4s`**: Fragile hand actions (pouring, typing, unboxing), macro inserts, grid cells, fast hook cuts, peak action harvests (`2–3.5s` out of `5s`).<br>• **`4–6s`**: Single narrative/ad beat, 1 dialogue line, clean camera reveal (`~5s` gold standard).<br>• **`7–10s`**: `Omni 1.2 Flash` standard-rate ceiling (`1 cr/s` @ `360p`, `3 cr/s` @ `720p`, **`0 cr` `1080p` upscale** for subscribers). Group `2–3` same-direction shots (`Change Two Things Per Cut`) or one deliberate single-take arc.<br>• **`11–15s` / `16–30s`**: **Double per-second billing** (`2 cr/s` @ `360p`, `6 cr/s` @ `720p`) and `11–15s` `Ingredients` caps `reference_videos` at `1` clip (`≤3s`). Prefer two `6–10s` clips bridged by `Save frame` → `Frames` unless a continuous oner demands `Omni Extend` (`+3–10s` up to `30s`, reads final `10s` only, Plus+ Web-only). |
| **2. Character / Entity Count & Contrast** | **A. `0` Entities (World/Macro)**<br>**B. `1` Hero / Product**<br>**C. `2` Characters / Duo**<br>**D. `3+` Ensemble / Crowd** | • **`0`–`1` Entity**: Single `Characters` / `Ingredients` sheet or still-first `Frames`.<br>• **`2` Characters**: Run `@nyanyanrin` **Duo Contrast Matrix** (`Height`, `Silhouette`, `Color`, `Material`, `Energy`) + `frame-left` / `frame-right` lock; for close interaction/anime, fuse both into a `Nano Banana 2.1` **Start Frame** and animate via `Frames`.<br>• **`3+` Ensemble / Crowd**: Flow UI works best with **`≤2–3` active `Ingredients`** (API caps at `6` images, max `3/char` for `2` characters). Split ensembles into `1–2` hero sub-groups per shot, OR paint crowds directly into empty location plates (`"200 pastel guests, no white gowns"`), OR composite the full group in `Nano Banana Pro` (`≤14` refs, `5` chars max) and animate via `Frames`. |
| **3. Dialogue / Voice Lane** | **A. Silent / Diegetic Foley Only**<br>**B. Lane A (On-Camera English Lip-Sync)**<br>**C. Lane B (`Gemini 3.8 TTS` + `ffmpeg`)** | **Hard Flow Boundary:** Flow/public Gemini API accepts **NO external `.wav`/`.mp3` audio uploads**, ignores audio inside `Ingredients` video refs, and **blocks dubbing/editing speech in uploaded videos**. Therefore:<br>• **Lane A (`Flow @Voice`)**: Mandatory for direct on-camera English lip-sync (`Create New Voice` / `@Voice: Name` / `@me` [non-EEA/UK/CH]). `1` voice ref per generation, `≤25 words` per `10s` clip (`2.2–2.8 wps`), **drops on `Extend`**. Never prompt unconditioned (triggers generic default voice).<br>• **Lane B (`Gemini 3.8 TTS`)**: Mandatory for narration/VO, non-English speech, multi-episode vocal consistency, `3+` voices, whisper/laugh nuance, or complex pacing. Generate Flow clips with `"No dialogue, no music, room tone only"`, then place TTS over OTS, back-of-head, masked/helmeted, silhouette, wide, or macro inserts via `ffmpeg` J/L-cuts. |
| **4. Camera & Physics Complexity** | **A. Locked Static (`Static`)**<br>**B. Simple Single Move**<br>**C. Precision Trajectory / Match Cut**<br>**D. Multi-Zone / Stunts / 3D Blocking** | • **Locked Static**: Prompt `"Static, locked-off tripod, no zoom, no pan"`. Route static landscapes/establishing shots to `ffmpeg zoompan` (`0 cr`), `Veo 3.1 Lite` (`10 cr`), or `Omni` `Frames`.<br>• **Simple Single Move**: `1` camera move (`2–3` modifiers max: `Shot Size + Lens + Move`).<br>• **Precision Trajectory / Match Cut**: Use **Mechanism `#3` (`Frames` Start + End)** (`3–10s`), creating the End Frame by editing the Start Frame.<br>• **Multi-Zone / Stunts / Dynamic Vehicles**: Use **Mechanism `#4` (Previz Lock)** — Antigravity `Blender`/`Three.js` greybox + red-sphere proxies, or slowed `0.7x` phone/mannequin previz. |
| **5. Continuity Strictness** | **A. Mood / Anthology**<br>**B. Shot-to-Shot Narrative / Brand**<br>**C. Pixel-Locked Time-Lapse / Multi-Angle** | • **Mood**: `Veo 3.1 Lite` or single-frame `Omni`.<br>• **Narrative / Brand**: Empty location plates (`1 plate = 1 camera direction`), `3`-panel character/product sheets (`1` face panel), **state-variant sheet edits** whenever clothes/damage/wetness change, and `view_file` **Binary Drift Check** before upscaling.<br>• **Pixel-Locked / Multi-Angle**: `Nano Banana 2.1` mask-based edits from Master (`≤1–2 px` Pillow blend check), `6`-panel `4`-wall room sheets, and `Video Edit` (`≤15s`) for single-take angle/relight passes (note: `Insert`/`Remove`/`Camera` blocked after `Extend`, and uploaded-video edit blocked in EEA/UK/CH). |
| **6. Credit & Quota Budget** | **Tier 0 (`0` Flow cr)**<br>**Tier 1 (Low / Free `50/day`)**<br>**Tier 2 (Pro/Plus Standard)**<br>**Tier 3 (Ultra Hero)** | • **Tier 0 (`0 cr`)**: Antigravity `generate_image` (ideation, storyboards, turnarounds, `≤3` refs), `Three.js`/`Blender` previz, `ffmpeg` `zoompan`, `18°` Dutch tilt, audio mix, kinetic text, and `Flow Agent` brainstorming.<br>• **Tier 1 (Free `Nano Banana` quota + `360p x1` / `Veo Lite`)**: `Nano Banana 2.1/2 Lite` (`400–1,000/day`, `0` video cr), `Omni 1.2 Flash` `360p x1` (`1 cr/s`), `Veo 3.1 Lite` (`10 cr` flat at `720p` for `4/6/8s` B-roll).<br>• **Tier 2 (Subscribers)**: Draft `360p x1` → upscale `≤10s` winners to `1080p` (`0 cr`!) or run `720p x1` (`3 cr/s`) on hero faces.<br>• **Tier 3 (Ultra)**: Reserve `Nano Banana Pro` (`100–500/day`) for multi-ref/typography anchors and `4K` upscale (`50 cr` `≤10s`) strictly for final locked master cuts. |

---

### 1.2 Master Decision Tree & Routing Lookup

Walk these 6 sequential gates for every new scene before writing prompts:

```text
START: Define Scene Runtime, Format, Cast, Voice & Blocking
  │
  ├─ GATE 1 [Zero-Credit Code Check]: Can Antigravity execute this shot without AI video?
  │    ├─ Pure still establishing push-in, 18° Dutch tilt, kinetic text, UI/phone screen, or 3D rigid product spin?
  │    │    └─ YES ─▶ Antigravity (`generate_image` / `Three.js` / `Pillow` / `ffmpeg`) [0 Flow credits]
  │    └─ NO ─▶ Proceed to Gate 2
  │
  ├─ GATE 2 [Spatial & Physics Complexity]: Does the shot cross rooms, orbit 90–180°, run fight choreography,
  │                                        drive leaning vehicles, or match exact 3D camera timing?
  │    ├─ YES ─▶ Route to MECHANISM #4 (Previz Lock: Antigravity Blender/Three.js or 0.7x Phone Mannequin)
  │    │           └─ Render Start/End stills (`Nano Banana` -> `Frames`) OR ≤3s `Ingredients` / ≤15s `Video Edit`
  │    └─ NO ─▶ Proceed to Gate 3
  │
  ├─ GATE 3 [Transition, Match Cut, or Exact Pose Endpoint]: Must the shot morph/match-cut/bridge two exact states
  │                                                          OR preserve a multi-char frame built in stills?
  │    ├─ YES ─▶ Route to MECHANISM #3 (`Frames`: Start or Start+End, 3–10s)
  │    │           └─ Build Start in `Nano Banana 2.1`/`Pro` -> Mask-edit End from Start -> Animate in `Frames`
  │    └─ NO ─▶ Proceed to Gate 4
  │
  ├─ GATE 4 [Scale, Multi-Panel, Outfit Dressing, or Grid Collage]: Is this a garment build, multi-angle SKU board,
  │                                                                cast sheet, or multi-cell music-video grid?
  │    ├─ YES ─▶ Route to MECHANISM #5 (Contact-Sheet, `#D9D9D9` Wardrobe Board & `%` Grid Collage)
  │    └─ NO ─▶ Proceed to Gate 5
  │
  ├─ GATE 5 [Voice & Audio Architecture]: Does anyone speak, narrate, sing, or act on/off camera?
  │    ├─ Apply MECHANISM #6 (Two-Lane Voice-First):
  │    │    ├─ Direct-to-lens English lip-sync (`≤25w` / `≤10s`)? ─▶ Lane A (Flow `@Voice` / `Create New Voice`)
  │    │    └─ Narration, non-English, >2 speakers, long lines, or tight emotion? ─▶ Lane B (`Gemini 3.8 TTS` + silent OTS/B-roll)
  │    │    └─ Music required? ─▶ `"NO MUSIC"` in Flow prompt; generate `Lyria 3.5` 3-marker track / 4 stems separately
  │    └─ Proceed to Gate 6
  │
  └─ GATE 6 [Scene Generation & Continuity Mode]:
       ├─ Multi-beat scripted performance (`1–2` chars, live blocking, sitcom/comedy, same-room cuts)?
       │    └─ Route to MECHANISM #1 (Kaye-Style 8-Slot Multi-Beat via `Ingredients` + `Save frame` / `Extend` seams)
       ├─ Multi-shot film requiring strict face/wardrobe/room lock across 5–50 cuts, iPhone realism, or 20 angles?
       │    └─ Route to MECHANISM #2 (Single-Job Ref + Multi-Shot Continuity + Binary Drift Check)
       ├─ Simple atmospheric B-roll, static landscape, or single `8s` mood shot (`720p`, no editing needed)?
       │    └─ Route to `Veo 3.1 Lite` (`10 cr` flat, `4/6/8s`, or `8s` `Ingredients`)
       └─ Iterating a generated take (swap prop/wall/light/aspect without losing good motion)?
            └─ Route to MECHANISM #7 (Circular `360p x1` Draft -> Surgical `Video Edit` -> `1080p`/`4K` Upscale)
```

| Shot Challenge / Goal | Primary Mechanism | Secondary Pair | Flow Model & Mode | Typical Credit Tier |
| :--- | :--- | :--- | :--- | :--- |
| Scripted 2-character comedy/sitcom scene with props & physical gags | **`#1`** Multi-Beat Scripted Scene | `#2`, `#6` | `Omni 1.2 Flash` (`Ingredients` ≤10s + seams) | `360p x1` (`1 cr/s`) → `1080p` (`0 cr`) |
| Keep 1 human/animal/product identical across 10–30 diverse shots | **`#2`** Single-Job Ref + Continuity | `#5`, `#7` | `Nano Banana 2.1/Pro` → `Omni` (`Frames` / `Ingredients`) | `0 cr` stills → `1–3 cr/s` video |
| Dinner-plate match cut, hidden occluder wipe, tripod city teleport | **`#3`** First→Last Keyframes & Match Cuts | `#2` | `Nano Banana 2.1` → `Omni` **`Frames`** (`3–6s`) | `3–6 cr` draft → `0 cr` `1080p` |
| Complex FPV chase, multi-room oner, fight choreography, leaning bike | **`#4`** Previz Lock (3D / Phone Ref) | `#3`, `#7` | Antigravity Blender/3js → `Frames` or `Video Edit` | `0 cr` previz → `1–3 cr/s` restyle |
| Dress character in 80s wardrobe, multi-angle SKU board, 25-cell MV grid | **`#5`** Contact-Sheet / Grid / Wardrobe Board | `#6`, `#7` | `generate_image` / `Nano Banana 2.1` → `Omni` (`360p`) | `0 cr` layout/boards → `3 cr/cell` |
| Unique non-robotic cast voices, J/L-cut VO, BPM-locked stem score | **`#6`** Two-Lane Voice-First + `Lyria 3.5` | `#1`, `#2` | Flow `@Voice` (Lane A) / `Gemini 3.8 TTS` (Lane B) | `$0` AI Studio / Flow Music credits |
| Fix sky, wall, label, aspect ratio, or relight an approved motion clip | **`#7`** Circular Draft → `Video Edit` → Upscale | `#2` | `Omni 1.2 Flash` **`Video Edit`** (non-extended only) | `1 cr/s` (`360p`) or `3 cr/s` (`720p`) |
| Simple establishing shot, slow landscape, no complex ref/edit needed | Direct Baseline | `#6` | `Veo 3.1 Lite` (`4/6/8s`, `720p`) or `ffmpeg zoompan` | `10 cr` flat (`5 cr` Ultra) / `0 cr` |

---

### 1.3 Format Profiles (6 Production Archetypes)

| Format Profile | Aspect, Runtime & Rhythm | Primary Mechanisms | Visual, Optics & Framing Rules | Audio & Voice Architecture | #1 Failure Trap & Guardrail |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. UGC / Talking-Head** | `9:16` (`4:5` / `1:1` safe-zone center: clear top `14%`, bottom `35%`, sides `6%`). `15–45s`; cuts every `2–4s`; `90%` B-roll/demo / `10%` talking head. | `#2`, `#6`, `#7` | `@parametricparrot1529` **iPhone realism**: prompt `"raw, believable iPhone photo/clip, auto exposure, overcast window side light, boring room"`; ban `"cinematic, DSLR, 8K, portrait mode"`. Frame as **`"phone propped on kitchen island"`** (never `"selfie"`, which mirrors labels). Hold large rigid props (`bottle/jar`), not tiny foil pouches. | **Lane A** (`Flow @Voice` / `@me`) for `≤3s` hook & direct proof (`~2.5 wps`, `<12w` hook); **Lane B** (`Gemini 3.8 TTS`, casual conversational voice design + `<chuckle>`, `<short pause>`) over `90%` B-roll/demo cuts. Music quiet or absent for raw authenticity. | **Over-polished AI gloss + fake testimonial compliance:** Add anti-beautification lock + pores/stray hairs; never frame synthetic avatars as real personal medical/skin testimonials; always disclose AIGC. |
| **2. Product Commercial** | `16:9` hero or `9:16` social (`9:16` blurred sandwich optional). `15–60s`; `1.5–3s` high-energy cuts or `4–6s` luxury reveals (`~5s` per shot). | `#4`, `#5`, `#3`, `#6`, `#7` | Generate `16:9` multi-view **Product Reference Board** (`Nano Banana Pro`/`2.1`) audited 1:1 against real SKU photo. Use `Three.js` / `Blender` (`0` video cr) for clean hard-surface spins, exploded optics, and orbital previz. Use `50mm` hero tabletop + `100mm` macro textures + clean rim light. | **VO-first (`Gemini 3.8 TTS` Lane B)** + crisp macro SFX (`fizz, snap, pour` conformed within `1` frame of cuts) + **`Lyria 3.5` 3-marker bed** (`Wake up -> Lift -> Clean stop`, `"Leave room for narration."`, `-15` to `-20 dB` under VO). | **Logo/label warping & hand grip drift:** Never let text-to-video invent packaging. Lock SKU on still Start Frame (`Nano Banana Pro`), keep fingers off labels, use `90°` back-and-forth swing instead of `360°` spin, repair garbled UI on extracted frame + Pillow paste-back. |
| **3. Narrative / K-Drama / Sitcom** | `16:9` cinema or `9:16` vertical drama. Sitcom: `30–78s` (split into `6–10s` beats). K-Drama: `0–3s` *in medias res* hook + `8x` rewind cold open (`shion`). | `#1`, `#2`, `#3`, `#6` | Empty `3/4` location plates with **LEFT/RIGHT room map**; **`1` plate = `1` camera direction** (separate reverse-angle plate for OTS!). `35mm/50mm/85mm` prime progression; **`Change Two Things Per Cut`**; `180°` screen-side lock (`frame-left` / `frame-right`); state-variant sheets for rain/paint/tears. | Sitcom: **Lane A** `@Voice` + dry room tone + `[LAUGH TRACK]` only on marked jokes + outro sting (`NO MUSIC` inside clips). Drama: hybrid **Lane A** CUs + **Lane B** `Gemini 3.8 TTS` OTS/thoughts + `Lyria 3.5` stems (`6/8` vs `4/4` time sig) + `0.5–1.5s` J/L-cuts. | **Room-flip / dry-hair reset / dead listener:** Never shoot reverse angles off a front plate; edit master sheet for persistent wetness/damage; animate silent listener (`blinks 2–3s`, swallows, half-glances). |
| **4. Stylized / Anime / Wes Anderson** | `16:9` (or **`4:3` box centered in `16:9`** per `@ashokreddy`). `3–8s` shots; `2s` (`12fps`) character motion vs smooth `1s` camera (`tudormorari`). | `#2`, `#5`, `#3`, `#4` | **Strict Material/Medium Fence:** Tie palette hexes (`60:30:10`) directly to nouns; ban `"photoreal, 3D, volumetric, depth of field"` on 2D cel; lock rigid cut-outs (`never bends`); run `@nyanyanrin` **Duo Contrast Matrix** + fuse two-shots in `Nano Banana 2.1` first; close fists (`never open flat`). Add VFX glows/grain in post. | **Voice-first animatic (`madebytade`)**: build `Gemini 3.8 TTS` WAVs (including Japanese/non-English) *first* to lock shot durations in `ffmpeg`; deliver via **Lane B** (`OTS`, shadowed jaws, eye ECUs, inserts, silent telepathy) + motif SFX (`sword click`) + silence before impacts. | **Style drift to 3D CGI / character twin-bleed / flickering glows:** Paste verbatim Style Lock header across every prompt, enforce Contrast Matrix + `Nano Banana` start-frame fusion, and composite all magic glows/film grain in `ffmpeg` post. |
| **5. Faceless / Explainer** | `16:9` (`8–10 min` YouTube mid-roll sweet spot, `~100 x 5s` clips) or `9:16` (`30s` Shorts, `1-to-4` repurpose). Problem visible by `0:10`. | `#5`, `#2`, `#6`, `#7` | `@sanjii` high-contrast `2D` character on realistic `3D` empty plates; `@adilinthewildtempo` **X/Y% overhead diagrams** + scale/physics arrows; keep **all labels/charts/captions OUT of Flow** and render crisp SVG/HTML/Three.js graphics in Antigravity (`x 8–88%`, `labels y 12–60%`, `captions y 68–78%`, lead VO by `3` frames). | **1 locked Narrator Voice forever (`Gemini 3.8 Flash TTS`)** (`120–150 wpm` / `2.0–2.5 wps`, chunks `<250w` to avoid ~290w booth jumps) + single isolated Foley SFX cues + steady `Lyria 3.5` `"Instrumental only, no bridge drop, leave room for narration"` ducked `-18 dB`. | **Credit burnout on 100 clips & unreadable AI text:** Enforce **Chapter 1 Gate** before batching Chapters `2–N`; use `Veo 3.1 Lite` (`10 cr`) or `360p` (`5 cr/5s`) + `ffmpeg zoompan` (`0 cr`) for establishing frames; render 100% of labels/captions in code. |
| **6. Music Video / Grid Collage** | `16:9` (`25fps` or `24fps` Beat Grid) or `9:16` (`2.5–4s` bar cuts). `15s`–`3m` locked to song structure. | `#5`, `#3`, `#6`, `#4` | **Layout Card first (`0 cr`)**: asymmetric `%` margins (`top 11.5%, bottom 8.3%, left 3.7%, right 2.7%, ~2.3% gaps`), verify with colored-block MP4 (`view_file`), generate **25 distinct cyclorama poses**, animate static (`"Camera does not move"`) at **`360p`** (`640x360` exceeds micro-cell pixels!), upscale only full-frame opener/finale. | **Song-first lock (`Lyria 3.5` at `flowmusic.app`)**: finalize BPM/structure *before* video (`Extend`/`Replace` music first!), export **4 stems**, isolate **lead-vocal stem** so lip-sync runs ONLY on ~8 tight ECU face cells (`CRITICAL — ONE MOUTH ONLY` `adrenal36`); use `ffmpeg setpts` / beat cuts for rap/vocal cadence. | **Nauseating moving grids & lip-flapping during drum fills:** Enforce `"Camera does not move"` inside multi-cell grids; mute/strip non-lead backing vocals from lip-sync targets; never stretch video across bars to fix off-BPM music—re-time audio or cut on bar boundaries. |

---

## 2. Deep Blueprints for Mechanisms `#1`–`#7`

### Mechanism `#1`: Kaye-Style Multi-Beat Scripted Scene (`Ingredients` + `Extend` / Cut Seams)

#### Lineage & Core Idea
Originating from `@kaye_creatives` (*Kaye & Bob 1–3*, *Dream prompts*, *GTA Meme*, *Styling iPhone colors*) and refined for multi-shot pacing by `@dyyhoangaiker` (*PLUS ONE*, *Lakeside Wedding*), `@lori_creatives` (*The Last Ring*), and `@shion_movie_creator`: AI video models fail when prose invents geometry, identity, and physics simultaneously. Instead, lock canonical sheets and empty `LEFT`/`RIGHT` spatial plates first, isolate references with strict **extraction firewalls**, and drive short timecoded beats (`0:00–0:03`, `0:03–0:06`) using physical cause-and-effect rather than vague adjectives.

#### Trigger Conditions
- **Use When:** Directing `1–2` recurring characters (or human + realistic animal/prop) through `2–4` comedic, dramatic, or dialogue beats inside an anchored room or street (`Kaye & Bob` sitcoms, *GTA* single-takes, *Lakeside* micro-scenes).
- **Avoid When:**
  - Scene requires `>3` simultaneous characters in one shot (split into pairwise `Ingredients` or use `Nano Banana Pro` + Mechanism `#3` `Frames`).
  - Camera crosses a `180°` reverse/OTS angle (requires a separate reverse-angle plate + separate `Frames` clip in Mechanism `#2`/`#3`).
  - Choreography demands exact 3D camera trajectories, leaning vehicles, or complex grappling (route to Mechanism `#4` Previz Lock).

#### Exact Antigravity + Google Stack Execution Steps
1. **Asset Lock (`0` Video Credits):**
   - Generate human character sheets in `Antigravity generate_image` (`≤3` refs) or `Nano Banana 2.1`/`Pro`: use **Kaye Variant A (Headless Full-Body Front + Tight Frontal ECU + Tight 90° Profile)** on `#D9D9D9` or pure white so tiny full-body heads never distort facial identity. *(If Flow safety/anatomy quirks blank out an oval head, crop strictly at the collarbones `"HEADLESS FRAMING — cropped at neckline"` and add `"put the face from the right portrait on top of this costume"`.)*
   - Generate separate pure-white studio plates for non-human creatures (`"Real cat anatomy, four legs, sitting on haunches, NOT anthropomorphic, no human arms/fingers"`, comparative scale `"top of head below her knee"`) and standalone hero props (`easel`, `mug`, `"silhouette reference only"`).
   - Generate **Empty Spatial Location Plates** (`"No people, no cat"`) declaring explicit `LEFT` / `RIGHT` architectural anchors, practical lamps, and secondary off-screen light spills (`"cold blue monitor glow spilling from the kitchen archway on the LEFT"`). For day/night pairs, edit the night plate in `Nano Banana 2.1` instead of generating from scratch.
2. **Slot Compression & Voice Binding in Google Flow:**
   - Flow `Omni 1.2 Flash` `Ingredients` works cleanest with **`≤2–3` active image ingredients** (`1` triptych character sheet + `1` empty location plate + `1` optional prop/creature sheet — hard API cap `6` images, max `3/char` for `2` chars).
   - For on-camera English speakers, create a persistent **Flow Custom Voice (`Create New Voice` → `@Voice: Name`)** and bind it to a Flow **Character Card** before generating (`0` credits).
3. **Chunked Multi-Beat Generation (`6–10s` Sweet Spot):**
   - Never cram a `30s` `6`-beat script into one generation (`Omni` bills `2x/sec` past `10s`, caps at `15s`, and loses late beats). Split into **`6–10s` scene chunks** (grouping `2–3` same-direction beats max using `@dyyhoangaiker`'s **`Change Two Things Per Cut`** rule).
   - Bridge continuous takes at natural physical seams (`doorway turn`, `prop set-down`): click **`Save frame`** on the ending frame of Clip 1 and feed it into Clip 2 (`Frames` or `Ingredients`), OR use **`Omni Extend`** (`+3–10s`, Plus+ Web-only) — remembering `Extend` reads only the **last `10s`** and **drops `@Voice` conditioning** (so restate off-screen geography/wardrobe and keep spoken on-camera dialogue on the base clip or hand off to Mechanism `#6` Lane B!).
4. **Draft, Inspect, Stitch:**
   - Draft at **`360p x1`** (`1 cr/s`), inspect via `view_file` (or `2 fps` contact sheet), upscale `≤10s` winners to **`1080p` (`0 cr` subscribers)**, and join seams + layer `Lyria 3.5` / `Gemini 3.8 TTS` in Antigravity `ffmpeg`.

#### Prompt Blueprint / Formula (Kaye 8-Slot Architecture, Flow-Ready)
```text
[1. FORMAT / OPTICS / LIGHTING / TIME]
16:9, 8 seconds, single continuous take (or 2 same-side cuts with Change Two Things Per Cut), 35mm cinema lens, warm tungsten interior practicals with cool blue monitor spill from kitchen archway on frame-left. All spoken dialogue in English.

[2. INPUTS / CHARACTERS — STRICT REFERENCE FIREWALLS]
@Character_Hero (sheet): Use ONLY her face, wavy dark hair, proportions, and oversized cream knit sweater + full-length trousers (hem below hips, ankles covered); IGNORE the sheet layout, panels, plain backdrop, and flat studio light. Relight her to this room's warm tungsten key from frame-right and cool archway rim on frame-left.
@Creature_Bob (cat sheet): Real grey-blue Scottish Fold cat, four legs, sitting on haunches, about 30 cm tall at shoulder (head below her knee). NOT anthropomorphic, no human arms, no human fingers.
@Loc_Kitchen: Empty room plate (same layout and furniture).

[3. PROPS / COUNTS / PHYSICAL CAUSE-AND-EFFECT]
Count of people: exactly 1. Count of cats: exactly 1. One ceramic matcha mug with condensation on the center counter; mug never teleports or duplicates. Cloud/cloth/weight physics respond realistically.

[4. SET / SCREEN GEOGRAPHY & 180° AXIS]
Hero stands frame-left facing frame-right toward the counter; cat sits frame-right on a wooden stool facing frame-left. Heavy wooden front door stays on frame-right; archway to living room stays frame-left.

[5. TIME-CODED BEAT CHOREOGRAPHY — FRAME-0 ALREADY MOVING]
0.0–3.0s — MEDIUM TWO-SHOT, static 35mm: Hero is ALREADY sliding the matcha mug forward across the counter; her gaze stays on the cat, never at the lens. Hero says sharply: I told you, no espresso after noon.
3.0–6.0s — CLOSE-UP, slow physical dolly-in (not zoom) on cat: Ears flatten back slightly; cat taps the mug once with a real furry front paw (no gripping fingers). @Voice: Bob says in a dry, unbothered Oxford tone: It is called culture, Janet.
6.0–8.0s — MEDIUM TWO-SHOT, locked-off: Hero's jaw drops briefly, she blinks twice and exhales through her nose, hand resting flat on counter. End state: both hold position.

[6. LOOK / GRADE / CAMERA BEHAVIOR]
Natural unretouched skin with visible pores and stray hairs; selective specular shine only where tungsten key hits. Real fabric creases; warm muted palette with terracotta mug as main accent.

[7. AUDIO / SOUND]
Diegetic room tone, ceramic mug sliding on oak, quiet HVAC hum, ambient room tone ducks cleanly under dialogue. NO MUSIC AT ALL, no score, no background track.

[8. CONCISE CONSTRAINTS / ANTI-SLOP LOCKS]
No looking into the camera lens, no extra people or duplicate cats, no anthropomorphic cat hands, no floating props, no on-screen text or subtitles, no glossy AI skin, no jump cuts.
```
*Special Firewalls When Needed:*
- **Silhouette-Only Extraction (`@kaye_creatives` *Dream prompts*):** `"@SilhouetteRef is a SILHOUETTE REFERENCE ONLY. Take ONE THING from it — the outer OUTLINE traced in drifting cumulus cloud. Take NOTHING ELSE: no skin, no pores, no fur, no solid surface. Discard the reference."`
- **Layout-Only Prop Override (*Styling iPhone colors*):** `"@SwatchRef is an example of shape and layout ONLY — its colors are completely ignored and replaced by [matte sage green]."`
- **Proportional Screen-Time Rule (`@dyyhoangaiker`):** Keep setup word count shorter than climax word count and write explicit phase locks (`"Setup ends by 0:03; reaction fills 0:03–0:08"`).

#### Credit & Failure Guardrails
- **Never re-run the same `720p` `x2` prompt twice:** Switch `x2 -> x1` and draft at `360p` (`8 cr` for `8s`, `10 cr` for `10s`).
- **Avoid `11–15s` traps:** `15s` @ `720p` costs `60 cr` vs `48 cr` for two `8s` `720p` clips (or `16 cr` total at `360p` + `0 cr` `1080p` upscale!).
- **Words Lose to Images:** If a character gets splashed with paint or soaked in rain mid-scene, edit the character sheet in `Nano Banana 2.1` into a **state-variant sheet** before shooting the next cut (`text` alone snaps back dry).

---

### Mechanism `#2`: Single-Job Reference + Multi-Shot Continuity System ("One Face, 20 Shots")

#### Lineage & Core Idea
Synthesizes `@mikesoops` (*One Face, 20 Shots* Binary Drift Check), `@alpius` (*MAGI-2 Without the Morph* Entity Ledger), `@code-oneshot` (Single-Job Reference Firewall), `@shion_movie_creator` (Split-Second Tables, Reverse-Angle Plates, `Change Two Things Per Cut`), `@nyanyanrin` (Duo Contrast Matrix), `@adilinthewildtempo` (`X/Y%` Overhead Blocking & `Rule 0`), `@learnwithkayo` (20-Angle Tripod Capture & 6-Panel Room Sheet), `@abbaskhaskhaili` (50-Year Pixel-Locked Era Edits), and `@parametricparrot1529` (10-Step iPhone Anti-Gloss). Every image/video asset owns **one explicit job**—and nothing moves to `1080p` until it passes automated local drift verification.

#### Trigger Conditions
- **Use When:** Building a `5–100` shot short film, multi-episode series, branded UGC campaign, multi-angle coverage from one performance, or locked-camera time-lapse where **zero identity/room/geography drift** is mandatory.
- **Avoid When:** Making a single abstract `4–8s` mood loop where exact continuity across cuts doesn't exist (use `Veo 3.1 Lite` directly).

#### Exact Antigravity + Google Stack Execution Steps
1. **Build the Pre-Prompt Entity Ledger (Antigravity, `0` Credits):**
   - Tabulate every recurring character, vehicle, and prop with: `(a)` its single canonical image path, `(b)` **one verbatim fixed phrase** repeated word-for-word everywhere (never alternate `"the detective"` / `"the man"` / `"he"`, which spawns extra people!), `(c)` **Exact Counts** (`"Count of people: 2"`), `(d)` **Risk-Part Locks** for visually similar neighbors (e.g., steel barrel vs curved ivory tusks), `(e)` **Side Map** explicitly accounting for front-vs-rear horizontal flips (`character's own left = image-right in front view, image-left in rear view`), and `(f)` Duo Contrast Matrix (`Height | Silhouette | Primary Hex | Accent Hex | Material | Energy`).
2. **Generate Modular Reference Assets (`generate_image` `0 cr` → `Nano Banana 2.1`/`Pro`):**
   - **Human Sheet (`16:9` on `#D9D9D9` mid-grey):** Choose either **3-Panel** (Left = front full body headless/neck-down, Center = 180° back full body with vertical meter ruler, Right = `2x` chest-up portrait with resting muscle-described face; **only 1 face panel!**) OR `@learnwithkayo`'s **8-View Sheet** when shooting top-down/worm's-eye/shoe angles (front, profile, back, front CU, profile CU, **top-down shoulders**, **worm's-eye chin**, **shoe/hem CU** — and **delete the word `"hair"`** if wearing a hat!).
   - **iPhone Realism Lock (`@parametricparrot1529`):** For UGC/candid portraits, open with `"Create one raw, believable iPhone photo"`, add police-sketch facial traits + `"Do not beautify, rejuvenate, slim, symmetrize or reshape her face"`, specify `"Another person takes the photo on a phone. This is not a selfie"` (or `"phone propped on kitchen island"` per `@alpius`), use overcast side-window light in a boring room, and ban `"photorealistic, cinematic, 8K, portrait mode"`.
   - **Location Geography (`1` Plate = `1` Camera Direction):**
     - For interiors with reverse/OTS cuts (`@shion_movie_creator`): generate **separate empty plates for Front Wall and Reverse Wall** (keep signs blank pale rectangles for `ffmpeg` overlay).
     - For `20`-angle coverage (`@learnwithkayo`): generate a **6-Panel `16:9` Room Sheet** (Front, Left, Back, Right walls + Top-Down Floor Plan + Window Light wall).
     - For crowded/tabletop scenes (`@adilinthewildtempo`): draw a **flat 2D schematic `X/Y%` overhead blocking map** (`top X 44–58, Y 11–40`, colored outlines, zero shading) in Antigravity Python/Pillow first.
     - For `50`-year locked-camera films (`@abbaskhaskhaili`): pick straight-on eye-level landscape (`~45%` horizon) → edit every season from the master in `Nano Banana 2.1` **EXCEPT** run a **sky-only mask pass** per season (prevents frozen clouds) and **chain eras forward** after any building collapse (prevents resurrected barns). Verify `≤1–2 px` lock via Pillow `Image.blend(master, state, 0.5)` + `view_file`!
3. **Compose Still Start Frames (`Nano Banana 2.1` / `generate_image`) Before Video:**
   - Because Flow UI cannot combine `Frames` and `Ingredients` simultaneously, fuse `[Character Sheet(s) + Location Plate + Overhead X/Y% Map]` into an approved **Start Frame still** (`Nano Banana 2.1`) before animating in `Omni 1.2 Flash` `Frames` (`3–10s`, `360p x1`). Keep `1` clear air gap between duo characters.
   - For `@learnwithkayo`'s `20` Angles from 1 tripod take: slice the phone take locally in `ffmpeg` (`4s` for `Video Edit`, `3s` for `Ingredients` or EEA/UK/CH fallback; **keep original phone audio local**!), execute **`#10` Dutch angle (`rotate=18° + scale 160%`)** and **`#15` tight full-body crop** in `ffmpeg` (`0 cr`!), and **flip the window-light side (`frame-left` → `frame-right`)** on all behind/OTS/POV prompts.
4. **Mandatory `view_file` Binary Drift Check (Before Upscaling):**
   - Run Antigravity `ffmpeg`/`Pillow` to build **one composite image**: `[Canonical Character Sheet on Top]` + `[6 evenly spaced frames from the 360p draft underneath]`. Inspect via `view_file`: **if the face, side-map accessory, or room geography drifted, reject the take immediately regardless of how good the motion is.**

#### Prompt Blueprint / Formula
- **A. Single-Job Reference Firewall + Emotion Table + Split-Second Shot (`Omni 1.2 Flash`):**
```text
REFERENCE ASSIGNMENTS (Single-Job Firewalls):
- Image 1 (Start Frame / Shot Composition): Follow exact camera height, lens, screen-left/right placement, and light direction.
- Image 2 (@Char_A Sheet): Take ONLY face, hair, and outfit; ignore sheet grid and grey backdrop.
- Image 3 (@Loc_Reverse): Opposite wall behind Character B ONLY; no extra people.

GEOGRAPHY & ENTITY LEDGER:
- Count of people: exactly 2. [Char_A verbatim phrase] sits frame-left facing frame-right (light hits frame-left cheek); [Char_B verbatim phrase] stands 1.8m away at frame-right facing frame-left. 180-degree axis locked.

SPLIT-SECOND ACTION & PHYSIOLOGY (No Emotion Labels):
0.0–1.5s — MEDIUM CLOSE-UP (85mm), slow dolly-in (foreground edge slides past, not a zoom): [Char_A verbatim phrase] watches [Char_B]'s hands, not their face; swallows once, inner brows lift slightly, eyes stay dry and never look into the lens.
1.5–4.0s — Silent listening beat while [Char_B] speaks off-screen (Lane B): [Char_A] blinks at 2.1s, shoulders settle 2 cm downward, jaw tightens subtly ("subtle, restrained, no mugging").
Audio: Quiet office room tone and chair leather creak; no dialogue, no music.
Constraints: Single continuous shot, no cuts, no morphing, no AI skin smoothing, no readable wall text.
```
- **B. `20`-Angle Re-Shoot Skeleton (`@learnwithkayo` via Flow `Video Edit`):**
```text
Re-shoot this exact clip as [ANGLE, e.g., PURE PROFILE from 1.5m away, eye-level, subject facing frame-right].
Keep everything in the video the same frame-for-frame (gestures, posture, timing). Keep the face and outfit strictly identical to Image 1 (Character Sheet); match the room walls strictly to Image 2 (6-Panel Room Sheet).
Behind the subject is the [NAMED WALL, e.g., bookshelf wall]; window light enters from [frame-left / FLIPPED to frame-right for rear/OTS shots].
CAMERA: completely static, locked off from first frame to last, no pan, no zoom, no tilt. Head stays in pure profile with eyes fixed straight ahead (never turning toward lens).
Audio: silence, no music, no invented speech.
```

#### Credit & Failure Guardrails
- **Reject on Drift Rule (`@mikesoops`):** Never fall in love with cool motion on a drifted face—reject immediately after the Binary Drift Check before spending `1080p`/`4K` credits.
- **Keep `Camera` Static During `Video Edit` Reshoots (`@learnwithkayo`, `@abbaskhaskhaili`):** On `Abbas`-style time-lapses, hold `90%` of clips `100%` static and spend **one single `Omni Extend`** camera move on the climax shot.
- **2-Run / Still-First Pivot:** If `Ingredients` drifts character faces twice at `360p`, stop re-rolling video—fuse the exact frame in `Nano Banana 2.1` (`0` video cr) and run `Frames`.

---

### Mechanism `#3`: First-Frame → Last-Frame Keyframe Interpolation & Match/Hidden-Cut Transitions (`Frames`)

#### Lineage & Core Idea
Built on Google Flow's **`Frames` (`First`, or `First and Last`)** engine and battle-tested by `@gerydt` (*The Steering Wheel Was a Dinner Plate*), `@stejalov` (*How I Hid the Cuts in Jingle Brawls*), `@jwibel` (*Survival-Budget Crazy Transitions*), `@nnikiw` (*Bullet-Time Splash*), and `@sega_cut` (*In-Frame Portal Transitions*). Instead of hoping a text prompt lands on an exact pose, grip, or impossible location swap, **lock both endpoints in still space first** (building the End Frame by mask-editing the Start Frame!) so the video model acts purely as a physical motion bridge across `3–6s` (`10s` max).

#### Trigger Conditions
- **Use When:** Executing geometric match cuts (steering wheel → dinner plate), hidden occluder/portal transitions, bullet-time frozen liquid/impact orbits, start-to-end camera teleports (`Whip Pan`, `Crash Zoom`, `Dolly Zoom`), `Camera #` past/present flashback bridges (`@madebytade`), or seamless loops (`Start == End`).
- **Avoid When:**
  - Start and End frames differ radically in camera axis, scale, or geometry without an intermediate occluder/blur bridge (causes `@madebytade`'s dreaded **morph cross-fade** in the final `0.5s`!).
  - You simultaneously need Flow `Ingredients` slots inside the exact same generation (Flow UI prohibits combining `Frames` and `Ingredients`—composite the `Ingredients` into your Start/End stills via `Nano Banana 2.1` first!).
  - User is on mobile app only (`Omni 1.2 Flash` `Frames to Video` is **Web-only** on `flow.google.com`).

#### Exact Antigravity + Google Stack Execution Steps
1. **Lock Clip 1 Endpoint & Extract `Save frame`:**
   - Scrub the final `0.5s` of Clip 1 (`@stejalov` pre-extension scrub rule) to locate an incomplete physical gesture, spinning prop, or exact symmetric grip (`Hands on F1 steering wheel`). Hover inside Flow and click **`Save frame`** (pausing alone does *not* make a frame selectable!). Or extract via `ffmpeg` (`-sseof -0.1`) in Antigravity.
2. **Generate the Compatible End Frame From the Start Frame (Never From Scratch):**
   - **Match Cut (`@gerydt` Dinner Plate):** Open `hands_on_wheel.png` in **`Nano Banana 2.1` (Mask-Based Editing)**, mask *everything except the hands/forearms*, and swap only the wheel/cockpit for a white ceramic dinner plate/warm kitchen while keeping hand grip, pixel coordinates, wrist angle, and diameter identical!
   - **Portal Transition (`@sega_cut`):** Ensure the doorway/tunnel archway/frosted glass door of the next environment sits visibly *inside* Clip 1's frame before pushing through it.
   - **Solo Tripod Teleport (`@jwibel`):** Film yourself on a phone tripod in identical framing at Location A (export end frame) and Location B (export opening frame), matching horizon height and head scale (`EYECANNNDY`-style named move).
   - **Bullet-Time Splash (`@nnikiw`):** Shoot phone slo-mo of a splash, extract sharpest crown frame via `ffmpeg` + `view_file`, optionally replace kitchen backdrop via `Nano Banana 2.1`, and feed as **Start Frame only** (or subtle `15°`-shifted End Frame).
3. **Split Clips at the Punchline, Not the Clock (`@gerydt` Rule):**
   - Never let a match cut or comedic reveal straddle two generations. Run Clip 1 (`8.5s` pure race, **explicitly banning Clip 2's checkered flag**) → run Clip 2 (`3–6s` `Frames` match-cut bridge + complete kitchen wink payoff) → pair the exact cut frame with a **hard color/light flip + audio drop** (cold F1 roar → warm golden kitchen silence).
4. **Execute in Flow `Frames` (`3–6s` Sweet Spot):**
   - Select **`Omni 1.2 Flash`** (`3–10s` for Start+End on Web, `360p x1` draft = `3–6 cr`!) OR **`Veo 3.1 Lite`** (`4/6/8s` at `720p`, flat `10 cr`).
   - Use **`@stejalov`'s 5 Hidden-Cut Mechanics** whenever connecting chaotic action shots:
     1. *Foreground Passerby Wipe* (`1.5s` sweeping past legs/shoulder filling `100%` frame with heavy motion blur, or `ffmpeg`/alpha overlay wipe over cut).
     2. *Impact + `10%` Bullet-Time Pullback* (frame-filling spinning prop strike → start next clip mid-fall pulling back at `10%` speed).
     3. *Airborne `180°` Orbital Cut-Hide* (orbit behind jumping/airborne subjects moving at constant forward velocity so background blurs cleanly around unchanged trajectory).
     4. *High-Contrast Anchor Prop* (`"matte emerald gift box with thick crimson ribbon"` instead of intricate packaging).
     5. *Scrub Last `0.5s`* to hand off unfinished momentum.

#### Prompt Blueprint / Formula
- **A. Match-Cut Transition (`Frames`: Start = `hands_on_wheel.png`, End = `hands_on_plate.png`, `4s`):**
```text
[Omni 1.2 Flash — Frames Mode, 4s, 16:9]
Smooth continuous transition bridging the opening frame directly into the closing frame. Keep the boy's hands, fingers, grip angle, and screen position completely locked across the cut as the F1 steering wheel cleanly resolves into the white ceramic dinner plate and the cool dark cockpit gives way to the warm golden family kitchen.
Action: At 1.5s, the boy lowers the plate slightly onto the tablecloth, blinks, and flashes a quick sheepish side-glance and tiny grin toward frame-left.
Lighting & Grade: Hard shift from overcast cool slate cockpit light to warm golden tungsten kitchen glow.
Audio: Deafening F1 engine roar cuts cleanly to quiet kitchen room tone and soft porcelain clink at 0.8s. No music, no on-screen text.
```
- **B. Frozen Bullet-Time Orbit (`Frames`: Start Only = `peak_splash.png`, `4s`):**
```text
[Omni 1.2 Flash — Frames Mode, 4s, 9:16]
Bullet-time frozen moment starting from the exact first frame. Time is completely frozen: the drink splash crown, every floating droplet, and all liquid strands stay rigid like sculpted glass in mid-air. Nothing moves except the camera.
Camera: Smooth continuous 90-degree orbital arc around the centered glass at constant height and distance, showing real 3D parallax as foreground droplets pass cleanly in front of and behind the rim.
Lighting & Subject: Keep glass shape, logo, liquid color, and studio light direction fixed in world space so specular highlights glide naturally across the frozen liquid as the angle turns.
Audio: Crisp high-speed shutter whoosh and low air pressure hum; no music, no dialogue, no cuts, 24fps.
```
- **C. Solo Tripod Teleport (`Frames`: Start = `loc_A.png`, End = `loc_B.png`, `4s`):**
```text
[Omni 1.2 Flash — Frames Mode, 4s, 9:16]
FAST WHIP PAN RIGHT (or CRASH ZOOM / DOLLY ZOOM) teleport transition connecting the exact opening frame cleanly into the exact closing frame with realistic directional motion blur across the midpoint, landing locked on the subject at Location B. No morphing dissolves, no extra people, natural ambient street transition whoosh, no music.
```

#### Credit & Failure Guardrails
- **Cross-Fade / Melt Symptom:** If Flow freezes frame 1 and lazily dissolves in the final `0.5s`, Start and End differ too wildly—insert a `WHIP PAN` motion-blur bridge, shorten to `3–4s`, or switch to **Start Frame only** + action prose.
- **Droplets Melting in Bullet-Time:** Drop duration from `8s` to `3–4s`, reduce orbit from `180°` to `90°`, and place `"Time is completely frozen; droplets stay rigid like glass"` as sentence #1.

---

### Mechanism `#4`: Previz Lock — 3D Greybox & Phone-Camera Motion Reference (`Antigravity → Flow`)

#### Lineage & Core Idea
Pioneered by `@thomas_lundstrom` (*47s Headphone Commercial*, *78s Blender Commercial*, *5 MAGI-2 Tests*), `@ovchi` (*The Previz Lock*), `@cosmicbison1038` (*The Red Ball Trick*), `@OutlierIdeas` (*Blender + Google Flow*), `@sega_cut` (*The Mine Cart Oner*), `@riemann_sloth_1027` (*Warning Light*), and `@boyp` (*Mannequin Previz*). Video diffusion models are extraordinary renderers but weak 3D cinematographers. Splitting production into **Three Locks** solves complex camera paths, multi-room chases, and action fights cleanly:
1. **SPACE LOCK (Antigravity `Blender`/`Three.js` or Phone Previz)** owns *where* (camera trajectory, mm focal length, blocking, speed, eyelines).
2. **IDENTITY LOCK (Reference Sheets & Plates)** owns *who* and *what*.
3. **FEELING LOCK (Prompt)** owns *how it feels* (light, texture, acting, diegetic sound).

#### Trigger Conditions
- **Use When:** Directing continuous multi-zone camera rides (`Mine Cart Oner`), complex vehicle chases/orbits/crane sweeps, crowded multi-level blocking, or close-quarters fight choreography where text-only prompts swap limbs, invert axes, or invent cheesy drone moves.
- **Avoid When:** Directing static talking heads, tabletop product macros, calm landscapes, or simple single-subject `1`-move shots (*"If it's one simple move on one subject, skip 3D previz and just prompt it"*).

#### Exact Antigravity + Google Stack Execution Steps
Choose the appropriate Previz Engine based on shot physics:

**Track A — 3D Greybox / Color-Zone Previz (`Antigravity Python Blender bpy` or `Three.js + Playwright`)**
1. **Build Grounded, Physics-True Blocking (`0` Flow Credits):**
   - Ground the world with real-scale horizon, terrain, and architectural mass (**no floating boxes in an empty grey void**, per `@OutlierIdeas`) — OR paint walls into flat distinct zone colors (`red = mine`, `orange = street`, `purple = office`, `green = studio`, per `@sega_cut`). Keep moving actors/vehicles **simple** (`~1.75m` color-coded capsules `red=hero`, `blue=char2`, `yellow=prop`), **never rigged robotic limbs** whose stiff walk leaks into final video!
   - **The Red Ball Trick (`@cosmicbison1038`):** For dynamic leaning motorcycles, drifting cars, or flying craft, **do NOT build rigid boxy vehicle meshes** (causes furniture-on-rails cornering!). Replace the hero vehicle with a **floating red sphere** beneath the rider capsule (`marks position/height only`), and delete secondary chase cars from the 3D scene entirely (put them in prose!).
   - **Phone-Driven "Third Passenger" Camera (`@sega_cut`):** Optional HTML5 `DeviceOrientation` / phone gyro capture or procedural organic head-turns/rail-bumps inside `bpy`, placing the camera physically on a third seat behind two riders (`never crossing in front of faces`). Leave generous pauses for spoken beats and animate gravity at real `9.8 m/s²` (`@ovchi`).
2. **Inspect & Chunk (`3–10s` Beats or `≤15s` `Video Edit`):**
   - Render `720p / 24fps` Workbench/EEVEE clay MP4 + export Frame `0` (and End Frame). Inspect timing via `view_file` (`0` video credits!).
   - **CRITICAL GOOGLE FLOW ROUTING:**
     - **`Frames` Route (Highest Fidelity, Recommended Default):** Restyle Frame `0` (and End Frame) of each `3–10s` blockout segment via `Nano Banana 2.1` (`"Turn Image 1 greybox into photoreal still keeping camera, scale, and pose exact; replace red capsule with @CharA, grey set with @LocA"`) → animate via **Flow `Frames`** (`360p x1` → `1080p`). Zero greybox texture leak!
     - **`Ingredients` Motion-Ref Route (Direct Camera Path):** Slice previz strictly into **`≤3.0s` chunks** (`ffmpeg -t 3.0`, because Omni `Ingredients` caps `reference_videos` at `≤3s` and allows `3` clips for `3–10s` output or `1` clip for `11–15s` output!).
     - **`Video Edit` Route (`≤15s` Continuous Oner, Non-EEA/UK/CH):** Upload a `≤15s` greybox segment (splitting a `25s` ride at an architectural portal/doorway smash) into **Flow `Video Edit`** with character + empty `Nano Banana Pro` location sheets in `Ingredients`.
3. **12-Frame Motion-Leak Check (`SuccessWiki`):**
   - Run Antigravity `ffmpeg` to stack `12` previz frames above `12` Flow draft frames (`view_file`). If the character mimics stiff capsule gliding, delete the video ref and use the restyled Start/End `Frames` path!

**Track B — Slow-Mo Orange/Teal Mannequin Fight Previz (`@boyp`)**
1. **Prep Footage Locally (`Antigravity ffmpeg`):** Trim raw/reference fight footage to **`≤10.5s`**, **slow to `0.7x`** (`setpts=PTS/0.7`, landing at `≤15s`), mute (`-an`), and **NEVER mirror/flip** (which swaps orange right and teal left arms!). Dump `2 fps` contact frames for `view_file` beat timing.
2. **Generate Two Separate Asymmetric Mannequin Sheets (`generate_image`, `0 cr`):**
   - Never put both mannequins on one image (causes color swaps). Generate `mannequin_black.png` (cream neck ring, darker fighter) and `mannequin_white.png` (black neck ring, lighter fighter) on `#D9D9D9` (`3` views: head/chest CU, front full-body, back full-body), each painted with **orange right shoulder/forearm**, **teal left shoulder/forearm**, blue upper chest, magenta upper back, yellow ankles.
3. **Run Mannequin Previz Pass (`Omni 1.2 Flash` `360p x1`):**
   - *Non-EEA/UK/CH (`≤15s` continuous):* Feed slowed clip into **Flow `Video Edit`** + both mannequin sheets; identify fighters strictly by **hair, height gap, and fight outcome** (**NEVER clothing words**, which hallucinate jackets onto mannequins!) and re-identify after every spin, clinch, duck, or knockdown.
   - *Global / High-Physics Stability:* Split into **`2.5–3.0s` beat chunks** at shared strikes, feed into `Ingredients` (or restyled `Frames`), speed approved previz back to **`1.43x`** (`0.7*PTS`), splice two fights on a shared punch in `ffmpeg`, then run the **final skinning pass** swapping mannequins for hero sheets (`"Copy ONLY choreography, body positions, timing, and camera path; do NOT copy mannequins, orange/teal arms, or grey room"`).

#### Prompt Blueprint / Formula
- **A. Red-Sphere & Color-Key Previz Prompt (`Omni 1.2 Flash`):**
```text
RULE #1 (HIGHEST PRIORITY): The attached 3D blockout is a spatial, framing, and camera-path guide ONLY. Borrow its camera angle, lens perspective, timing, and where each subject sits in frame—NEVER copy its grey polygons, flat boxes, or stiff capsule motion. Real human biomechanics and real vehicle physics govern every movement.

COLOUR KEY & IDENTITY FIREWALL:
- Red capsule = @Char_Hero (use ONLY face/hair/jacket from Image 2; ignore Image 2's white studio backdrop).
- Floating red sphere beneath rider = real matte-black café-racer motorcycle from Image 3: the sphere's round shape and gliding motion NEVER appear; the motorcycle leans sharply into turns, suspension compresses on bumps, tyres kick dust.
- Flat orange/purple zone walls = weathered sunlit alley transitioning through stone archway into neon garage (Image 4 & Image 5 empty plates).

TIMED ACTION & CAMERA:
0.0–4.0s: Camera sits as the third passenger on the rear bench behind both riders (never moves in front of their faces), handheld 28mm bump. Rider leans right into the archway turn at full realistic speed; sparks/dust fly behind rear wheel.
Audio: Real exhaust bark, gravel crunch, wind rush; no music, no dialogue.
Constraints: No grey cubes, no red sphere visible, no mannequin stiffness, no cuts, no on-screen text.
```
- **B. Fight Beat Chain (`@boyp` Grammar):**
  `Start stance -> step/weight shift -> limb path (orange right / teal left) -> simultaneous defender response (step off / duck / forearm parry; no turn-taking!) -> vector reaction (head snap, torso fold) -> held finisher end state.`

#### Credit & Failure Guardrails
- **Stiff Mannequin / Capsule Leak:** If actors glide like boxes, put `"RULE #1"` on Line `1`, switch to Start/End `Frames` restyled via `Nano Banana 2.1`, or enforce `"moves like a terrified sprinter, far quicker than the blockout speed"` (`@riemann_sloth_1027`).
- **Previz Over-Detail:** Textured trees/fire in Blender make Flow render a video-game look—keep blockout shapes flat and untextured (`@youtubeteam`).

---

### Mechanism `#5`: Contact-Sheet, Grid-Collage & Wardrobe Board Method (`generate_image` / `Nano Banana` → `Omni`)

#### Lineage & Core Idea
Combines `@consultinglab` (*The Wardrobe Board Method* & *Creative Brain*), `@laplace_beluga_pro` (*The Grid Collage*), `@desireshoping` (*Product Reference Boards* & *200 Style Fusion Commands*), `@nikiaroca` (Bounding-Box Text Paste-Back), and `@riemann_sloth_1027` (4-Image Texture-Blended Creature Sheet). Instead of letting AI invent outfits, multi-cell rhythm, product backsides, or monster skin mid-video, **modularize them into deterministic `0`-credit boards, layout maps, and contact sheets first**.

#### Trigger Conditions
- **Use When:** Dressing recurring characters in complex/era-specific multi-piece outfits (`80s` fashion, period gear), launching multi-angle commercial SKU campaigns, producing rhythmic multi-cell music-video grids, building creature makeup references, or generating typography-sensitive commercial posters.
- **Avoid When:** A single casual outfit already exists cleanly on an approved portrait and doesn't need multi-piece swaps.

#### Exact Antigravity + Google Stack Execution Steps

**Pattern A — `@consultinglab` `#D9D9D9` Wardrobe Board & Charcoal Base System**
1. **Charcoal-Grey Neutral Base Sheet (`generate_image`, `#D9D9D9` backdrop):**
   - Build a `3`-panel base sheet (front full body, back full body, face close-up) dressed in a **matte charcoal-grey fitted short-sleeve crew-neck tee + fitted straight trousers + charcoal socks** (arms slightly away from torso so pose doesn't freeze). *Why charcoal:* underwear triggers safety filters; pure white bleeds into `#D9D9D9`; pure black crushes body edges under new clothes.
2. **One Flat-Lay Garment Board Per Piece (`#D9D9D9` backdrop):**
   - **Clothes:** `1` horizontal row of **`2` equal cells** (`Front face-up` left, `Back face-down` right, straight-down flat-lay, identical scale, no borders/text/model). Describe real weave (`twill, ribbed knit, leather grain`) + subtle wear (`light crease, slight fray`) to kill CGI sheen.
   - **Shoes:** `4` upright views (`front, inner side, heel, outer side`).
   - **Small Props:** `Top view` + `side profile`.
3. **Dressing & Mandatory Termination Boundaries:**
   - Attach `[Charcoal Base + Garment Boards]` into **`Nano Banana 2.1`** (handles up to `14` refs in API / multi-board dressing in Flow) OR layer sequentially in **`generate_image` (`0 cr`, max `3` refs/pass)**: Pass `1` (`Base + Top + Trousers`) → Pass `2` (`Pass1 + Shoes + Prop`).
   - **Name every piece AND its termination boundary** (`"jacket from Image 2 ending at the hip; trousers from Image 3 reaching the ankle; sneakers from Image 4 on both feet. Nothing of the charcoal grey base outfit of Image 1 remains visible"`). Any unnamed region stays charcoal!
4. **Pillow Single-Face Cleanup (`0 cr`):** Crop/erase the head off Panel `1` (front full body) locally in Antigravity Pillow before feeding the dressed sheet into `Omni 1.2 Flash` so face identity reads from **one panel only**.

**Pattern B — `@laplace_beluga_pro` Asymmetric `%` Grid Collage (Music Video / Lookbook)**
1. **Layout Card & `0`-Credit Colored-Block Previz:** Write a frame-timed Layout Card using **asymmetric percentage margins** (`top 11.5%`, `bottom 8.3%`, `left 3.7%`, `right 2.7%`, `~2.3%` inter-cell gaps — never sterile symmetric `50/50`!). Run an Antigravity Python + `ffmpeg` script to render numbered colored blocks timed to the `Lyria 3.5` beat track and inspect rhythm via `view_file` (`0` credits!).
2. **Outfit Lock + `25` Distinct Cyclorama Stills (`generate_image` / `Nano Banana`):** Lock the outfit (`"Image 2 is ONLY an outfit reference: take ONLY clothes, never face, hair, or pose"`), then generate **`25` genuinely distinct poses/angles** (never crop-recycle!) inside the **same seamless light-grey cyclorama**.
3. **The `360p` Micro-Cell Secret & Stem-Isolated Lip-Sync:**
   - Animate each `3s` cell in **`Omni 1.2 Flash` (`360p x1` = `3 cr/clip`!)** ending with **`"Camera does not move."`** Because a cell occupying `25–35%` of a `1080p` (`1920x1080`) screen is only `~480x400 px`, `360p` (`640x360`) equals or exceeds final cell pixel dimensions! **Upscale ONLY the full-frame opener and finale (`1080p`, `0 cr` subscribers `≤10s`)!**
   - Isolate `Lyria 3.5`'s **lead-vocal stem** and animate lip-sync ONLY on the `~8` tight ECU face cells (wide/half-body cells dance/pose silently without mouthing during drum fills). Extend song duration by adding layout rearrangements, not extending clips.

**Pattern C — `@desireshoping` SKU Board + `@riemann_sloth_1027` Creature Blend + `@nikiaroca` Poster Paste-Back**
- **Product Board (`16:9`):** Generate Front, Back, Left/Right, Top, Control/Logo CU, Packaging, Material Swatch from real SKU photo (`"Do not redesign, simplify, or invent logos; omit unseen views"`). Audit 1:1 against real SKU via `view_file`; swap hallucinated angles with real photos before uploading `2–3` views per shot.
- **4-Image Practical Creature Sheet:** Combine `[Clay Silhouette Base + Real Salamander Skin + Real Scorpion Chitin + Real Scallop Mantle Eyes]` in `Nano Banana 2.1` as a `"practical-effects makeup test photo: direct frontal flash, dark grey seamless backdrop, 35mm, natural unsaturated colors, no glow, no CG"`.
- **Poster / Print Text Paste-Back (`@nikiaroca`):** Edit typo/date in `Nano Banana Pro` (`2K`), inspect side-by-side via `view_file` for collateral color shift, and run a Pillow bounding-box paste-back so only the fixed words overwrite the full-resolution master PNG!

#### Prompt Blueprint / Formula
```text
[Nano Banana 2.1 — 2-Cell Flat-Lay Garment Board on #D9D9D9]
REFERENCES: Take ONLY the color palette, stripe pattern, and fabric texture from Image 1; ignore the model, face, pose, and room background completely.
PRODUCT PHOTO: Flat-lay overhead studio photograph centered on a flat seamless #D9D9D9 light-grey background, soft shadowless overhead light, crisp fabric weave (subtle twill creases and real stitched seams, not CGI smooth), zero depth-of-field blur.
LAYOUT: 1 horizontal row of 2 equal side-by-side cells, edge to edge, identical garment scale. Left cell shows the garment face-up (front view); right cell shows the exact same garment face-down (back view).
GARMENT: [Exact cut, collar, buttons, cuffs, ribbing, hem length].
CONSTRAINTS: No person, no mannequin, no hangers, no borders, no grid lines, no text, no labels.
```

#### Credit & Failure Guardrails
- **Outfit Model Face Leak:** Always write `"Take ONLY clothes from Image 2; do not copy that person's face, hair, or pose"`—and strip Panel `1`'s head before video.
- **Grid Nausea:** Never allow camera motion inside `3s` grid collage cells (`"Camera does not move."` is mandatory).

---

### Mechanism `#6`: Two-Lane Voice-First Casting & Lip-Sync / Audio Architecture (`Flow @Voice` + `Gemini 3.8 TTS` + `Lyria 3.5`)

#### Lineage & Core Idea
Synthesizes `@madebytade` & `@higgsfield.studio` (**Voice-First Animatic Timing**), `@kaevonn` (*Sound Is Half Your Film* 4-Layer Hierarchy), `@adrenal36` (*ONE MOUTH ONLY* & *Tig Acting Task*), `@sonilo` & `@miraflow` (`Lyria 3.5` **3-Marker Cut Brief**), and strict technical verification of **Google Flow**, **Gemini 3.8 Flash TTS**, and **Google Flow Music**. Rather than accepting Flow's generic default voice or letting AI video bake clashing background scores, **cast and record/lock voice timing FIRST**, then split visual shots deterministically between **Lane A** (on-camera Flow `@Voice`) and **Lane B** (`Gemini 3.8 Flash TTS` + `ffmpeg` over non-lip-sync shots).

#### Trigger Conditions
- **Use When:** **Every production with speech, narration, character banter, singing, or custom music.**
- **Lane A vs Lane B Split Rule:**
  - **Choose Lane A (`Flow @Voice` / `Create New Voice` / `@me`)** ONLY when: speaker's mouth is directly visible on camera, speech is **English**, line fits cleanly in `4–10s` (`≤25 words` @ `2.2–2.8 wps`), and no `Omni Extend` is needed across the speaking beat.
  - **Choose Lane B (`Gemini 3.8 Flash TTS` + `ffmpeg`)** whenever: delivering narration/VO, speaking **non-English** languages/regional accents, handling `>2` distinct voices or overlapping emotional nuance (`<laugh>`, `<sigh>`, `<breath>`), enforcing `100%` identical vocal identity across `20+` shots/episodes, OR running `Omni Extend` / `Video Edit` loops (which drift/drop voices).

#### Exact Antigravity + Google Stack Execution Steps
1. **Verify the Hard Google Stack Audio Boundaries:**
   - **NO external `.wav`/`.mp3` uploads in Flow or public Gemini API** (`audio references` are Enterprise Vertex AI allowlist-only).
   - **Uploaded reference videos in `Ingredients` (`≤3s`) have their audio ignored.**
   - **Flow prohibits dubbing or editing dialogue in uploaded videos.**
   - **`Voice Ingredients` (`@Voice`) allow 1 speaker per generation and DO NOT carry over through `Omni Extend`.**
2. **Step 1 — Cast & Lock Voice Timing First (Google AI Studio `Gemini 3.8 Flash TTS`):**
   - Even for Lane A scenes, draft voice reads first in AI Studio (or measure exact `2.5 wps` line timing) so spoken word counts dictate shot durations (`@madebytade` rule!).
   - Eliminate repetitive default voices using **Voice Design** (`1–2` concise sentences describing *immutable traits*: age, gender, timbre, regional accent, baseline delivery → persistent `store=True` `voice_...` ID with `1-yr` TTL / `200` max per project; avoid stateless `voicekey_` `7-day` TTL!), **Voice Remixing**, or the **2,000+ Extended Voice Library** (`GET /v1beta/voices`). *(Note: `30s` Voice Replication is blocked in IL, TX, EEA, UK, Switzerland, and India).*
   - **Gemini 3.8 Prompting Laws (vs Legacy 3.1):**
     - `text` is **spoken verbatim** — NEVER put `"Speaker 1:"`, `"Say angrily:"`, or `[laughs]` inside `text`!
     - Put sustained turn delivery (`2–5` words: `"whispering"`, `"hurried, breathless"`, `"dry deadpan"`) in **`speech_metadata.style`**. **NEVER resend long `Audio Profile` or `Director's Notes` paragraphs** (causes voice drift!).
     - Put momentary vocal bursts inline using **English angle-bracket tags**: `<breath>`, `<heavy breath>`, `<pant>`, `<sigh>`, `<laugh>`, `<chuckle>`, `<gasp>`, `<cough>`, `<groan>`, `<short pause>`, `<long pause>`. Use `ALL CAPS` for stress, `/IPA/` for tricky brand names, and `|mhm|` / `|yeah|` pipes for backchanneling (`flash-tts` best).
     - **Chunk Safety Rule:** Keep narration requests **`<250 words`** and multi-speaker turns **`<30s` (`2–4` alternating turns)** using maximally contrasting voices (or synthesize each speaker separately and stitch in `ffmpeg` to prevent `~290`-word loudness/booth jumps and turn-5 speaker carryover!). Export `24 kHz mono RIFF WAV` and inspect via `view_file`.
3. **Step 2 — Direct Flow Shots per Lane (Always `"NO MUSIC"`):**
   - **Lane A Clips (`Omni 1.2 Flash` `Ingredients` or `Character Card`, `4–10s`):**
     - Build a custom voice (`Ingredients -> Add -> Voices -> Create New Voice`: select distinct `Base Voice`, write `Voice Performance` timbre/accent matching your Gemini 3.8 cast persona, test 8s `Sample Dialogue`, bind to `@CharacterName`).
     - Specify **`CRITICAL — ONE MOUTH ONLY`** when `2+` faces appear (`@adrenal36`), give speaker a `Tig Acting Task` (`MOTIVE / GOAL / TACTIC`), animate the **living listener** (`blinks 2–3s`, weight shift), write spoken line with **colon without quotes** (`Clara says quietly: Wait right there.`), and leave `0.3–0.5s` silence handles before/after speaking.
   - **Lane B Clips (`Omni 1.2 Flash` or `Veo 3.1 Lite`):**
     - Prompt explicitly: **`"No dialogue, no speech, no background music; only ambient room tone and [specific foley]."`**
     - Frame speakers via **OTS (over-the-shoulder)**, **rear/profile (mouth occluded)**, **helmeted/masked/silhouetted wide**, **reaction listener**, or **product/hand macro inserts**—syncing `Gemini 3.8 TTS` WAVs in `ffmpeg` with **`0.5–1.5s` J-cuts and L-cuts** so zero lip-flap mismatch ever occurs! (For hologram/phone calls, apply `highpass=f=300,lowpass=f=3400` in `ffmpeg`.)
4. **Step 3 — Score the Locked Cut (`Google Flow Music` — `Lyria 3.5` at `flowmusic.app`):**
   - Watch the muted locked cut and log **3 Timeline Markers** (`@sonilo`): **1. Wake up** (entry after hook), **2. Lift** (payoff/climax), **3. Clean Resolve** (exact final frame).
   - Prompt format: `[Genre & Film Purpose] + [1–2 Word Mood] + [Named Instruments] + [BPM & Time Signature, e.g. 6/8 vs 4/4] + [0:00–0:XX 3-Marker Arc] + ["Instrumental only, no vocals. Leave room for narration."]`, and turn **Instrumental toggle ON** + **Allow community remix OFF**.
   - Export **`WAV` + 4 Stems (`Drums`, `Bass`, `Other`, `Vocals`)**. Trim `~1s` leading and `~2s` trailing silence, attenuate hot `0 dBFS` masters, pull melody/vocals out under speech, and archive prompts/dates for SynthID/commercial audit.

#### Prompt Blueprint / Formula
- **A. `Gemini 3.8 Flash TTS` Voice Design + Turn:**
  - *Voice Design (`store=True`):* `"A dry, sardonic mechanic in her late 30s with a slight Chicago accent, grounded low-mid pitch and brisk unpolished conversational rhythm."`
  - *Turn Style (`speech_metadata.style`):* `"quietly amused, measured"`
  - *Verbatim `text`:* `"Look, <short pause> I told you the bolt wouldn't hold. <sigh> Pass me the three-eighths wrench—WAIT, not that one <chuckle>."`
- **B. `Lyria 3.5` Underscore Brief (`flowmusic.app`):**
  - `"Instrumental acoustic-electronic commercial underscore, curious then warm and confident. Felt piano pulse, muted upright bass, subtle brush percussion. 112 BPM, 4/4. 0:00-0:04 minimal dry felt pulse leaving wide vocal space. 0:04-0:18 add warm bass groove. 0:18-0:26 main lift with soft strings. Resolve cleanly at 0:28 with no reverb tail. Instrumental only, no vocals. Leave room for narration."`

#### Credit & Failure Guardrails
- **Unconditioned Generic Voice:** Prompting `Omni 1.2 Flash` without `@Voice` or `Create New Voice` yields Flow's identical stock voice—always bind a Custom Voice + `Voice Performance`!
- **Lyria Overshoot & Mud:** `Lyria 3.5` treats timestamps proportionally and often runs long with `~1–2s` dead silence ends—trim/fade in `ffmpeg` and **shift audio rather than stretching locked picture** (`@sonilo`).

---

### Mechanism `#7`: Circular Draft → Surgical `Video Edit` → Upscale Workflow

#### Lineage & Core Idea
Combines Google's official `Omni 1.2 Flash` **Draft → Edit → Upscale** pipeline, `@steadyframez` (*Spend Fewer Credits* 11-Point System & Two-Attempt Rule), `@code-oneshot` & `@adilinthewildtempo` (*Editing Room* single-variable surgery & *Light First → Angle Second*), `@aimagicwithnaveed` (*2-Run Pivot Rule*), and `@kazu_t` (3-Timestamp Material Edit Verification). AI production is **circular**, not linear: test cheap at `360p x1`, patch single defects via bounded edits or zero-credit local code, and pay for `1080p`/`4K` *only* on inspected keepers.

#### Trigger Conditions
- **Use When:** **Default credit-control wrapper around EVERY video generation in Mechanisms `#1`–`#6`**, AND whenever an already-generated `360p`/`720p` take has great motion/acting/composition but suffers **one isolated flaw** (wrong wall material, missing prop, dull sky/lighting, `16:9` → `9:16` social reframe).
- **Avoid When:**
  - Clip has **already been extended** via `Omni Extend` **AND** you need `Insert`, `Remove`, or `Camera` edit modes (hard Flow block—apply all `Insert`/`Remove`/`Camera` edits *before* extending!).
  - Clip has already undergone `2–3` conversational edits (each turn adds `~45ms` / `1 frame` audio drift and degrades sharpness).
  - User is in **EEA, Switzerland, or UK** trying to edit an *externally uploaded* video (Flow blocks uploaded-video editing there; editing *Flow-generated* clips still works).
  - The core *motion, blocking, or facial identity* failed (never edit bad motion—re-roll `360p`, pivot to `Frames`, or fix the still!).

#### Exact Antigravity + Google Stack Execution Steps
1. **Pre-Flight Economy Settings (`flow.google.com`):**
   - Flip output count from default **`x2` → `x1`** (cuts instant burn by `50%`!).
   - Set resolution to **`360p`** (`1 cr/s` up to `10s`) — OR route static/simple `4/6/8s` shots to **`Veo 3.1 Lite`** (`10 cr` flat `720p`, `5 cr` Ultra). Reserve `720p` (`3 cr/s`) for first-pass complex facial textures only when needed, and **keep clips `≤10s`** unless a continuous take mandates `11–15s` (`2x` per-sec rate!).
   - Budget a **20% credit correction reserve** and track `Credits per Approved Second` (`Total Spent / Usable Seconds`).
2. **Enforce the Two-Attempt Rule (`@steadyframez` / `@aimagicwithnaveed`):**
   - *Attempt 1:* Baseline `360p x1` prompt → inspect via `view_file` + Binary Drift Check.
   - *Attempt 2:* Change **1 root cause only** (prompt phrasing, word density, or reference firewall).
   - **Hard Pivot Gate:** If Attempt 2 fails the same physics/identity beat, **STOP re-rolling text-to-video!** Pivot immediately to: (a) `Nano Banana 2.1` Start/End still fix (`0` video cr) → `Frames` (`#3`), (b) `Blender`/Phone Previz (`#4`), or (c) Lane B cutaway/macro (`#6`).
3. **Surgical `Video Edit` (`Omni 1.2 Flash`, Max `1–2` Turns, Hard Cap `3`):**
   - Pick only static or calm single-shot clips (`≤10s` Free / `≤15s` paid). In Flow UI: select clip (or `Material` → `+` → `⋮` → `Add to prompt` and confirm thumbnail attaches).
   - Specify **one targeted change** (or a `2`-item numbered list max) and close with **`"Keep everything else identical."`** Never describe generic `"background"`—name the exact surface (`"Replace only the plaster wall behind the bottle with slate tile; keep the oak tabletop, shadows, bottle label, and camera identical"` — `@kazu_t`).
   - **Order of Stacked Edits (`@code-oneshot`):** Always run **Relight pass FIRST**, verify, then **`Camera` / `Angle` pass SECOND** (`Top-down`, `Profile`, `OTS`) so the new lighting carries cleanly into the new angle.
   - **Reframe Winners Once (`@Morphic`):** After approving a `16:9` hero master, run `1` follow-up edit (`"Switch aspect ratio to 9:16 vertical, keeping the centered subject and all actions identical"`) rather than rolling a fresh seed.
   - Verify edits across **3 timestamps** (`start`, `mid`, `end`) via `view_file` to catch stand/tabletop tint shifts or audio drift (`~45ms/turn`).
4. **Zero-Credit Local Alternatives Before Spending Edit Credits:**
   - Need an `18°` Dutch angle or tighter full-body crop? Run `ffmpeg` (`0 cr`).
   - Need a slow push-in on an establishing shot? Run `ffmpeg zoompan` on a `Nano Banana` still (`0 cr`).
   - Need small bottle/UI text fixed? Extract the single frame, mask-fix in `Nano Banana 2.1`, and feed back or composite via Pillow bounding-box patch (`0` video cr).
5. **Selective Upscale (`1080p` / `4K`) — One Job at a Time:**
   - Upscale **ONLY approved cuts** from clip menu → `Download` → **`1080p`** (`0 credits` for `1–10s` on Plus/Pro/Ultra; `+1 cr/extra sec` past `10s`) or **`4K`** (Ultra-only: `50 cr` `1–10s`, `75 cr` `15s`). Leave grid collage micro-cells at `360p`/`720p`. *(Note: Upscaling sharpens approved pixels; it NEVER fixes bad motion, wrong labels, or drifted faces!)*

#### Prompt Blueprint / Formula (`Omni 1.2 Flash` Surgical `Video Edit`)
```text
[Single-Change Edit — e.g., Wall / Weather / Lighting]
Change ONLY [the light-grey plaster wall behind the ceramic bottle to dark brushed slate tile / the daylight to warm golden-hour side light from frame-left].
Explicitly preserve everything else frame-for-frame: keep the subject's exact face, mouth movement, hand gestures, oak table surface, contact shadows, bottle label text, camera framing, and duration completely identical.
```
*Multi-Angle Reshoot Order:* Turn 1 = Relight → Verify → Turn 2 = Camera Angle (`"Re-shoot as high three-quarter angle..."`) → Stop before Turn 3!

#### Credit & Failure Guardrails
- **Extended-Clip Lockout:** Remember Flow blocks `Insert`, `Remove`, and `Camera` edits once a clip is extended—always run those edits *before* clicking `+` (`Omni Extend`), or trim to a sub-`15s` unextended segment.
- **Audio Desync After Edits:** Since each `Video Edit` re-generates audio with `~45ms` drift, mute Flow audio on edited clips and sync master `Gemini 3.8 TTS` + `Lyria 3.5` in `ffmpeg` whenever precision sync matters.

---

## 3. Cinematography, Optical Realism & Sound Craft Standards

### 3.1 Camera Restraint, Motivated Grammar & Focal Length Rules

1. **The *Stop Moving Your Camera* Law (`@abbaskhaskhaili` & `@tudormorari`):**
   - *"When everything moves, nothing matters."* Unmotivated drone spirals and creeping zooms look like AI noise within `3` seconds and trigger background/face warping.
   - **Rule:** Explicitly write **`"Static, locked-off tripod, no pan, no tilt, no zoom"`** whenever composition, acting, or seasonal transformation is the hero. Save major camera movement for emotional turns or the final payoff beat.
2. **Motivated Camera Grammar (`@adilinthewildtempo` 25-Move Rules & 2–3 Modifier Cap):**
   - Never exceed **2–3 camera modifiers** (`[Shot Size] + [Focal Length/Angle] + [1 Clear Move]`). Stacking `pan + dolly + orbit + rack focus` averages motion into mush or triggers an unwanted cut.
   - **Timing & Parallax Precision:** State physical mechanics and duration (`"level rail dolly-in over 1.1s with soft ease-in and settle; near foreground slides past faster than background"` vs `"fixed-tripod optical zoom 70mm→140mm with ZERO parallax shift"`).
   - **2–3s Smooth Arc Rule (`@cosmicbison1038`):** Avoid frantic whip-pans unless executing a deliberate `0.5s` match-cut bridge; shift camera angles over `1.0–1.5s` (or `2–3s` travel) while staying aimed at the subject.
   - **Prompt Traps (`@shion_movie_creator` & `@romulocarpinetti`):** Never write `"shot on phone"`, `"camera operator"`, or `"FPV drone filming"` (spawns floating phones, film crew, or literal drones). Write `"phone propped on counter"`, `"light handheld sway, two subtle bumps"`, or `"no visible drone"`.
3. **Focal Length, Aperture & FOV Reference (`@aimagicwithnaveed` & `@shion_movie_creator`):**
   - Lock **one camera body & lens family** across an entire scene (`Settings vs Action` split) rather than mixing `35mm` vintage on Shot 1 with modern razor-sharp macro on Shot 3.

| Shot Type | Focal Length (`FOV`) | Optical Aperture Cue | Narrative / Optical Purpose |
| :--- | :--- | :--- | :--- |
| **Extreme Wide / POV / Low-Angle** | **`16–24mm` (`~84°`)** | **`f/11`** (deep crisp focus front-to-back) | Architectural scale, hero distortion looking up (`20cm` off floor), foreground-to-horizon tension |
| **Natural Narrative / Walk-and-Talk** | **`32–35mm` (`~63°`)** | **`f/4`** (balanced spatial separation) | Documentary intimacy, realistic environmental context without warping faces |
| **Standard Eye / OTS / Tabletop** | **`40–50mm` (`52°–47°`)** | **`f/4`** (clean subject/room balance) | Human-eye perspective, deadpan symmetry (`4:3`-centered-in-`16:9`), honest product proportions |
| **Portrait Close-Up / Reaction** | **`85–135mm` (`28°–18°`)** | **`f/1.4`** (shallow creamy background blur) | Intimate facial emotion, separating actor from cluttered backdrops |
| **Texture / Insert (`Macro`)** | **`100mm Macro`** | **`f/2.8`** (razor-thin plane of focus) | Liquid condensation, fabric weave, eye catchlights, switches, key physical proof |

4. **Multi-Cut & Spatial Continuity Laws:**
   - **Change Two Things Per Cut (`@dyyhoangaiker`):** Every consecutive cut inside a multi-shot clip MUST change **both shot size and camera behavior** (e.g., `slow dolly-in CU` → `locked-off profile MS` → `lateral tracking Wide`) or shots melt together.
   - **Screen-Relative `180°` Lock (`@shion_movie_creator` & `@learnwithkayo`):** Use `frame-left` and `frame-right` (never `"his left"` or `"north"` inside shot lines). Lock each speaker's screen direction (`Hero frame-left facing right; Rival frame-right facing left`), and **flip the window/key light side (`frame-left` ↔ `frame-right`) whenever cutting `180°` behind a subject (`OTS` / `POV` / `From behind`)**.

---

### 3.2 Shot Beat Budgets & Dialogue Math

1. **Physical Beat Budget (Zero-Morph Rule):**
   - **Max 1 Beat Formula per `3–6s`:** **`1 primary subject action + 1 camera behavior + 1 environmental motion`** (e.g., rain, steam, hair wind).
   - **Action Prose Rate (`ScreenWeaver`):** Visual physical action resolves at roughly **`~3 words of action description per second`** (`~15` action words in `5s`, `~24` words in `8s`). Overloading verbs (`"runs, trips, drops bag, looks up, smiles"`) forces teleportation.
   - **Kinetic Frame-0 & End States (`@kaye_creatives`, `@ovchi`, `@madebytade`):**
     - **Already Moving at `0.0s`:** Open mid-action (`"FIRST FRAME: beaker already tilted, spray already leaving nozzle, no empty startup hold"`) to kill `0.3–1.0s` AI freeze.
     - **Write End States, Not Infinite Verbs:** `"She reaches the oak door and stops with hand on brass handle"` beats `"she walks toward the door"`.
     - **Contact & Hand Rules:** Cap body/grapple contact at **`≤0.5s`** before separating (`@code-oneshot`); avoid full open-to-closed hand cycles (`"fist tightens and eases without opening flat"` stops 6-finger spawns — `@madebytade`); never let causal physics pre-react (`contact -> recoil -> permanent damage`).

2. **Verified Dialogue Math & Pacing (`1.5–2.8 wps`):**
   - **Natural Cadence Table (`@code-oneshot` & Industry):**
     - `1.5 wps`: Mythic, ancient, monumental gravitas
     - `1.5–2.0 wps`: Grief, confession, restrained tension
     - **`2.0–2.5 wps` (`2.5 wps` = `150 wpm` anchor)**: Normal natural conversation & clear brand VO
     - `2.5–3.0 wps` (`2.8 wps` soft cap): Urgent warning, panicked bursts with audible breaths
   - **Mandatory `20%` Breath/Reaction Handle:** Always subtract `~0.3–0.5s` lead-in eye settle and `~0.5–1.0s` post-line blink/hold (`words / pace + pauses + breath`). **If a line runs long, CUT WORDS—never speed up delivery.**

| Flow Clip Length | Ideal Spoken Words (with `~20%` Handle) | Hard On-Camera Ceiling (`≤25w` / 10s Rule) | Recommended Voice Routing |
| :--- | :--- | :--- | :--- |
| **`4s`** | **`6–8` words** | `10` words | Quick hook question, 1 crisp punchline (`Lane A` or `B`) |
| **`5s`** | **`8–10` words** | `12` words | Single testimonial beat, reaction + short reply |
| **`6s`** | **`10–12` words** | `15` words | One complete conversational sentence (`KOMPAN` standard) |
| **`8s`** | **`14–16` words** | `20` words | Two short clauses or 1 line + silent reaction beat |
| **`10s`** | **`18–20` words** | **`≤25` words** | Max safe single-clip Lane A dialogue (`~2.3 wps`) |
| **`15s` (`Omni` paid)** | `28–32` words | `35–38` words | Avoid for single-clip lip-sync unless continuous take; split into `2 x 8s` or route to **Lane B (`Gemini 3.8 TTS`)** |

3. **CRITICAL Flow Punctuation Rule (Dialogue vs. Signage):**
   - **Spoken Dialogue — USE COLON WITHOUT QUOTES:**
     - *Correct:* `@Voice: Clara says quietly: Wait right there by the stairs.`
     - *Why:* Putting spoken lines inside `"quotation marks"` frequently tricks `Omni 1.2 Flash` into burning visible subtitles/captions onto the screen! Always add `"No on-screen text, no subtitles, no captions."`
   - **On-Screen Typography / Signage — USE QUOTES:**
     - *Correct:* `A weathered wooden storefront sign above the door clearly reads "OPEN LATE" in cream sans-serif lettering.`
     - *Why:* Unquoted text phrases risk word duplication or hallucinated background signage.

---

### 3.3 Anti-AI-Slop Checklist (Run Before Every `Nano Banana` / `Omni` Generation)

1. **Directional Light & Contrast Discipline (`@rahamthebuilder`, `@shion_movie_creator`, `@ashokreddy`):**
   - [ ] Delete `"cinematic, ultra-realistic, 8K, masterpiece, stunning"` (triggers glossy AI stock defaults).
   - [ ] Declare **1 motivated main light direction** (`"one key light from frame-left; far cheek falls into soft shadow"`), practical in-frame sources, and shadow retention (`"shadow side stays dark"`, `"half frame near-black"`, or `"NO key/fill/bounce on person"` for raw backlit outdoor phone shots).
   - [ ] Never mix competing `"soft even studio fill"` with dramatic directional lighting, and **never put LUT grades (`teal-and-orange`) inside generation prompts** (apply `.cube` LUTs in `ffmpeg`!).
2. **Micro-Clutter & Grounded Environments (`@parametricparrot1529`, `@miraflow`):**
   - [ ] Use boring, lived-in details (bare painted drywall, door trim, light switches, scuffed baseboard, folded receipt) for UGC/realism—never generic spotless designer apartments with symmetrical studio plants.
   - [ ] Keep background signage **blank pale shapes** unless explicitly quoted; render crisp UI/charts/subtitles in Antigravity code post.
3. **Material, Skin & Still-vs-Video Texture Split (`@rahamthebuilder`, `@shion_movie_creator`, `@consultinglab`):**
   - [ ] Embed physical texture in **Start Frame stills FIRST**: `"natural unretouched skin with visible pores, fine peach fuzz, slight under-eye crease, stray flyaway hairs, selective shine only where light hits"` + real material wear (`creased cotton twill, dull aged brass, matte powder coat`).
   - [ ] **Still-vs-Video Split (`@shion_movie_creator`):** Keep `matte` and clean smoothness in still prompts, **remove `low contrast`, `lifted shadows`, and `film grain` from video prompts** (otherwise night video washes grey and grain shimmers temporally)—apply unified film grain **once at the very end** in `ffmpeg` (`noise=c0s=9:c0f=t+u`).
4. **Anti-Beautify, Gaze & Biomechanical Locks:**
   - [ ] Include `"Do not beautify, rejuvenate, slim, symmetrize or reshape face"` on character stills.
   - [ ] Ban lens staring: `"Never looks at the camera lens; eyes follow [object/partner]"` (only break for deliberate fourth-wall comedy).
   - [ ] Physicalize emotion (`Cause -> Eyes move first -> Head -> Body -> Micro-breath/blink`), animate silent listeners every `2–3s`, delete `"hair"` if wearing a hat, replace `"selfie"` with `"phone propped"`, keep animal quadrupeds on four legs, and keep rigid cut-outs unbent.
5. **Positive Emptiness & Concise Tail Exclusions:**
   - [ ] On `Nano Banana` (no negative prompt box), use **positive emptiness** (`"plain light-grey seamless wall with nothing else on it"`, `"deserted morning street with zero vehicles"`).
   - [ ] On `Omni 1.2 Flash`, keep negative exclusions short and surgical (`"No music, no subtitles, no camera look, no extra people."`)—avoid 80-word ALL-CAPS synonym dumps that steal attention from action beats.

---

### 3.4 Audio Mixing, Score & Editorial Pacing

1. ***Sound Is Half Your Film* — The 4-Layer Priority Hierarchy (`@kaevonn` & `@artlist`):**
   - Never rely on Flow's raw unmixed clip audio alone (clip BGM clashes, room tones jump, peaks hit `0 dBFS`). Build a 4-tier local mix in Antigravity `ffmpeg`:
     1. **Layer 1 — Dialogue / Narration (Top Priority):** Crisp center anchor (`Lane A` extracted clean speech or `Lane B` `Gemini 3.8 TTS` `24 kHz WAV` normalized evenly across `<250w` chunks).
     2. **Layer 2 — Hard SFX & Foley:** Discrete single-event sounds (`boot crunch`, `mug clink`, `sword click` — generate/place **1 isolated cue per event**, conformed within **`≤1` frame / `16–33ms`** of visual impact).
     3. **Layer 3 — Room Tone & Ambience:** Continuous bed (`HVAC hum`, `distant wind`, `street hush`) bridging cuts—**never drop to dead digital `0` silence**, except deliberate pre-impact breath contrasts (`@madebytade`).
     4. **Layer 4 — Music Underscore (`Lyria 3.5` `4-stem` WAV):** Yielding lowest layer. Always prompt Flow video with **`"NO MUSIC, no background score"`** so `Lyria 3.5` never fights baked-in AI music.
2. **Verified Loudness, Ducking & Mastering Targets:**
   - **Master Export Loudness:** **`-14 LUFS`** integrated / **`-1.0 dBTP`** true peak (`loudnorm=I=-14:TP=-1:LRA=11` in `ffmpeg`).
   - **Lyria 3.5 Prep:** Trim `~1s` leading and `~2s` trailing silence (`silenceremove`), attenuate hot `0 dBFS` music stems down to a **`-15 to -20 dB`** underscore bed under dialogue, and mute vocal/heavy drum stems during dense exposition.
   - **Sidechain Ducking (`sidechaincompress`):** Set threshold just below quietest dialogue, reduce music an additional **`6–10 dB`** under speech (`3–6 dB` under hero SFX), with **`10–50 ms` attack**, **`100–300 ms` hold** (prevents pumping between words), and **`300–800 ms` release**. Check final bounce on headphones, phone speaker, and monitors.
3. **`0.5–1.5s` J-Cuts & L-Cuts (Sound Bridges):**
   - **J-Cut (Pre-Lap):** Bring incoming ambience, footsteps, or the next speaker's first words in **`0.5–1.5s` BEFORE** the picture cuts—priming the audience for the new location and smoothing abrupt AI visual transitions.
   - **L-Cut (Post-Lap):** Carry current dialogue **`0.5–2.0s` AFTER** cutting to a silent listener reaction, OTS angle, or product macro—essential for masking Lane B `Gemini 3.8 TTS` cuts without lip-sync exposure!
4. ***"Generate Long, Cut Short"*, Cut Hygiene & `24fps` Lock:**
   - **Never drop unedited raw AI clips onto a final timeline:** AI video frequently freezes/wobbles in the first `0.2–0.5s` and drifts in the final `0.5–1.5s`. Generate **`4–6s` clips for `2–3.5s` final screen beats** (or harvest the `1.2–2.0s` peak out of `5s` action takes) and cut **mid-motion** (hand reaching, head turning) or on **vocal phrase/music downbeats**.
   - **Multi-Shot Trim Precision:** Run `ffmpeg -i clip.mp4 -vf "scdet=t=4"` before slicing multi-beat generations so `1` stray adjacent-shot frame never bleeds across cuts.
   - **Final Unified Export (`24fps` + Grain Last):** Conform mixed frame rates (`25fps` duplicate-frame padding or `30fps` phone takes) cleanly to **`fps=24,setsar=1 -video_track_timescale 12288`** (`@shion_movie_creator`) with unified `.cube` LUT + subtle film grain (`noise=c0s=9:c0f=t+u`) applied once at export.
