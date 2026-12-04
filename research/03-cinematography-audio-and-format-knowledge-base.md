# Cinematography, Optics, Audio Mixing & Format Knowledge Base

> **Purpose:** Deep craft reference manual consolidating focal-length physics, motivated camera grammar, beat/dialogue math, anti-AI-slop lighting/material locks, 4-layer sound mixing standards, and production checklists across all 6 Format Profiles.

---

## 1. Cinematography & Optical Realism Standards

### 1.1 Focal Length, Aperture & FOV Lookup

Lock **one camera body & lens family** across every cohesive scene (`Settings` vs `Action` separation) instead of randomly changing optical physics between adjacent cuts.

| Shot Purpose | Focal Length & Approx. Horizontal FOV | Aperture Cue | Optical Behavior & Narrative Effect |
| :--- | :--- | :--- | :--- |
| **Extreme Wide / Architectural / Low POV** | `16–24mm` (`~84°–100°`) | `f/11` (deep crisp focus) | Dramatic depth expansion, strong foreground-to-horizon tension; at `20cm` off floor exaggerates vertical dominance. |
| **Natural Narrative / Walk-and-Talk** | `32–35mm` (`~63°`) | `f/4` | Documentary intimacy; holds room geography comfortably around moving speakers without wide-angle facial distortion. |
| **Standard Eye / OTS / Tabletop Hero** | `40–50mm` (`52°–47°`) | `f/4` | Honest human-eye proportion, deadpan Wes Anderson `4:3-in-16:9` symmetry, zero-distortion product geometry. |
| **Portrait Close-Up / Reaction** | `85–135mm` (`28°–18°`) | `f/1.4` | Flattering facial compression and creamy shallow-depth isolation from busy rooms. |
| **Macro Insert / Proof Shot** | `100mm Macro` | `f/2.8` | Razor-thin focal plane for condensation beads, switch clicks, eye catchlights, weave, and tactile proof. |

### 1.2 Motivated Camera Grammar (`2–3` Modifier Cap)
- **Stop Moving Your Camera Default (`@abbaskhaskhaili`, `@tudormorari`):** Unmotivated sweeping drones and creeping zooms trigger background warping and scream synthetic video. Use **`"Static, locked-off tripod, no pan, no tilt, no zoom"`** by default whenever acting, dialogue, or composition is the hero.
- **2–3 Modifiers Maximum:** Write `[Shot Size] + [Lens / Height] + [1 Motivated Move]`. Never stack `dolly + pan + orbit + rack focus` in a single `4–8s` prompt.
- **Physical Dolly vs. Optical Zoom:**
  - *Physical Dolly:* `"Level rail dolly-in over 1.2s with soft ease-in and settle; foreground table edge slides cleanly past the background"` (real 3D parallax!).
  - *Optical Zoom:* `"Fixed-tripod optical zoom from 70mm to 135mm with zero parallax shift"` (compresses space without moving camera position).
- **Prompt Camera Traps to Ban:** Never write `"shot on phone"`, `"camera operator"`, or `"FPV drone filming"` (spawns visible phones, crew members, or floating drones). Write `"phone propped on counter"`, `"light handheld sway"`, or `"no visible drone"`.
- **Change Two Things Per Cut (`@dyyhoangaiker`):** Whenever placing two shots inside one `7–10s` generation, always change **both shot size AND camera motion** (e.g., `slow dolly-in CU` → `locked-off profile MS`), keeping both shots on the **same `180°` side** of the room.
- **`180°` Screen-Side & Light-Flip Lock:** Use `frame-left` / `frame-right` (never character-relative `"his left"` in shot action lines), and **invert window/key light side (`frame-left` ↔ `frame-right`)** whenever cutting behind a character (`OTS`, `POV`, `From behind`).

---

## 2. Beat Density, Action Math & Dialogue Pacing

### 2.1 Visual Beat Budget
- **Single-Beat Rule (`3–6s`):** Maximum **`1` primary subject action + `1` camera behavior + `1` ambient environmental motion**.
- **Action Density Ceiling:** Budget roughly **`~3` words of physical action per second** (`~15` action words in `5s`; `~24` words in `8s`).
- **Frame-0 Kinetic Rule:** Open mid-motion (`"FIRST FRAME: already stepping into frame / kettle already tilted"`) to bypass `0.2–0.5s` AI startup hesitation.
- **Bounded Contact & Hands:** Keep body/weapon contact under **`0.5s`** before recoil/separation (`@code-oneshot`), never ask closed fists to open flat mid-motion (`@madebytade`), and name explicit end states (`"stops with hand resting on brass latch"`).

