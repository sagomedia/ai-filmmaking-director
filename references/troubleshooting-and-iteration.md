# Human-Like Critique, Failure Diagnosis & V2 Improvisation Playbook

> **Role in `ai-filmmaking-director`:** Load this playbook whenever the user returns with a generated still, character sheet, `360p`/`720p` Flow draft clip, `Gemini 3.8 TTS` WAV, `Lyria 3.5` music track, or subjective critique notes—and before recommending any re-roll, edit, upscale, or mechanism pivot.

---

## 0. Cross-File Stack & Mechanism Reference

Every diagnostic and recovery recipe below runs strictly on the user's real 4-tool stack:

1. **Antigravity (`$0` / `0` Flow Credits):** `generate_image` (up to 3 `ImagePaths`), `view_file` (inspect images, `.mp4`/`.mov` video, `.wav`/`.mp3` audio up to 100 MB), Python (`PyAV`/`av`, `Pillow`, `playwright`), and on-demand local `ffmpeg` / headless `blender` (`sudo apt-get install -y ffmpeg blender`).
2. **Google Flow (`flow.google.com`):** `Nano Banana 2.1` / `Pro` / `2 Lite` (0 video credits; rolling 24h image quota), `Gemini Omni 1.2 Flash` (`360p` 1 cr/s, `720p` 3 cr/s `≤10s`, **2x rate at `11–15s`**, `1080p` upscale `0 cr` `≤10s` on Plus/Pro/Ultra, `4K` Ultra-only `50 cr`; **`x1` output count**), and `Veo 3.1 Lite` (`4s/6s/8s` `720p`, `10 cr` flat / `5 cr` Ultra; `Ingredients` `8s` only). *(Never route to retired `Veo 3.1 Fast/Quality`, `Omni 1.1`, or `Veo Extend`.)*
3. **Google AI Studio:** `Gemini 3.8 Flash TTS` / `Flash-Lite TTS` (verbatim `text`, short 2–5 word `speech_metadata.style`, English `<angle-bracket>` vocal tags, `|backchannel|` pipes, `/IPA/`, `Voice Design` / `Voice Remixing` / 30s consented `Voice Replication`, `24 kHz mono WAV`).
4. **Google Flow Music (`flowmusic.app`):** `Lyria 3.5` (3-marker brief, `Instrumental` toggle + `"Instrumental only, no vocals. Leave room for narration."`, 4-stem export, `Compose`/`Replace`/`Extend`/`Cover`).

**Shared Mechanisms (`#1`–`#7`):**
- **`#1`** Kaye-Style Multi-Beat Scripted Scene (`Ingredients` + `Extend`/Cut Seams)
- **`#2`** Single-Job Reference + Multi-Shot Continuity System ("One Face, 20 Shots")
- **`#3`** First-Frame → Last-Frame Keyframe Interpolation & Match/Hidden-Cut Transitions (`Frames`)
- **`#4`** Previz Lock — 3D Greybox & Phone-Camera Motion Reference (`Antigravity → Flow`)
- **`#5`** Contact-Sheet, Grid-Collage & Wardrobe Board Method (`generate_image` / `Nano Banana` → `Omni`)
- **`#6`** Two-Lane Voice-First Casting & Lip-Sync / Audio Architecture (`Flow @Voice` + `Gemini 3.8 TTS` + `Lyria 3.5`)
- **`#7`** Circular Draft → Surgical `Video Edit` → Upscale Workflow

---

## 1. The Director's Critique & V2 Improvisation Protocol

Never blindly regenerate a failing prompt with extra praise adjectives (`"more cinematic, hyper-realistic, fix hands"`). Every time the user returns with an asset or draft clip, execute this **5-Step Director Loop**:

```text
[Step 1: Inspect & Forensics] ──▶ [Step 2: Lock What Worked] ──▶ [Step 3: Isolate 1 Root Cause]
                                                                               │
[Step 5: V1→V2 Diff + Handoff Card] ◀── [Step 4: Choose Fix Path & 2-Attempt Gate] ◀──┘
```

### Step 1: Inspect & Verify (`view_file` + Zero-Credit Local Forensics)

1. **Direct Inspection (`view_file`):** Inspect returned stills, `.mp4` drafts, or `.wav` tracks directly.
2. **Two-Pass Silent & Audio-Only Audit (`moitoxin.in`):**
   - **Pass A (Muted Visual Audit):** Watch for identity drift, `180°` screen-direction flips, prop/person count creep, rubbery physics, background wall mismatches, and frame `0.0–0.4s` startup freeze or tail melt (`last 0.5–1.5s`).
   - **Pass B (Eyes-Closed Audio Audit):** Listen for robotic default timbre, rushed `>2.5 wps` lip-sync clipping, accidental BGM inside Flow video, `~290-word` TTS booth shifts, speaker bleed on turn 3+, `~45ms/frame` drift after `Video Edit`, or `10–20ms` TTS crackles.
3. **Run Local Antigravity Forensics (`0` Flow Credits) Before Any Re-Roll:**
   Use `ffmpeg` (if installed via `sudo apt-get install -y ffmpeg`) or pre-installed Python `av` (`PyAV`) + `Pillow`:

```bash
# 1) Binary Drift Check (mikesoops): stack approved char sheet above 6 evenly spaced draft frames
#    Reject immediately if face/hair/silhouette drifted, even if motion looks great.
python3 - <<'PY'
import av
from PIL import Image

sheet = Image.open("assets/char_maya_sheet.png").convert("RGB")
container = av.open("drafts/v1_draft.mp4")
frames = [f.to_image() for f in container.decode(video=0)]
idxs = [int(i * (len(frames) - 1) / 5) for i in range(6)]
w, h = 480, int(480 * frames[0].height / frames[0].width)
strip = Image.new("RGB", (w * 3, h * 2))
for k, idx in enumerate(idxs):
    strip.paste(frames[idx].resize((w, h)), ((k % 3) * w, (k // 3) * h))
sheet_scaled = sheet.resize((w * 3, int(w * 3 * sheet.height / sheet.width)))
out = Image.new("RGB", (w * 3, sheet_scaled.height + strip.height))
out.paste(sheet_scaled, (0, 0))
out.paste(strip, (0, sheet_scaled.height))
out.save("qc/binary_drift_check.jpg", quality=92)
PY

# 2) 12-Frame Previz Motion-Leak Strip (SuccessWiki / Outlier Ideas, Mechanism #4)
ffmpeg -i previz_blockout.mp4 -i drafts/v1_draft.mp4 -filter_complex \
  "[0:v]fps=24,select='not(mod(n,16))',scale=320:-1,tile=12x1[top]; \
   [1:v]fps=24,select='not(mod(n,16))',scale=320:-1,tile=12x1[bot]; \
   [top][bot]vstack" -frames:v 1 qc/motion_leak_strip.jpg

# 3) Locked-Camera Pixel Alignment Overlay (abbaskhaskhaili, <=1-2px drift tolerance)
python3 - <<'PY'
from PIL import Image
a = Image.open("master_frame.png").convert("RGB")
b = Image.open("edited_frame.png").convert("RGB").resize(a.size)
Image.blend(a, b, 0.5).save("qc/pixel_align_50pct.png")
PY

# 4) Exact Cut-Frame Detector (shion_movie_creator): catch stray 1-frame bleeds before trimming
ffmpeg -i drafts/v1_draft.mp4 -vf "scdet=t=4,showinfo" -f null - 2>&1 | grep -E "pts_time|lavfi.scd"
```

### Step 2: Lock What Worked (Never Throw Away Good Footage)

Before editing a single word of the prompt, explicitly list:
- **Approved Anchors:** What stayed rock-solid? (e.g., *"Maya's face/knitwear matched sheet, kitchen LEFT/RIGHT doorway map held, fridge hum audio felt real."*).
- **Harvestable Window (`"Generate Long, Cut Short"` & Frankenstein Splicing):**
  - If seconds `0.5–5.5s` are gold and only `0.0–0.4s` froze or `6.5–8.0s` drifted, **do NOT regenerate**—trim cleanly in `ffmpeg` (`-ss 0.4 -to 5.5`) or click **`Save frame`** in Flow at `5.4s` to finish the last 2.5s cleanly in `Frames`!
  - If Take 1 nailed the opening `0–4s` and Take 2 nailed the reaction `4–8s`, plan a mid-action splice or reaction cut in `ffmpeg` instead of chasing one magical `10/10` single roll.

### Step 3: Isolate the Single Root Cause (The 5-Layer Diagnostic Ladder)

Never change lighting, camera, wardrobe, and dialogue all at once. Map the primary failure to **one** root layer:

| Layer | Symptom Signature | True Root Cause |
|---|---|---|
| **1. Space / Blocking** | Camera ignored dolly/orbit, crossed `180°` line, wrong wall behind subject | Prompt tried to invent 3D camera path or reverse wall without `Frames` (`#3`), `3D/Phone Previz` (`#4`), or a reverse-angle location plate (`#2`). |
| **2. Identity / Props** | Face drift, twin cloning, cat turns bipedal, wet hair resets dry, extra cups | Conflicting face panels on sheet (`#5`), prose repeating/fighting sheet traits (`#2`), missing state-variant still, or vague nouns/counts. |
| **3. Performance / Physics** | Glassy stare, startup freeze, rubber paper/hands, setup ate climax | Emotion labels (`"angry"`) instead of `Cause → Physiology` (`#1`), empty frame `0`, complex finger/grapple physics `>0.5s`, or bloated intro word count. |
| **4. Localized Detail / Look** | Plastic AI skin, garbled sign/label, stray prop, washed-out night greys | Plastic Start Frame (`Nano Banana` missing `LOOK` block), wrong quote/colon syntax, `film grain`/`low contrast` inside video prompt, or missing `Mask` still edit. |
| **5. Audio / Voice / Sync** | Default voice, rushed words, `~290w` loudness jump, music over VO, edit drift | Unconditioned `@Voice`, `>2.5 wps`, long `TTS` chunks/`Audio Profile` bloat, missing `"No music"` in Flow video, or `>3` `Video Edit` turns (`~45ms/frame` drift). |

### Step 4: Choose Fix Path & Enforce the Two-Attempt Rule

- Select the lowest-credit fix path from **Section 2** (`Local 0-cr` → `Nano Banana Still` → `Omni Video Edit` → `360p x1 Re-Roll` → `Mechanism Pivot`).
- **The Two-Attempt Rule (`steadyframez` / `aimagicwithnaveed` / `madebytade`):**
  - **Attempt 1 (`V1`):** Baseline draft at `x1` (`Omni 360p` `1 cr/s` or `Veo 3.1 Lite 720p` `10 cr` flat).
  - **Attempt 2 (`V2`):** Single-lever targeted edit or prompt correction.
  - **After 2 Failed Rolls — HARD STOP:** **NEVER roll V3 with the same mechanism.** Execute a **Mechanism Pivot**:
    - Failed `Ingredients` camera/blocking → Pivot to **`#4` Antigravity 3D/Phone Previz** or **`#3` `Nano Banana` Start+End `Frames`**.
    - Failed multi-character bleed → Pivot to **`#5` `Nano Banana 2.1` fused Start Frame** → **`#3` `Frames`**.
    - Failed on-camera lip-sync / accent / multi-speaker → Pivot to **`#6` Lane B (`Gemini 3.8 TTS` + `"No dialogue"` OTS/cutaway/insert)**.
    - Failed `11–15s` multi-beat implosion → Split into two `4–6s` single-beat clips joined by **`#3` Match/Hidden Cut** or `Save frame`.
- **Anti-Waste Upscale Law:** Never upscale (`1080p`/`4K`) a clip with bad motion, morphed hands, wrong labels, or drifted faces—upscaling sharpens artifacts without fixing geometry.

### Step 5: Present the V1 → V2 Diff & Standardized Handoff Card

Always show the user a concise **V1 → V2 Diff** before giving the next card:

```markdown
### V1 → V2 Director Critique & Diff
- **Locked (Keep):** <exact elements from V1 that passed inspection>
- **Single Root Cause:** <1 diagnosed layer & cause from Section 3>
- **Fix Path Chosen:** <Path A/B/C/D/E + credit impact>
- **Exact V1 → V2 Diff:**
  - *Removed/Changed:* `<old phrasing or workflow step>`
  - *Added/Locked:* `<exact new phrasing, mode, or local script>`
```

Then immediately issue **ONE** Standardized Handoff Card (`Tool & Workspace`, `Model & Mode`, `Exact Settings`, `Reference Slots`, `Copy-Paste Prompt`, `Credit/Quota Tier`, `3-Point Quality Gate`, `Return Instruction`).

---

## 2. Edit vs. Re-Roll vs. Mechanism-Pivot Decision Rule (Credit-Saving Matrix)

```text
Does a local ffmpeg / Pillow / PyAV edit fix it (trim, crop, 18° Dutch, speed, audio sync, text paste-back)?
  ├─ YES ──▶ [PATH A: Local Antigravity Fix] (0 Flow credits)
  └─ NO  ──▶ Is the defect purely in the opening look, skin texture, static framing, label, or start/end still?
               ├─ YES ──▶ [PATH B: Nano Banana 2.1 Still Fix -> Omni Frames] (0 video cr to fix still; 1 cr/s 360p)
               └─ NO  ──▶ Do motion, blocking & faces mostly work, AND is the clip un-extended, static/calm (for Camera/Relight), and <=3 edit turns?
                            ├─ YES ──▶ [PATH C: Omni 1.2 Flash Video Edit] (1 cr/s @ 360p)
                            └─ NO  ──▶ Have we already tried 2 video rolls on this shot?
                                         ├─ NO  ──▶ [PATH D: 360p x1 Prompt Re-Roll or Veo 3.1 Lite] (1 cr/s or 10 cr flat)
                                         └─ YES ──▶ [PATH E: MANDATORY MECHANISM PIVOT] (#3 Frames / #4 Previz / #6 Lane B)
```

| Path | Exact Tools & Mode | Credit / Quota Cost | Use ONLY When | Hard Reject / Gotcha Rules |
|---|---|---|---|---|
| **Path A: Local Zero-Credit Fix** | **Antigravity** (`ffmpeg`, `PyAV`, `Pillow`, `Three.js`) | **`0` Flow video credits**, **`0` Flow image quota** | Dead `0.2–0.5s` start freeze or `0.5–1.5s` tail drift; Dutch angle (`18°` rotate + `160%` crop); slightly loose Full Body; `1.0x–1.6x` beat sync; `~45ms` edit audio slip; phone/radio EQ; `Lyria 3.5` silence trim & `-14 LUFS` ducking; poster/fascia **bounding-box paste-back**; `.cube` LUT + `noise` grain; Frankenstein two-take splice. | Cannot invent new unseen limbs, fix melted mid-clip faces, or change 3D perspective on a 2D frame. |
| **Path B: Still Fix → Re-Animate** | **`generate_image`** (`0` Flow quota, ≤3 refs) or **Flow `Nano Banana 2.1`** (`Mask/Ink Edit`) → **`Omni 1.2 Flash` `Frames`** (or `Veo 3.1 Lite`) | **Still:** `0` video credits (`400–1,000/day` `2.1` pool; `20–500/day` `Pro`).<br>**Animate:** `1 cr/s` @ `360p` (`x1`). | Video inherited plastic skin from Start Still; background sign/logo warped; character's wet/injured state snapped back dry; Start & End frames differed too much (re-derive End from Start); duo characters bled (`nyanyanrin` fused Start Still); wrong garment on charcoal sheet. | Protect `Nano Banana Pro` quota strictly for `4–5` chars, `3` style refs, or dense typography; use `Nano Banana 2.1` Mask edit for localized fixes (`"Change ONLY X. Keep everything else identical."`). Never use `2 Lite` for multi-ref/multi-turn edits. |
| **Path C: Surgical `Video Edit`** | **Flow `Omni 1.2 Flash` → `Video Edit` / `Materials`** (`⋮ → Add to prompt`) | **`1 cr/s`** @ `360p` (`10 cr` / 10s); **`3 cr/s`** @ `720p`; **`2x` rate** on `11–15s`! | Motion, physics, blocking & faces already work, and you need ONE surgical swap: relighting, weather, background wall swap, single object `Insert`/`Remove`, calm-shot `Camera` change, or `16:9` → `9:16` reframe. | **4 HARD BLOCKS:**<br>1. **`Insert`/`Remove`/`Camera` CANNOT run on an already-extended clip!**<br>2. **Max 1–3 conversational turns** (`~45ms`/1-frame audio drift per edit pass; unmentioned bugs persist).<br>3. `Camera`/`Relight` fails on fast/multi-cut clips—use only on **calm single shots** (stack `Relight` first → `Angle` second).<br>4. Uploaded (non-Flow) videos blocked in **EEA/UK/CH**; **NO dialogue dubbing/voice editing**. |
| **Path D: `360p x1` Re-Roll / `Veo 3.1 Lite`** | **Flow `Omni 1.2 Flash` (`360p`, `x1`)** OR **`Veo 3.1 Lite` (`4/6/8s` `720p`)** | `Omni`: **`1 cr/s`** (`≤10s`);<br>`Veo 3.1 Lite`: **`10 cr` flat** (`5 cr` Ultra) | Attempt 1 → Attempt 2 ONLY when base physics, `180°` screen geography, bipedal cat anatomy, or spoken `wps` cadence broke in ways `Video Edit` cannot patch. Use `Veo 3.1 Lite` for static/single-action `4/6/8s` B-roll (`2.4x` cheaper than `8s` Omni `720p`). | **Always flip `x2` → `x1`.** Keep duration **`≤10s`** (seconds `11–15` double cost!). Never do a 3rd prompt re-roll without pivoting mechanism. |
| **Path E: Mechanism Pivot** | Switch `#1/#2` ↔ **`#3` `Frames`** / **`#4` 3D or Phone Previz** / **`#5` Sheet Fix** / **`#6` Lane B TTS** | `0` previz credits + **`1 cr/s`** (`360p x1`) | **Triggered automatically after 2 failed prompt rolls** OR immediately when: complex camera orbits fail (`→ #4`), multi-character action melts (`→ #5` fused still + `#3` `Frames`), non-English/fast/3-speaker dialogue garbles (`→ #6` Lane B + OTS/insert), or `15s` multi-beat prompts collapse (`→` two `5–8s` `#3` clips). | Requires updating the project's shot manifest (`project_bible/`) so downstream clips inherit the new reference/audio plan cleanly. |