### 2.2 Spoken Dialogue Math (`1.5–2.8 wps`)

Reserve `~20%` of every spoken clip for pre-line eye settle (`0.3–0.5s`) and post-line reaction hold (`0.5–1.0s`). **When a line runs long, cut words—never tell the model to speak faster.**

| Clip Duration | Target Spoken Words (`~20%` Handle) | Hard Ceiling (`Omni 1.2` Lane A) | Recommended Cadence / Routing |
| :--- | :--- | :--- | :--- |
| **`4s`** | `6–8` words | `10` words | Hook question or crisp punchline (`Lane A` or `B`) |
| **`5s`** | `8–10` words | `12` words | Single reaction + concise response |
| **`6s`** | `10–12` words | `15` words | One complete conversational sentence (`2.2–2.5 wps`) |
| **`8s`** | `14–16` words | `20` words | Two short clauses or 1 line + silent reaction beat |
| **`10s`** | `18–20` words | **`≤25` words** | Maximum safe single-clip Lane A dialogue |
| **`11–15s`** | `28–32` words | `35–38` words | Bills `2x/sec`; prefer splitting into two `6–8s` clips or routing to **Lane B (`Gemini 3.8 Flash TTS`)** |

**Punctuation Law (Critical in Flow):**
- **Spoken Lines:** Colon, **NO quotes** → `@Voice: Maya says quietly: Check the back door.` *(Quotes risk burning visible subtitles into the video!)*
- **Signage / Labels:** **Inside quotes** → `A weathered sign reading "OPEN LATE".`

---

## 3. Anti-AI-Slop Visual Discipline

1. **Ban Empty Buzzwords:** Remove `"cinematic"`, `"ultra-realistic"`, `"8K"`, `"hyper-detailed"`, `"stunning"`, and `"masterpiece"`—they activate glossy CGI stock defaults.
2. **One Motivated Light Direction:** Declare **1 primary key direction** (`"warm tungsten key from frame-left; far cheek falls into soft shadow"`), real practical sources, and shadow retention (`"half the frame near-black"`). Never combine `"dramatic side light"` with `"soft even fill"`.
3. **Bake Texture Into Still Keyframes First:** Put skin pores, fine peach fuzz, slight redness, stray flyaway hairs, matte cotton creases, and dull metal wear into the **Start Frame still (`Nano Banana 2.1`)** before animating.
4. **Keep `film grain`, `low contrast`, and LUT grades OUT of Video Prompts:** Apply `.cube` color grading (`lut3d`) and unified `35mm` grain (`noise=c0s=9:c0f=t+u`) **once at the very end** in `ffmpeg`.
5. **Positive Emptiness & Short Exclusions:** In `Nano Banana`, describe empty backgrounds positively (`"deserted morning street with zero traffic"`). In `Omni 1.2 Flash`, place `1–2` tight plain-English sentences at the tail (`"Strict exclusions: no music, no captions, no camera look, no plastic skin."`).

---

## 4. 4-Layer Audio Mixing & Editorial Post Standards

Execute local finishing in Antigravity (`ffmpeg` — `0` Flow credits) rather than exporting unmixed AI clip audio:

| Layer | Priority | Technical Target & Processing Rules |
| :--- | :--- | :--- |
| **1. Dialogue / Narration** | **Highest** | Lane A clean extracted speech or Lane B `Gemini 3.8 Flash TTS` (`24 kHz mono WAV`, `<250w` chunks). Normalize evenly (`loudnorm`), apply `highpass=f=400,lowpass=f=3200` for phone/radio comms. |
| **2. Hard SFX / Foley** | **High** | Single isolated cue per physical impact (`mug clink`, `switch click`, `boot crunch`), aligned within **`±1` frame (`16–33 ms`)** of visual contact. |
| **3. Room Tone / Ambience** | **Medium** | Continuous subtle bed (`HVAC hum`, `rain`, `distant street`) bridging cuts so room tone never drops to dead digital silence (except intentional pre-impact breath pauses). |
| **4. Music (`Lyria 3.5`)** | **Lowest (Yielding)** | Always prompt Flow video with **`"NO MUSIC"`**. Trim Lyria's `~1s` head and `~2s` tail silence (`silenceremove`), drop `Other`/`Vocals` stems or attenuate **`-15 to -20 dB`** under speech, and apply **`sidechaincompress`** (`6–10 dB` duck, `10–50ms` attack, `100–300ms` hold, `300–800ms` release). |

- **Master Loudness Target:** **`-14.0 LUFS`** integrated · **`-1.0 dBTP`** true peak (`loudnorm=I=-14:TP=-1.0:LRA=11`).
- **Sound Bridges:** Use **`0.5–1.5s` J-cuts** (audio pre-laps incoming cut) and **`0.5–2.0s` L-cuts** (audio carries over silent listener/OTS/insert) to glue AI cuts and mask Lane B dialogue edits.
- **Cut Hygiene & Frame-Rate Lock:** Run `scdet=t=4` before slicing multi-beat clips, trim `0.2–0.5s` startup/tail instability (`"Generate Long, Cut Short"`), cut mid-motion, and normalize final export to **`fps=24,setsar=1 -video_track_timescale 12288`**.

---

## 5. Production Checklists by Format Profile (6 Archetypes)

### Profile 1 — UGC / Talking-Head (`9:16`)
- Keep vital faces/text inside safe zone (clear **top `14%`**, **bottom `35%`**, **`6%` sides**); cut every `2–4s` with **`90%` B-roll/demo / `10%` talking head**.
- Use `@parametricparrot1529` iPhone prompt (`auto exposure, overcast window side light, boring room`; ban `DSLR/8K/portrait mode`; use `"phone propped"` instead of `"selfie"`).
- Hold large rigid props (`bottle/jar`), never tiny foil packets; disclose AIGC and avoid deceptive medical/before-after testimonial claims.

### Profile 2 — Product Commercial (`16:9` / `9:16`)
- Build `16:9` **Product Reference Board** audited `1:1` against real SKU photos (`"Do not redesign logos"`).
- Use Antigravity `Blender`/`Three.js` (`0 cr`) for clean orbital previz/spins; keep fingers off labels; limit rotations to `90°` swings; fix final-second OLED/label text via `Nano Banana 2.1` + Pillow bounding-box paste-back.
- Drive cut timing from Lane B `Gemini 3.8 TTS` VO + macro foley + `Lyria 3.5` 3-marker bed.

### Profile 3 — Narrative / K-Drama / Sitcom (`16:9` / `9:16`)
- Maintain separate front and reverse-angle empty room plates (`1 plate = 1 direction`), explicit `LEFT`/`RIGHT` wall map, and `180°` axis lock.
- Generate **state-variant character sheets** whenever rain, mud, tears, or damage persist across cuts; animate silent listeners (`blink every 2–3s`, swallow, weight shift).
- For vertical shorts/K-drama cold opens, hook `0–3s` *in medias res* with an optional `8x` reverse rewind (`select='not(mod(n,8))',reverse`).

### Profile 4 — Stylized / Anime / Deadpan Symmetry (`16:9` or `4:3`-in-`16:9`)
- Lock strict **Material/Medium Fence** (ban `"photoreal, 3D, volumetric, depth of field"` on 2D cel; attach `60:30:10` hex palette colors directly to nouns).
- Run Duo Contrast Matrix + fuse two-shots in `Nano Banana 2.1` first; close fists (`"never open flat"`); keep cut-out/miniature props rigid; composite magic glows/impacts and grain in `ffmpeg` post.
- Build **voice-first animatic** from `Gemini 3.8 TTS` WAVs (including Japanese/non-English) and route dialogue through Lane B (`OTS`, shadowed jaws, eye ECUs, silent telepathy).

### Profile 5 — Faceless / Explainer (`16:9` `8–10m` / `9:16` `30s`)
- Enforce a **Chapter 1 Quality & Cost Gate** before batching downstream clips; use `Veo 3.1 Lite` (`10 cr`) + Antigravity `ffmpeg zoompan` (`0 cr`) for establishing visuals.
- Lock **1 Narrator Voice (`Gemini 3.8 Flash TTS`, `120–150 wpm`, `<250w` chunks)** across the entire series.
- Keep **all text, labels, charts, and captions OUT of Flow**—render crisp vector SVG/HTML/Three.js overlays in Antigravity (`x 8–88%`, `labels y 12–60%`, `captions y 68–78%`, graphics leading VO by `3` frames).

### Profile 6 — Music Video / Rhythmic Grid Collage (`16:9` / `9:16`)
- Lock BPM/structure in **`Lyria 3.5` (`flowmusic.app`) first**, export **4 stems**, and build an Antigravity `0`-credit colored-block **Layout Card MP4** (`top 11.5%, bottom 8.3%, left 3.7%, right 2.7%, ~2.3% gaps`).
- Generate `25` distinct cyclorama poses, animate static (`"Camera does not move."`) at **`360p x1`** (`640x360` matches/exceeds cell pixels!), isolate the **lead-vocal stem** onto `~8` tight ECU face cells (`ONE MOUTH ONLY`), and upscale ONLY full-frame opener/finale clips to `1080p`.