---

## 3. Comprehensive Failure Diagnosis → Single-Lever Fix Matrix (20 Failure Modes)

| # | Failure Mode & Symptom | Verified Root Cause | Single-Lever Fix (Exact Prompt Diff / Tool Action) | Path & Credit Rule |
|---|---|---|---|---|
| **1** | **Face / Character Drift Across Shots** *(face morphs mid-clip, ages, beautifies, or looks like a stranger on reverse angles)* | Multiple face angles fighting inside one sheet (Panel 1 full-body vs portrait mismatch); repeating sheet hair/eye traits in video text; >3 `Extend` hops (only looks back `10s`); missing rear/antagonist sheet (`madebytade`). | Run **Binary Drift Check** (`sheet + 6 frames`). Rebuild 3-panel `#D9D9D9` sheet with **ONE face only** (crop/paint Panel 1 headless neck-down + Front ECU + 90° Profile + Back view) + `parametricparrot` anti-beautify lock (`"Do not beautify, slim, or reshape"`). In `Ingredients`, delete prose describing traits already in the sheet; attach antagonist sheet on *every* villain shot; cut instead of extending `>3` times. | **Path B / #2 + #5** (`0` video cr via `generate_image` or `Nano Banana 2.1`) |
| **2** | **Creature / Non-Human Anthropomorphism** *(cat walks upright on two legs, grows human fingers; snowmen get Pixar eyes/mouths)* | Character sheet showed animal standing upright (`tudormorari`), or prompt lacked explicit biomechanics & material boundaries (`Kaye & Bob`, `lori_creatives`). | Re-generate animal sheet sitting/standing on **all 4 legs** on seamless white/grey. Add verbatim lock: `"Real cat anatomy and proportions, four legs, moves ONLY on all four paws, NEVER bipedal, NO human arms, NO human hands, NO fingers."` For animated objects/snowmen, enforce practical-effects lock: `"coal-lump eyes, carrot nose, NO cartoon face, NO moving mouth."` | **Path B / D** (`#1` / `#2`, `360p x1`) |
| **3** | **Wardrobe / Color Bleed & Dry-State Reset** *(two characters swap outfits/hair; charcoal underwear leaks; wet/paint-soaked hair snaps dry)* | Two characters share overlapping colors/silhouettes (`nyanyanrin`); garment boundary left unnamed on charcoal base (`consultinglab`); dry master sheet overrides `"hair is wet"` text (`shion`); loose palette color stains architecture (`alpius`). | Build **Duo Contrast Matrix** (`Silhouette \| Primary Hex \| Material`) + fuse two-shots into one `Nano Banana 2.1` Start Frame before animating. Name every garment edge (`"top ends at hip, trousers reach ankle; nothing of grey base remains"`). **For wet/injured/paint states:** edit master sheet in `Nano Banana 2.1` into a **state-variant sheet** and swap it in! Always attach colors to nouns (`"crimson scarf"`, never `"palette: crimson"`). | **Path B / #5 + #2** (`Nano Banana 2.1` `0` video cr → `Frames`) |
| **4** | **Extra People, Duplicate Props & Crowd Cloning** *(two heroes appear, wedding guests clone the bride's face, extra matcha cups spawn)* | Swapping entity nouns (`"the woman"` → `"she"` → `"the customer"`) spawns duplicates (`alpius`); text-prompting `"200 guests"` borrows lead faces (`dyyhoangaiker`); unbounded prop phrasing (`kaye`). | Build **Pre-Prompt Entity Ledger** with **one verbatim phrase** per entity + **Exact Counts** (`"Count of people: 2. Count of iced matcha cups: 1."`). Paint crowds directly into the empty wide Location Plate (`"200 seated guests in pastel suits, nobody in white gown or black tux"`). | **Path B / D** (`#2`, `360p x1`) |
| **5** | **Room Geography Flip (`180°` Axis Violation & Mirror/Wall Swap)** *(characters swap screen sides across cuts, OTS shows wrong wall/light, mirrors invent faces)* | Asking one generation to cut across the `180°` line without a reverse plate (`shion`); mixing character-left with `frame-left`; forgetting to flip window light side on OTS/rear views (`learnwithkayo`); mirrors in frame (`dyyhoangaiker`). | Separate compass `ROOM LAYOUT` from camera-relative **`frame-left` / `frame-right`** inside every `SHOT` (`"Maya stays frame-left facing right; camera never crosses axis"`). Generate a **dedicated opposite-wall plate** in `Nano Banana 2.1` (`1 plate = 1 camera direction per clip`), flip `"light from window wall at frame-right"` on reverse/OTS shots, and ban mirrors (`"matte surfaces, no reflections"`). | **Path B / E** (`#2` + `#3` split clips) |
| **6** | **Morphing Mid-Action & Body-Contact Limb Fusion** *(6 fingers when opening fist, tangled grappling arms, rigid box car, tiny props melting)* | Body/weapon contact `>0.5s` (`code-oneshot`); asking a closed fist to open flat (`madebytade`); tiny operated props like pocket tins (`alpius`); over-detailed rigid vehicle blocks (`cosmicbison1038`); overloading `3–4s` clips with `>1` action. | Enforce **`<=0.5s` contact budget** + causal chain (`contact → recoil → aftermath`) and `"neither fighter waits"`. Keep hands closed/gripping (`"fist tightens and eases without opening flat"`); use **large rigid held props** (`mug`, `bottle`, `emerald box with crimson ribbon`). Replace vehicle blockouts with a **floating red proxy sphere** (`#4`), cap fragile hand/action clips at **`3–4s`**, and apply `boyp` **asymmetric mannequin previz** (orange right arm / teal left arm, separate black & white sheets) for complex fights. | **Path D → E** (`#4` Previz Lock or `3–4s` `#3` `Frames`) |
| **7** | **AI Plastic Skin, Glossy Lighting & Washed-Out Night** *(waxy airbrushed faces, sterile studio sheen, muddy grey night shadows)* | Buzzwords (`"cinematic, 8K, ultra-realistic"`) trigger stock gloss; Start Frame already has smooth plastic skin (`rahamthebuilder`); competing `"soft even light"` cancels side light; putting `low contrast`/`lifted shadows`/`film grain` in **video** prompts washes blacks and causes temporal shimmer (`shion`). | Delete all buzzwords. Put `rahamthebuilder`'s 3-line `LOOK` block (`"Light from one side... Skin with pores, unretouched, slight shine where light hits. Fine film grain."`) **into the Start Still first** (`Nano Banana 2.1` / `generate_image`). For raw UGC, open with `"Create one raw, believable iPhone photo"` + `"boring room, overcast side window, no portrait mode, no HDR"`. Remove `low contrast` / `lifted shadows` / `film grain` from video prompts; enforce `"half the frame stays near-black"`; add `.cube` LUT + `noise=c0s=9:c0f=t+u` in **`ffmpeg` post**. | **Path B + Path A** (`Nano Banana` still + `ffmpeg` post) |
| **8** | **Camera Refusing to Hold Still, Ignored Moves, or Melted Cuts** *(unwanted creeping zoom, random cuts, two shots blending into one, literal floating phone/drone)* | Omitting `"Static, locked-off"` lets Omni invent motion; stacking `>3` camera modifiers averages into mush (`aiprocinematography`); copying sheet pose; adjacent cuts sharing both size + move melt together (`dyyhoangaiker`); `"FPV drone"` / `"shot on phone"` spawns visible drones/phones; dramatic extreme angles drift (`abbaskhaskhaili`). | Put **Camera first** (`"Single continuous shot, no cuts, completely static locked-off tripod"` OR max 1 clear move / `2–3` modifiers). In multi-shot clips, **Change Two Things Per Cut** (both size AND move). Replace `"FPV drone"` with `"no visible drone"` and `"shot on phone"` with `"phone propped on counter"` or `"light handheld sway"`. Pick eye-level `45%` horizon frames for static timelapses; run Dutch angles (`18°` + `160%` scale) in `ffmpeg` (`0 cr`); pivot stubborn orbits to **`#4` Blender/Three.js Previz**. | **Path A / C / E** (`0 cr` `ffmpeg`, calm `Video Edit Camera`, or `#4`) |
| **9** | **Start/End Frame Teleporting, Cross-Fade Morph & Frame-0 Freeze** *(clip sits frozen 0.4s then cross-fades at 9.5s; setup eats payoff)* | Start & End frames in `Frames` have incompatible camera geometry (`moitoxin`, `madebytade`); character starts motionless (`tudormorari`); prompt spends 2/3 of words on intro (`dyyhoangaiker` proportional screen-time bug). | **Always generate End Frame by editing Start Frame** in `Nano Banana 2.1` (keep camera/horizon locked); if camera jumps radically, drop End Frame (`Frames` First-Only + action prose) or cut on an editorial seam in `Scenebuilder`/`ffmpeg`. Add `FIRST FRAME: already moving (no empty hold)`, balance word count to duration with hard phase end-times (`"pickup over by 0:05"`), and trim `0.2–0.5s` intro wobble in `ffmpeg`. | **Path B / A / D** (`#3` `Frames` + `ffmpeg` trim) |
| **10** | **Text, Signage, Product Label & UI Warping** *(gibberish shop signs, backwards bottle labels, soft 104-dpi edited posters, badge color shift)* | Unquoted signage text (`AI Flow Matrix`); `"selfie camera"` mirrors labels (`alpius`); fast-moving tiny logos; AI image editors downgrading resolution and subtly recoloring badges (`edittextimage`). | Put **exact on-screen signage in `"quotation marks"`** AND name/blank background signs (`"blank pale signboard"`). Never write `"selfie camera"`—write `"phone propped on table"`. Keep moving logos slow/brief (`1.5–4s`) or lock via real product photo in `Nano Banana Pro` (`2K`). For poster/UI repairs, fix text in `Nano Banana 2.1/Pro`, audit 1:1 with `view_file`, and run **Antigravity Pillow bounding-box paste-back** onto the full-res master (`0` video cr), or render crisp UI/captions in HTML/Pillow + `ffmpeg`. | **Path B + Path A** (`Nano Banana` + Pillow paste-back) |
| **11** | **Reference Leakage (Studio Grey, Grid Lines, Clay Surfaces & Stiff Proxy Motion)** *(3-panel grid or 8-panel storyboard borders appear on screen; actors move like stiff Blender boxes)* | Attached sheet/storyboard/greybox without explicit **Reference Firewall** (`kaye`, `morphic`, `riemann_sloth`); animated Blender limbs leaking robotic stiffness (`lundstrom`). | Open prompt with strict **Reference Firewall**: `"Use Image 1 ONLY as a spatial/composition guide (or identity/outfit only); ignore its grid borders, captions, plain `#D9D9D9` backdrop, and flat studio light. Relight to [scene]."`. In `#4` 3D previz, use **gliding capsules/red spheres** (never stiff limb rigs), write **Line 1 override** (`"NEVER copy stiff block speed"`), restyle Frame 0 via `Nano Banana`, and check with the **12-Frame Motion-Leak Strip**. | **Path D / B** (`#4` + `#5` firewalls) |
| **12** | **Extended-Clip `Video Edit` Lockout** *(Flow blocks `Insert`, `Remove`, or `Camera` edit on an `Extend`ed clip)* | Official Google Flow constraint (`Help 16935718`): **`Insert`, `Remove`, and `Camera` modes cannot be applied to a clip that has already been extended**. | **Never extend before finishing object/camera edits.** When already locked out: (a) revert to the pre-extended `History` version (`Save to Project`), apply `Video Edit`, *then* `Extend`; OR (b) trim the target `≤10s` segment cleanly in `ffmpeg`, edit the extracted keyframe in `Nano Banana 2.1`, and re-animate via `Frames` (`1 cr/s` `360p`). | **Path C (History Revert) or Path B** (`Nano Banana` → `#3`) |
| **13** | **Dialogue Garble, Chipmunk Rush, Burned Subtitles & Lip-Sync Desync** *(words cut off, fast gibberish, auto-captions burned into video, wrong speaker moves lips)* | Exceeding `2.2–2.5 wps` word budget (`~14–16w` in `8s`, `~18–20w` in `10s`); putting spoken words inside `"quotes"` triggers burned subtitles (`ViralDNA`); non-English on-camera speech (`Omni` only evaluates English); multiple faces in frame without mouth lock (`adrenal36`). | Cut words (never squeeze speed): `4s ≤ 8w`, `6s ≤ 12w`, `8s ≤ 16w`, `10s ≤ 20w`. Format spoken lines with **colons and NO quotes** (`Maya says: Wait—is that mine?`) + `"No subtitles, no on-screen captions"`. Add **`CRITICAL — ONE MOUTH ONLY: only [Name]'s lips move`**. For non-English, rapid banter, or exact acting, pivot to **`#6` Lane B (`Gemini 3.8 TTS` WAV + `"No dialogue"` OTS/insert/cutaway)**. | **Path D → Path E (`#6` Lane B Pivot)** |
| **14** | **Repetitive Identical / Robotic Default Voices & Glassy Stare** *(every ad/film has the exact same bland Flow or AI Studio preset voice and dead eyes)* | Prompting Omni speech without `@Voice` / `Create New Voice`; relying on unmodified `Puck`/`Zephyr`/`Kore`; pasting legacy `3.1` `[brackets]` or `"Audio Profile"` blocks into `3.8 TTS`; prompting emotion labels (`"angry"`) instead of intention. | **Lane A (Flow):** Build `Create New Voice` (distinct `Base Voice` + vivid `Voice Performance` timbre/accent) bound to a Character Card (`@Voice: Name`). **Lane B (`Gemini 3.8 TTS`):** Build custom `Voice Design` / `2,000+ Library` / `Voice Remixing` persona once (`store=True`), use **short 2–5 word `speech_metadata.style`**, English **`<angle-bracket>` tags** (`<laugh>`, `<sigh>`, `<short pause>`), `\|backchannel\|`, and **delete `Audio Profile` blocks**. Animate eyes with `Tig Acting Task` (`eyes → head → body`, `"no doll eyes"`, animate silent listener blinks). | **#6 + #1** (`0` video cr for TTS persona rebuild) |
| **15** | **TTS Chunk Volume Shifts, Line-5 Speaker Bleed & Audio Crackles** *(narrator tone/volume jumps ~2 dB mid-read; Speaker A turns into Speaker B at turn 3; 10–20ms glitches)* | `Gemini 3.8 TTS` silently splits requests at `~290 words` re-anchoring only on text (`Forum #186103`); `6–11` turn 2-speaker requests suffer position-dependent carry-over around line 5 (`Forum #199715`, `#199114`); custom `voice_...` IDs don't share one multi-speaker API call cleanly. | Cap every TTS generation at **`<250 words` and `<30s` (`2–4` turns max)**. For custom `Voice Design` characters or `3+` speakers, render **single-speaker turns separately** (`voice_...` persisted `store=True`, 1-yr TTL vs 7-day `voicekey_`) and stitch/overlap in `ffmpeg` with `loudnorm=I=-16` + continuous room tone. Always audit `.wav` via `view_file` for `10–20ms` dropouts before picture assembly. | **Path A / #6** (`ffmpeg` stitch + short TTS chunks) |
| **16** | **Music Drowning Dialogue, Unwanted Vocals, Tempo/Feel Clash & Sound-Word Bleed** *(Lyria sings over VO; Flow video invents BGM; `"kettle hiss"` spawns metal kettle; `0 dBFS` mix clips)* | `Lyria 3.5` generates vocals by default and ignores negative parameters; forgetting `"No music"` in Flow video; sound words leaking visually (`AI Flow Matrix`); wrong time signature (`4/4` vs `6/8`); stretching video to hit beat; un-trimmed `1–2s` Lyria silence/reverb tails. | In **`Lyria 3.5`**, turn **`Instrumental` toggle ON** + prompt `"Instrumental only, no vocals. Leave room for narration."` + **3-marker brief** (`Wake up / Lift / Resolve`) + BPM/time signature (`6/8` for sway) → export **4 stems** (`Drums/Bass/Other/Vocals`), mute `Vocals`/busy `Other` under speech. In Flow video, write `"No music, room tone only"` (avoid prop-conflicting SFX words). In `ffmpeg`, strip Lyria leading/trailing silence (`silenceremove`), attenuate `-18 to -24 dB`, apply **`sidechaincompress`** (`6–10 dB` duck, `10–50ms` attack, `100–300ms` hold, `300–800ms` release), shift audio by phrase (never stretch picture!), and normalize to **`-14 LUFS` / `-1 dBTP`**. | **Path A + #6** (`0` Flow video credits) |
| **17** | **Audio Drift After `Video Edit` & Ignored Reference-Video Audio** *(lip-sync slips late after edits; uploaded phone/TTS clip plays silent or wrong voice)* | Every `Omni 1.2` `Video Edit` pass regenerates audio with **`~45ms` (~1 frame) drift** (`DataCamp`); `Ingredients` **ignores all audio in `reference_videos`**; Flow **prohibits dubbing/editing speech in uploaded videos** in all regions (`Help 16353544`). | Cap `Video Edit` chains at **1–2 turns max** (`<=3`). Always strip/save real phone audio (`learnwithkayo`) or `Gemini 3.8 TTS` audio locally *before* Flow, then re-align (`-itsoffset -0.045` per edit turn) or replace Flow audio (`-map 0:v -map 1:a`) over non-lip-sync shots in `ffmpeg`. Never attempt uploaded-video dubbing inside Flow. | **Path A / #6 + #7** (`0` credits in `ffmpeg`) |
| **18** | **Credit Burnout Traps** *(`x2` silent double spend, `11–15s` 2x rate, draining `Nano Banana Pro` quota, paying video credits for static zooms)* | Leaving Flow defaults at `x2` outputs and `720p`; generating `11–15s` clips (`2x` per-sec rate!) instead of `≤10s` + `0 cr` `1080p` upscale; drafting storyboards in `Nano Banana Pro` (`20–100/day`); rolling 4+ times; sending static establishing shots to video AI. | Flip **`x2` → `x1`**. Draft in **`360p`** (`1 cr/s` `≤10s`), route simple `4/6/8s` B-roll to **`Veo 3.1 Lite` (`10 cr` flat)**, upscale `≤10s` keepers to `1080p` (`0 cr`). Offload storyboards, grids, and `2.5D` `zoompan` establishing shots to **Antigravity (`0 cr`)**; save `Nano Banana Pro` solely for hero multi-ref/text frames; enforce the **Two-Attempt Rule** and track `Credits per Approved Second` (+20% reserve). | **Protocol Enforcement** (cuts spend `50–75%`) |
| **19** | **Frozen Skies, Resurrected Destruction & Climax-Free Openers** *(clouds stay identical for 50 years; collapsed barn reappears; viewers swipe away in 0–3s)* | Editing every state from untouched master clones old sky or intact structures (`abbaskhaskhaili`); opening with walking/establishing filler (`shion`, `Aurelia`). | Run a **dedicated sky-only mask edit** per season in `Nano Banana 2.1`; once irreversible decay/destruction happens, **chain subsequent edits forward from the previous state** (verified via 50% `Pillow` blend). For vertical shorts/ads, open *in medias res* (`0–3s` peak frame + `8x` reverse rewind `select='not(mod(n,8))',reverse` in `ffmpeg`). | **Path B + Path A** (`#3` + `ffmpeg`) |
| **20** | **Scale Collapse & Flickering In-Model Glow/VFX** *("grand arch" renders backyard-sized; glowing dragon eyes/swords strobing; tiny props vanish)* | Vague adjectives (`"grand"`, `"giant"`, `"tiny"`) collapse toward medium defaults (`dyyhoangaiker`, `shion`); video diffusion cannot keep glowing VFX trails stable across frames (`madebytade`). | Replace scale adjectives with **numbers & human ratios** (`"arch three stories tall, doorway 3x her height, 200 chairs"`). Strip glowing eyes, lightning aura, and impact flashes out of Flow video prompts—generate clean base action and add additive glows/impact frames/typography in **Antigravity `Pillow`/`ffmpeg` post**. | **Path D / Path A** (`0 cr` VFX overlays) |

---

## 4. Three Complete Worked Human-in-the-Loop Walkthroughs

Each walkthrough shows the real multi-turn director cycle: **Pre-Prod Lock → V1 Handoff Card → User Return & Local Forensics (`view_file`) → Root-Cause Critique & V1→V2 Improvisation → V2 Lock, `1080p` Upscale & `ffmpeg` Assembly**.

---

### Walkthrough A: Kaye-Style 2-Character Micro-Comedy Short (`Mechanisms #1 + #2 + #6`)

**Concept:** *"The Midnight Matcha Heist"* — `12s` `9:16` 90s-sitcom micro-comedy. **Maya** (late-20s woman, oversized sage knit cardigan, messy low bun) creeps into her kitchen at midnight to guard her prized iced matcha latte, only to catch **Barnaby** (real grey-blue Scottish Fold cat in a crooked tiny red felt chef hat — strictly quadrupedal!) red-pawed on the island.

#### Turn 1 — Pre-Prod Asset Lock (`0` Video Credits) + V1 Handoff Card
1. **Antigravity (`0 cr`) + `Nano Banana 2.1` (`0` video cr):**
   - **Maya Sheet (`maya_sheet.png`, Variant A 3-panel on `#D9D9D9`):** Left = **headless** neck-down full-body (`"sage chunky knit cardigan ending below hips, charcoal trousers to floor, bare feet; frame cropped strictly at collarbones, NO head/hair"`); Center = tight frontal ECU (`"visible pores, slight smile lines, natural eye catchlights, NO beautification"`); Right = strict 90° profile.
   - **Barnaby Sheet (`barnaby_sheet.png`):** `"Real grey-blue Scottish Fold cat sitting on all four paws on seamless #D9D9D9, wearing only a tiny crooked red felt chef hat between folded ears. Athletic cat proportions, four legs, NO human arms, NO human fingers."`
   - **Empty Kitchen Plate (`kitchen_empty.png`, `9:16`):** `"Empty kitchen at night, warm tungsten under-cabinet light from frame-right; on frame-LEFT: dark hallway archway; on frame-RIGHT: wooden island counter holding exactly ONE condensation-beaded glass of green iced matcha latte with bamboo straw. No people, no cat."`
   - **Two-Lane Voice Casting (`#6`):** Create Flow Custom Voices (`@Voice: Maya_Whisper` = *"Late-20s woman, hushed breathy whisper, sharp comic snap"*; `@Voice: Barnaby_Brit` = *"Dry, unimpressed 50-year-old Oxford don, low wry drawl"*) AND generate Maya's opening J-cut whisper in **`Gemini 3.8 Flash TTS`** (`Voice Design` matching Maya, `speech_metadata.style: "hushed, conspiratorial"`, text: `"<breath> Okay. Nobody touches the oat matcha."`).
2. **Issue V1 Handoff Card (Beat 1, `8s` on-camera clip at `360p x1` = `8 cr`):**

```markdown
### Handoff Card — Walkthrough A (V1 Draft)
- **Tool & Workspace:** Google Flow (`flow.google.com`)
- **Model & Mode:** `Gemini Omni 1.2 Flash` → `Ingredients` (`References to Video`)
- **Exact Settings:** Aspect `9:16` | Duration `8s` | Resolution `360p` (Draft) | Output Count **`x1`**
- **Reference Slots (3/3 clean):**
  1. `maya_sheet.png`
  2. `barnaby_sheet.png`
  3. `kitchen_empty.png`
  - *Voices:* Attach `@Voice: Maya_Whisper` (if using single-voice Ingredient) or prompt distinct speaker timbres cleanly for both speakers.
- **Copy-Paste Prompt:**
  90s multi-cam sitcom look, 9:16 vertical, 8s continuous static wide-medium shot, warm even tungsten kitchen light, dark hallway archway frame-left, wooden island counter frame-right. Reference firewall: take Maya's face and sage cardigan from the first image and Barnaby the grey-blue Scottish Fold cat in the tiny red chef hat from the second image—ignore their grey studio backdrops; place them inside the exact kitchen of the third image. Real cat anatomy: Barnaby has four legs and no human hands.
  0.0-3.5s: Maya is already tiptoeing in from the frame-left archway, eyes locked on the single iced matcha cup on the frame-right island, whispers fast and clipped: Wait, did you just move my oat milk matcha?
  3.5-8.0s: Sitting beside the cup on the island, Barnaby freezes, looks straight toward Maya without blinking, and answers in a dry older British voice: You left the bamboo straw unattended, darling.
  Audio: Quiet fridge hum, faint ceramic tap, no background music, no laugh track yet. No subtitles, no captions, no extra cups.
- **Credit/Quota Tier:** `8 Flow credits` (`1 cr/s` at `360p x1`)
- **3-Point Quality Gate:** (1) Maya's face matches Center ECU + stays frame-left; (2) Barnaby keeps 4-leg cat anatomy & zero human fingers; (3) Only 1 matcha cup exists and dialogue finishes cleanly inside `8s`.
- **Return Instruction:** Download `v1_kitchen_draft.mp4` and share it back here for `view_file` & Binary Drift Check before any `1080p` upscale.
```

#### Turn 2 — User Returns With V1 Flaws → Director Inspection & V2 Improvisation
User uploads `v1_kitchen_draft.mp4` (`"Maya looks right and the kitchen looks great, but Barnaby got weird around 4 seconds and Maya talked super fast at the start!"`).

1. **Inspect & Forensics (`view_file` + Binary Drift Check):**
   - `view_file` + Binary Drift Check confirms:
     - **Locked (Worked):** Kitchen LEFT archway / RIGHT island held `100%`; Maya's face, hair, and sage cardigan matched `maya_sheet.png`; fridge-hum room tone sounded natural with zero unwanted music.
     - **Three Specific Flaws Found:**
       1. At `4.1s`, Barnaby rises onto two hind legs and curls **human-like fingers** around the matcha glass (`Creature Anthropomorphism`).
       2. At `5.2s`, a second phantom green cup spawns beside Barnaby's elbow (`Prop Leak`).
       3. Maya's opening line ran `9 words` while entering, PLUS Barnaby's `7-word` reply started too late at `5.4s`, clipping `"darling"` at `7.9s` (`Dialogue Rushed` + multi-speaker turn lag).
2. **Decision Rule Check:** `Video Edit` (`Path C`) cannot cleanly rebuild bipedal cat torso anatomy *and* re-time clipped two-speaker dialogue simultaneously. This is only Attempt 1 → **Path D (`360p x1` Single-Lever V2 Re-Roll = `8 cr`)**, tightening word count (`≤12 words` total across `8s`) AND moving Maya's setup question onto a **pre-lapped Lane B `Gemini 3.8 TTS` J-cut (`#6`)** so the `8s` Flow clip needs **only ONE on-camera speaker (`@Voice: Barnaby_Brit`)**!

```markdown
### V1 → V2 Director Critique & Diff
- **Locked (Keep):** Maya's sheet fidelity, `LEFT` archway / `RIGHT` island spatial layout, tungsten light, fridge hum.
- **Single Root Cause:** Multi-speaker timing squeeze + weak cat posture lock let Barnaby stand upright (`4.1s`) and duplicate the cup (`5.2s`), while 2 speakers in `8s` clipped the final word.
- **Fix Path Chosen:** **Path D (`360p x1` V2 Re-Roll, `8 cr`) + Mechanism `#6` Lane B Split** — offload Maya's line to our pre-rendered `Gemini 3.8 Flash TTS` J-cut over a silent reaction / entrance beat so Flow only lip-syncs **one speaker** (`@Voice: Barnaby_Brit`) with strict quadruped + exact-count locks.
- **Exact V1 → V2 Diff:**
  - *Removed:* Maya's 9-word spoken dialogue inside the `8s` Flow prompt (moved to `Gemini 3.8 TTS` J-cut / closed-mouth silent entrance).
  - *Added/Locked:* `"Prop count (strict): EXACTLY ONE iced matcha cup on the counter. Barnaby stays seated solidly on his haunches with ALL FOUR PAWS planted flat on the wood counter—never stands upright, never raises arms, never grows fingers. CRITICAL — ONE MOUTH ONLY: Maya's lips stay tightly closed in silent shock; ONLY Barnaby speaks at 3.8-6.8s."`
```

```markdown
### Handoff Card — Walkthrough A (V2 Improvised Draft)
- **Tool & Workspace:** Google Flow (`flow.google.com`)
- **Model & Mode:** `Gemini Omni 1.2 Flash` → `Ingredients`
- **Exact Settings:** Aspect `9:16` | Duration `8s` | Resolution `360p` | Output Count **`x1`**
- **Reference Slots:** `1: maya_sheet.png`, `2: barnaby_sheet.png`, `3: kitchen_empty.png`, `Voice: @Voice: Barnaby_Brit`
- **Copy-Paste Prompt:**
  90s multi-cam sitcom look, 9:16 vertical, 8s static wide-medium shot, warm tungsten kitchen light, dark hallway archway frame-left, wooden island frame-right. Reference firewall: take Maya from the first image and Barnaby the grey-blue Scottish Fold cat in the red chef hat from the second image—ignore grey studio backdrops; use the exact kitchen of the third image. Count lock: exactly 1 woman, 1 cat, and 1 iced matcha latte cup on the island. Real cat anatomy: Barnaby remains seated on his haunches with all four furry paws resting flat on the wood counter the entire shot—NO bipedal standing, NO human arms, NO fingers.
  0.0-3.5s: Already mid-step, Maya enters silently from the frame-left archway, freezes halfway with eyes wide and lips pressed firmly shut, staring at the single matcha cup.
  3.5-7.2s: CRITICAL — ONE MOUTH ONLY: Maya stays silent; ONLY Barnaby speaks in @Voice: Barnaby_Brit without pausing, paws flat beside the cup: You left the lid loose, darling.
  7.2-8.0s: Beat of deadpan silence; Maya blinks slowly.
  Audio: Fridge hum, single paw pat on wood, dry room tone. No music, no captions, no laugh track, no extra cups.
- **Credit/Quota Tier:** `8 Flow credits` (`360p x1`)
- **3-Point Quality Gate:** (1) All 4 paws stay on wood; (2) Only 1 cup exists; (3) `"You left the lid loose, darling."` finishes cleanly by `7.2s` with Maya's mouth closed.
- **Return Instruction:** Send `v2_kitchen_draft.mp4` back for `view_file` check before `1080p` upscale (`0 cr`) and `ffmpeg` assembly.
```

#### Turn 3 — V2 Approval, `0 cr` Upscale & `ffmpeg` Final Assembly
`view_file` + Binary Drift Check passes all 3 gates!
1. User clicks **Upscale → `1080p`** in Flow (**`0` extra Flow credits** on Plus/Pro/Ultra because clip is `≤10s`!).
2. Antigravity assembles the `12s` final cut locally (`0 cr`): trims `0.25s` startup settle (`0.25–8.0s`), prepends a `4.0s` `Nano Banana` doorway close-up (`Veo 3.1 Lite` `4s` `"No dialogue"` = `10 cr` or still `zoompan` = `0 cr`) carrying Maya's `Gemini 3.8 TTS` J-cut line (`-0.8s` audio pre-lap), adds a crisp `Lyria 3.5` 90s sitcom bass-slap outro sting (`1.5s` at the end only), normalizes to `-14 LUFS`, and outputs `final_matcha_heist_9x16.mp4` (`24 fps`).

---

### Walkthrough B: Product Hero Commercial with 3D Previz (`Mechanisms #4 + #5 + #7`)

**Concept:** `8s` `16:9` hero commercial beat for **SOLA-1**, a matte anodized black pour-over electric kettle with a slim brass gooseneck and a tiny OLED handle screen reading `"SOLA-1"` (`"205°F"`). Shot requires a sweeping low orbital glide around the pouring kettle across a sunlit architectural kitchen island—nearly impossible to lock reliably via raw text prompts alone.

#### Turn 1 — Antigravity `0-Credit` 3D Previz + `Nano Banana` Product Board + V1 Card
1. **Product Reference Board (`#5`, `Nano Banana 2.1` or `generate_image`):** From the user's real product photo (`sola1_photo.png`), build `sola1_board_16x9.png` (`Front`, `Left`, `Right`, `Handle OLED macro`, `Matte black & brushed brass swatch` on `#D9D9D9` with `"Do not redesign or invent extra logos"`). Inspect `1:1` with `view_file`.
2. **Antigravity Headless 3D Greybox (`#4`, `0` Flow Credits):** Write and run a headless Blender (`bpy`) or Three.js/Playwright script rendering an `8s` `720p/24fps` blockout (`previz_kettle.mp4`) **with grounded kitchen island, window shaft, and back-wall cabinetry scale context** (no floating grey void!), using a simple cylinder proxy for the kettle + a **floating bright-red sphere** (`cosmicbison1038` trick) tracing the dynamic water-pour stream path so the water doesn't freeze like plastic! Export `previz_start.png` (`0.0s`) and extract a `3.0s` orbital camera sweep (`previz_3s_cam.mp4` via `ffmpeg -t 3.0`) respecting Omni's `≤3s` `reference_videos` cap.
3. **Restyle Start Frame (`Nano Banana 2.1`, `0` Video Credits):** Pass `previz_start.png` + `sola1_board_16x9.png` (`"Use Image 1 strictly for camera height, framing, and kettle placement; render Image 2's matte black kettle and brass gooseneck on warm walnut wood with crisp golden morning window light from frame-left"`). Verify `start_kettle_hero.png` via `view_file`.

```markdown
### Handoff Card — Walkthrough B (V1 Draft)
- **Tool & Workspace:** Google Flow (`flow.google.com`)
- **Model & Mode:** `Gemini Omni 1.2 Flash` → `Ingredients`
- **Exact Settings:** Aspect `16:9` | Duration `8s` | Resolution `360p` | Output Count **`x1`**
- **Reference Slots:**
  1. `start_kettle_hero.png` (restyled opening look)
  2. `sola1_board_16x9.png` (product geometry & brass finish)
  3. `previz_3s_cam.mp4` (`3.0s` Blender orbital sweep; audio stripped)
- **Copy-Paste Prompt:**
  Commercial hero tabletop cinematography, 16:9, 8s single continuous shot, no cuts. Follow the camera trajectory and kettle placement from the reference video clip ONLY as a spatial and camera path guide; never show grey blocks or the red placeholder sphere—the red sphere path marks where natural steaming hot water pours smoothly from the brass gooseneck of the matte black kettle from the second image into a ribbed glass carafe. Keep exact kettle silhouette and matte black anodized finish from the first two images. Warm walnut island surface, golden morning sunlight slicing from frame-left across rising steam.
  Audio: Crisp electronic kettle switch click at 0.3s, steady water pour, gentle carafe resonance, NO music, no speech. No warped text, no extra logos.
- **Credit/Quota Tier:** `8 Flow credits` (`360p x1`)
- **3-Point Quality Gate:** (1) Orbital camera arc tracks smoothly without teleporting; (2) Water pour looks fluid (no red sphere leak); (3) `"SOLA-1"` handle branding holds legible at the final hero settle (`7.0–8.0s`).
- **Return Instruction:** Share `v1_kettle_draft.mp4` for `12-Frame Motion-Leak Strip` & 3-timestamp (`0.5s / 4.0s / 7.5s`) `view_file` audit.
```

#### Turn 2 — User Returns With V1 Flaws → Surgical `Video Edit` (`#7`) + Local OLED Fix (`#5`) + `Lyria 3.5` (`#6`)
1. **Inspect & Forensics (`view_file` + `12-Frame Strip` + 3 Timestamps):**
   - **Locked (Worked):** The orbital camera arc nailed the Blender trajectory cleanly; zero stiff motion-leak; the brass gooseneck & matte body matched `sola1_board_16x9.png`; the water stream poured fluidly with steam catchlights (`0.5–6.8s`).
   - **Two Flaws Caught at `4.0s` & `7.5s`:**
     1. **Environment Previz Bleed:** The rear kitchen wall behind the island stayed slightly flat/grey like the Blender background instead of warm architectural walnut & glass.
     2. **Final-Second Label Softening:** Handle OLED text `"SOLA-1"` looked crisp at `0.5s`, then blurred into `"S0L4"` during the `7.5s` hero close-up settle.
2. **Decision Rule Check (Why Mechanism `#7` Surgical `Video Edit` Wins Here):**
   - **Do NOT re-roll from scratch!** Re-rolling risks losing the awesome camera orbit + water pour physics.
   - Check the **4 `Video Edit` Eligibility Gates**: (1) Clip has NOT been extended (`Yes`), (2) Turn 1 of max 3 (`Yes`), (3) Only swapping background wall/light (`Yes`), (4) No lip-synced dialogue to drift (`Yes` — SFX can even be replaced/sweetened cleanly).
   - **Credit-Saving Split:** Fix the rear kitchen wall + morning light shaft in **ONE `Omni 1.2 Flash` `Video Edit` turn (`8 cr` @ `360p`)**, upscale the winner to **`1080p` (`0 cr`)**, and fix the `7.0–8.0s` `"SOLA-1"` OLED readout **locally via `Nano Banana 2.1` + Pillow bounding-box paste-back (`0` video credits!)** instead of risking a second video edit turn on 12px typography!

```markdown
### V1 → V2 Director Critique & Diff
- **Locked (Keep):** Camera orbit path, kettle geometry, brass gooseneck, fluid water pour, steam highlights (`0.5–6.8s`).
- **Single Root Cause:** Blender background geometry bled flat grey onto the rear wall, and small handle text blurred at `7.5s`.
- **Fix Path Chosen:** **Path C (`#7` Surgical `Video Edit`, `8 cr`)** for background/light ONLY → **`1080p` (`0 cr`)** → **Path B/A (`Nano Banana 2.1` + Pillow paste-back, `0` video cr)** for `7.0–8.0s` `"SOLA-1"` lockup + **`Lyria 3.5` 3-marker bed**.
- **Exact V1 → V2 Diff:**
  - *Surgical Edit:* Target ONLY the background wall behind the walnut counter; explicitly lock kettle, carafe, pouring water, camera orbit, and timing identically.
```

```markdown
### Handoff Card — Walkthrough B (V2 Surgical Video Edit + Soundtrack)
#### Part 1: Google Flow Surgical `Video Edit`
- **Tool & Workspace:** Google Flow (`flow.google.com`) → Click `v1_kettle_draft.mp4` → `Video Edit` (`8s` selected)
- **Model & Mode:** `Gemini Omni 1.2 Flash` → `Video Edit`
- **Exact Settings:** Duration `8s` | Resolution `360p` | Output Count **`x1`**
- **Reference Slots:** None needed (or attach approved `sola1_board_16x9.png` if preserving texture)
- **Copy-Paste Prompt:**
  1. Replace ONLY the plain grey rear wall behind the wooden kitchen island with warm architectural walnut cabinetry, soft sunlit ceramic shelving, and faint warm golden morning sunbeams slicing from frame-left through rising kettle steam. 2. Keep the exact camera orbit, walnut counter, matte black kettle, brass gooseneck, pouring water stream, glass carafe, and timing identical. No music, no speech.
- **Credit/Quota Tier:** `8 Flow credits` (`Video Edit` `360p x1`) — then click **Upscale → `1080p`** (`0 credits` on Plus/Pro/Ultra) once rear wall passes!
- **3-Point Quality Gate:** (1) Rear wall looks photoreal warm walnut; (2) Kettle/water motion didn't warp; (3) No accidental music added.

#### Part 2: Google Flow Music (`Lyria 3.5` at `flowmusic.app`)
- **Tool & Workspace:** Google Flow Music (`flowmusic.app`, `Allow community remix` **OFF**, `Instrumental` toggle **ON**)
- **Model & Mode:** `Lyria 3.5` (Text-to-Music + **Export 4 Stems** as WAV)
- **Copy-Paste Prompt:**
  Minimalist modern commercial underscore, 120 BPM. Warm, tactile, and precise. Acoustic upright bass plucks, subtle brushed snare, soft warm Rhodes chord lift. [0:00 - 0:04] Wake up: sparse dry upright bass pulse leaving space for kettle switch click and water pour. [0:04 - 0:08] Main Lift: warm Rhodes chord swells cleanly with pour crescendo. [0:08 - 0:12] Clean Resolve: crisp dry ending chord, no long reverb tail. Instrumental only, no vocals. Leave room for narration.
- **Return Instruction:** Upload the upscaled `1080p` clip + `Lyria 3.5` `WAV` stems; Antigravity will extract frame `7.0s`, guide a `0`-credit `"SOLA-1"` OLED patch + Pillow paste-back, trim Lyria's `1s` intro silence, and mix foley + music at `-14 LUFS`.
```

#### Turn 3 — Final Polish (`0` Video Credits)
User returns with `v2_kettle_1080p.mp4` and `lyria_kettle_stems.zip`. Antigravity inspects via `view_file`, extracts `frame_end.png`, has user mask-repair `"SOLA-1"` in `Nano Banana 2.1` (`0` video cr), runs a 10-line Pillow bounding-box paste-back onto frames `168–192` (`7.0–8.0s` lockup), trims Lyria's leading `1.0s` silence, ducks the `Other` stem `-16 dB` behind the crisp switch click + pour foley, and renders `final_sola1_hero_16x9.mp4`. Total Flow video spend across the entire hero shot: **16 Flow credits (`8 + 8 + 0` upscale)!**

---

### Walkthrough C: Cinematic Kurosawa-Inspired Atmospheric Short (`Mechanisms #2 + #3 + #6`)

**Concept:** *"The Ferryman's Ledger"* — `14s` (`8s` Shot 1 + `6s` Shot 2) `16:9` high-contrast **100% pure black-and-white monochrome** rain confrontation (`35mm` chiaroscuro, rain/wind foley, gravelly weathered English narration via `Gemini 3.8 TTS` over a J-cut and reverse OTS).

#### Turn 1 — Storyboard (`0 cr`) + Monochrome & Reverse Plates (`#2`) + V1 `Frames` + TTS Test
1. **Antigravity Storyboard (`generate_image`, `0` Flow cr):** 4-panel charcoal storyboard confirming staging (`Shot 1: Ronin on wet wooden dock looking frame-right` → `Shot 2: Reverse OTS past Ronin's bamboo hat onto Boatman frame-left`).
2. **Location & Character Locks (`Nano Banana 2.1`, `0` video cr):**
   - `ronin_sheet.png` (3-panel `#D9D9D9`: weathered rain-soaked hakama, woven bamboo kasa hat, faint scar on **his own left cheekbone** — mapped explicitly as frame-right in front portrait, frame-left in rear view).
   - **2 Separate Location Plates (`1 plate = 1 camera direction`):** `dock_plate_A.png` (looking out over dark rain-lashed river) and `dock_plate_B_reverse.png` (opposite-wall view looking back at pine pilings and paper lantern).
   - Build `shot1_start.png` and `shot1_end.png` in `Nano Banana 2.1` using `"100% true black-and-white monochrome (zero sepia or color tint)"`.

```markdown
### Handoff Card — Walkthrough C (V1 Shot 1 Draft + TTS Narration)
#### Part 1: Google Flow Video (`Omni 1.2 Flash` — `Frames`)
- **Tool & Workspace:** Google Flow (`flow.google.com`)
- **Model & Mode:** `Gemini Omni 1.2 Flash` → `Frames` (`First and Last`)
- **Exact Settings:** Aspect `16:9` | Duration `8s` | Resolution `360p` | Output Count **`x1`**
- **Reference Slots:** `Start Frame: shot1_start.png` | `End Frame: shot1_end.png`
- **Copy-Paste Prompt:**
  16:9 35mm monochrome cinema, 8s continuous medium close-up, slow dolly push-in, low contrast with lifted shadows and heavy 35mm film grain. The rain-soaked ronin stands on the wet dock planks in heavy downpour, then tilts his head high to look up into the rain as moonlight hits his face. Audio: heavy rain drumming on straw hat, wooden plank creak, wind gust. No dialogue, no music.

#### Part 2: Google AI Studio (`Gemini 3.8 Flash TTS`)
- **Model:** `gemini-3.8-flash-tts` (Custom `Voice Design` ID `voice_ferryman_v1`: *"70-year-old weathered river ferryman, gravelly baritone, measured unhurried pacing"*)
- **Style Field (`speech_metadata.style`):** `"Audio Profile: Elderly Japanese ferryman speaking gravely over pouring rain with calm authority, keep voice consistent and never drift"` *(User's V1 draft mistake—demonstrating exact failure below!)*
- **Transcript (`text`):** Full 380-word prologue monologue pasted in one block.
- **Credit/Quota Tier:** `8 Flow credits` (`360p x1`) + AI Studio TTS free tier / ~$0.01.
- **Return Instruction:** Send `v1_dock_draft.mp4` and `v1_ferryman_long.wav` back for `view_file` audio & visual inspection.
```

#### Turn 2 — User Returns With V1 Visual & TTS Flaws → Dual Critique & V2 Pivot
User shares `v1_dock_draft.mp4` and `v1_ferryman_long.wav`. Antigravity inspects both directly with `view_file` (`Pass A muted` + `Pass B audio-only`):
1. **Locked (Worked):** Wet dock composition, heavy rain drumming on the straw hat, and `voice_ferryman_v1`'s opening 100 words sounded wonderfully gritty and cinematic.
2. **Root Causes Diagnosed (`view_file`):**
   - **Visual Flaw A (AI Plastic + Washed-Out Greys):** Putting `"low contrast with lifted shadows and heavy 35mm film grain"` inside the video prompt lifted all dark areas into flat muddy grey with shimmering temporal noise, while `shot1_start.png` itself lacked skin-pore grit (`rahamthebuilder` rule).
   - **Visual Flaw B (`Frames` Teleporting Hat):** `shot1_end.png` tilted the chin 45° upward vs `shot1_start.png` — too big a geometric jump, so Omni held the hat still until `6.5s` and then morph-dissolved the face!
   - **Audio Flaw (`Gemini 3.8 TTS` Drift & Volume Shift):** Listening to `v1_ferryman_long.wav` caught a `~1.8 dB` booth/brightness jump right around word ~295 (`internal ~290-word chunk boundary`), PLUS subtle timbre flattening triggered by the legacy `"Audio Profile: ..."` paragraph inside `speech_metadata.style`!

```markdown
### V1 → V2 Director Critique & Diff
- **Locked (Keep):** Dock perspective, heavy rain/plank foley texture, and core `voice_ferryman_v1` timbre from words 1–100.
- **Root Causes Isolated:**
  1. `low contrast / lifted shadows / film grain` inside the video prompt washed out Kurosawa blacks + smooth start still produced plastic cheeks.
  2. Incompatible `Start` vs `End` head tilt forced a `6.5s` morph-dissolve.
  3. `380-word` single TTS call + legacy `Audio Profile` paragraph in `style` triggered the `~290-word` volume jump & voice drift.
- **Fix Path Chosen:**
  - **Visual:** **Path B (`Nano Banana 2.1` Start Still grit pass, `0` video cr) → Path E (`#3` `Frames` First-Frame ONLY pivot, `8 cr`)**, moving LUT + film grain exclusively to `ffmpeg` post!
  - **Audio (`#6`):** Strip legacy `Audio Profile`, split TTS into **`<180-word` (`<25s`) scene chunks**, add inline `<breath>` / `<short pause>` tags.
- **Exact V1 → V2 Diff:**
  - *Still (`Nano Banana 2.1`):* Add single hard moonlight key from frame-left leaving half frame near-black + wet pores/stubble/scar.
  - *Video (`Omni 1.2 Flash`):* Drop `shot1_end.png` (`First` frame only!); delete `"low contrast, lifted shadows, 35mm film grain"`; keep hat lift subtle (`2 inches, 10° tilt`).
  - *TTS:* Clear `speech_metadata.style` to `"quiet, weathered"`; send Chunk 1 (`42 words` for Shot 1+2 J-cut).
```

```markdown
### Handoff Card — Walkthrough C (V2 Still + Start-Only `Frames` + Clean TTS Chunk)
#### Step 1: `Nano Banana 2.1` Still Grit Repair (`0` Video Credits)
- **Tool & Mode:** Google Flow → `Nano Banana 2.1` (`Edit` `shot1_start.png`)
- **Copy-Paste Prompt:**
  Edit this monochrome still. Convert to 100% pure black-and-white monochrome (zero sepia, zero blue tint) with harsh single-source moonlight from frame-left so the right half of the frame falls into deep near-black shadow. Give the ronin's visible cheek realistic weathered pores, stubble, a subtle left-cheek scar, and cold rain beads on wet skin and bamboo hat. Preserve framing, dock, and pose identically. No plastic skin, no airbrushing, no color.

#### Step 2: `Omni 1.2 Flash` `Frames` (`First` Frame ONLY)
- **Tool & Mode:** Google Flow → `Omni 1.2 Flash` → `Frames` (**Start Frame ONLY**: `shot1_start_v2.png`; **leave End Frame EMPTY**)
- **Exact Settings:** Aspect `16:9` | Duration `8s` | Resolution `360p` | Output Count **`x1`**
- **Copy-Paste Prompt:**
  16:9 pure black-and-white monochrome period cinema, 8s single continuous shot, subtle slow dolly push-in, hard moonlight from frame-left leaving half the frame near-black, heavy wind-driven rain catching backlight. 0.0-4.0s: already standing taut in pouring rain on the wet dock planks, shoulders unmoving, water streaming off the woven bamboo hat rim. 4.0-7.2s: slowly tilts the bamboo hat upward just two inches, exposing his scarred left cheek and one dry, unblinking eye catching the moonlight, never looking directly into the lens. 7.2-8.0s: holds still in the rain. Audio: heavy downpour on bamboo straw, wet wood creak, cold wind. No dialogue, no music, no subtitles, no color tint.
- **Credit/Quota Tier:** `8 Flow credits` (`360p x1`)

#### Step 3: `Gemini 3.8 Flash TTS` Chunk 1 (`<180 words`)
- **Model:** `gemini-3.8-flash-tts` (`Voice: voice_ferryman_v1`, persisted `store=True`)
- **Style Field (`speech_metadata.style`):** `quiet, weathered` *(2 words only — NO Audio Profile!)*
- **Transcript (`text`):**
  `<breath> Seven years since the bridge burned. <short pause> Men cross this river thinking rain washes ink off a ledger. <long pause> It only makes the paper heavier.`
- **Return Instruction:** Share `v2_dock_draft.mp4`, Shot 2 (`6s` OTS from `dock_plate_B_reverse.png`), and `v2_ferryman_chunk1.wav` back here for final `1080p` upscale (`0 cr`) and `ffmpeg` assembly.
```

#### Turn 3 — V2 Approval, `0 cr` Upscale & Kurosawa `ffmpeg` Finishing Pipeline
Both `v2_dock_draft.mp4` (crisp deep blacks, textured wet skin, natural 2-inch hat lift) and `v2_ferryman_chunk1.wav` (rock-solid steady baritone, zero volume jump) pass `view_file` QC.
1. User upscales Shot 1 (`8s`) + Shot 2 (`6s` reverse OTS) to **`1080p` (`0 credits` on Plus/Pro/Ultra)**.
2. User generates a `15s` sparse `Lyria 3.5` sting (`"Period Japanese chamber score, 64 BPM, lone bamboo shakuhachi breath and single distant low taiko pulse at 0:08, silence gap before hit, no melody clutter, Instrumental only, no vocals, Leave room for narration."` → export **4 stems**).
3. Antigravity runs the unified local `ffmpeg` finish (`0` Flow credits):
   - Trims `0.25s` handles, builds a `1.0s` **J-cut** bringing Chunk 1's closing line across the cut into Shot 2's reverse OTS (`dock_plate_B_reverse.png`) so the boatman's face never risks lip-sync mismatch.
   - Ducks `Lyria 3.5` `-18 dB` (`sidechaincompress`) under the narrator and cuts music to raw rain/silence for `0.5s` right before the taiko pulse.
   - Applies true high-contrast monochrome curve + unified final **35mm film grain** (`noise=c0s=9:c0f=t+u`) + `fps=24 -video_track_timescale 12288` + `-14 LUFS` loudness normalization.

```bash
# Example local finishing pass after Shots 1 & 2 (1080p) and audio stems are downloaded
ffmpeg -i shot1_1080p.mp4 -i shot2_1080p.mp4 -i v2_ferryman_chunk1.wav -i lyria_stem_other.wav -filter_complex " \
  [0:v]trim=0.25:7.75,setpts=PTS-STARTPTS[v0]; \
  [1:v]trim=0.25:5.75,setpts=PTS-STARTPTS[v1]; \
  [v0][v1]concat=n=2:v=1:a=0,format=gray,eq=contrast=1.18:brightness=-0.03,noise=c0s=9:c0f=t+u,fps=24,setsar=1[vout]; \
  [0:a]atrim=0.25:7.75,asetpts=PTS-STARTPTS,volume=0.85[rain0]; \
  [1:a]atrim=0.25:5.75,asetpts=PTS-STARTPTS,volume=0.85[rain1]; \
  [rain0][rain1]concat=n=2:v=0:a=1[amb]; \
  [2:a]adelay=800|800,volume=1.0[vo]; \
  [3:a]silenceremove=start_periods=1:start_threshold=-50dB,atrim=0:13.0,volume=0.18[mus]; \
  [mus][vo]sidechaincompress=threshold=0.02:ratio=6:attack=25:release=450[mus_duck]; \
  [amb][mus_duck][vo]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -video_track_timescale 12288 -c:a aac -b:a 192k \
  final_ferryman_1080p.mp4
```

---

## 5. Quick V2 Diagnostic Sanity Check (Before Issuing Any Next Card)

1. Did I watch/listen to the user's returned asset (`view_file`) and preserve what worked instead of wiping the prompt?
2. Did I isolate **one** primary root cause (or max two strictly decoupled fixes across visual + audio)?
3. Did I check whether a **`0`-credit local fix** (`ffmpeg`/`Pillow`) or **`0`-video-credit `Nano Banana 2.1` still edit** avoids spending video credits?
4. If using `Video Edit`, did I verify the clip is **not extended** (if doing `Insert`/`Remove`/`Camera`), under **3 edit turns**, and free of audio-dubbing expectations?
5. If this shot already failed **2 prompt rolls**, did I trigger a **Mechanism Pivot** (`#3` `Frames`, `#4` Previz, or `#6` Lane B TTS cutaway) instead of rolling a 3rd time?
6. Is the new Handoff Card strictly scoped to `360p x1` (`≤10s`) or `Veo 3.1 Lite` (`10 cr`) until QA passes?
