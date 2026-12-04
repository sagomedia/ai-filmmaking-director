# Google Stack & Antigravity Prompt Playbooks

**Target Stack (Strict Boundary):** **Antigravity** (`generate_image`, `view_file`, local `Python` / `PyAV` / `Pillow` / `Three.js` / `Playwright` / `ffmpeg` / `Blender`) + **Google Flow** (`Nano Banana 2.1`, `Nano Banana Pro`, `Nano Banana 2 Lite`, `Gemini Omni 1.2 Flash`, `Veo 3.1 Lite`) + **Google AI Studio** (`Gemini 3.8 Flash TTS`, `Gemini 3.8 Flash-Lite TTS`) + **Google Flow Music** (`Lyria 3.5` at `flowmusic.app`).  
**Cross-File Mechanism Key:** `#1` Multi-Beat Scripted Scene · `#2` Single-Job Ref + Multi-Shot Continuity · `#3` `Frames` Interpolation & Match/Hidden Cuts · `#4` Previz Lock (3D/Phone Ref) · `#5` Contact-Sheet, Grid-Collage & Wardrobe Board · `#6` Two-Lane Voice & Audio Architecture · `#7` Circular Draft → Surgical `Video Edit` → Upscale.

---

## 1. Antigravity Local Pre-Production & Assembly Playbook (`0 Flow Credits`)

Run every planning diagram, layout check, rough storyboard, 3D camera blockout, drift verification, and final audio/video assembly locally before touching Google Flow video credits or `Nano Banana` daily image quotas.

### 1.1 `generate_image` Exact Specs & Zero-Credit Recipes

* **Cost:** `0` Flow video credits and `0` Flow daily image quota.
* **Reference Cap:** Up to **`3` `ImagePaths`** per call (workspace or artifact PNG/JPG paths).
* **Supported `AspectRatio` Values:** `'1:1'` (default), `'2:3'`, `'3:2'`, `'3:4'`, `'4:3'`, `'9:16'`, `'16:9'`. *(If you need `4:5` or `21:9`, use Google Flow `Nano Banana 2.1`/`Pro` or crop cleanly from `'3:4'` / `'16:9'` in `Pillow`.)*
* **Workflow Rule:** When dressing or fusing `4–6` assets (e.g., base character + top + trousers + shoes + prop), either chain two `<=3`-ref calls in `generate_image` (`[base, top, trousers] -> [pass1, shoes, prop]`) or jump to Flow `Nano Banana 2.1`/`Pro` (up to `14` API refs).

#### Recipe A: B&W Storyboard Panels (Start State → Action → End State)

```text
AspectRatio: "16:9" (or "9:16" for vertical reels) | ImagePaths: [optional char/location draft]
Prompt:
Black-and-white clean pencil and ink storyboard sheet divided into 4 numbered panels (1, 2, 3, 4) on off-white paper with crisp thin gutters. Loose, readable production-board shading, no color, no glossy polish.
Panel 1 (START STATE): [Wide 24mm establishing shot, room layout left-to-right, character pose & screen position].
Panel 2 (ACTION BEAT 1): [Medium shot, camera angle, physical verb + prop hand position].
Panel 3 (ACTION BEAT 2): [Close-up / reverse angle, facial reaction or prop contact].
Panel 4 (END STATE): [Final exit framing & hand/body pose ready to chain into next scene].
Keep proportions consistent across all four panels. Small panel numbers 1–4 in top-left corners only; no dialogue balloons or caption paragraphs.
```

> **Flow Input Warning (`moitoxin.in`):** Multi-panel boards are strictly for human approval and timing review. Crop individual panels into clean `16:9` / `9:16` frames—or regenerate individual shots at full frame—before passing into Flow `Frames`.

#### Recipe B: 3-View Character Turnaround Draft (`generate_image` Sequential `<=3` Refs)

* **Pass 1 (`3:4`, `ImagePaths: [user_selfie.jpg]`):** Generate the clean neutral resting **Face Portrait** (describe lip corners, brow set, eye shape, asymmetrical features; add `"Do not beautify, slim, or symmetrize"`).
* **Pass 2 (`3:4`, `ImagePaths: []` or `[garment_ref.png]`):** Generate the **Headless Full-Body Outfit** on `#D9D9D9` light grey (`"cropped strictly below the collarbones; no head, chin, or hair in frame"`).
* **Pass 3 (`16:9`, `ImagePaths: [face_portrait.png, outfit_front.png]`):** Combine into a unified 3-panel turnaround draft (`Left: headless front full-body, Center: full-body 180° back view, Right: chest-up portrait matching face_portrait.png; flat shadowless #D9D9D9 backdrop, 1.75m height scale line on far right`) before optionally promoting to `Nano Banana Pro`/`2.1` for final `2K`/`4K` master lock.

#### Recipe C: `2x2` / `3x3` Coverage Contact Sheet (Angle Ideation, `0 Credits`)

```text
AspectRatio: "16:9" | ImagePaths: [hero_sheet.png, empty_location.png]
Prompt:
2x2 multi-angle cinematography contact sheet using the character from the first image (face and exact wardrobe only; ignore its grey studio backdrop) inside the environment from the second image (keep exact room geography and light direction).
Top-left: Wide 24mm establishing shot, subject at frame-left.
Top-right: Medium 50mm over-the-shoulder shot from behind subject looking toward the main doorway.
Bottom-left: Tight 85mm close-up, subject looking slightly off-lens toward frame-right, shallow depth of field.
Bottom-right: Low-angle 35mm medium shot looking slightly upward, same directional key light.
No borders, no text labels, no watermarks.
```

#### Recipe D: Asymmetric `%` Grid Collage Layout Card & 0-Credit Colored-Block Previz (`#5`)

For music-video or multi-cell rhythmic edits (`laplace_beluga_pro` method), measure uneven editorial margins (`top 11.5%`, `bottom 8.3%`, `left 3.7%`, `right 2.7%`, `~2.3%` gaps) and generate a **0-credit colored-block MP4 preview** locally in Python (`Pillow` + `PyAV` or `ffmpeg`) timed to your `Lyria 3.5` stem before generating any cell videos:

```python
# /tmp/render_grid_previz.py — 0-credit asymmetric layout previz against audio track
from PIL import Image, ImageDraw
import av

W, H, FPS = 1920, 1080, 24
# Asymmetric editorial layout (% coords: left, top, width, height)
LAYOUT_1 = [
    (3.7, 11.5, 33.1, 37.9, (220, 80, 80), "1: CU Face"),
    (39.3, 11.5, 33.3, 37.9, (80, 160, 220), "2: Floor Upside-Down"),
    (75.4, 11.5, 21.9, 80.2, (90, 190, 120), "3: Tall Full-Body"),
    (3.7, 53.5, 33.1, 38.1, (220, 175, 70), "4: Tiny Wide"),
    (39.3, 53.5, 33.3, 38.1, (170, 100, 210), "5: Half Body"),
]

img = Image.new("RGB", (W, H), (12, 12, 14))
draw = ImageDraw.Draw(img)
for lx, ty, bw, bh, color, label in LAYOUT_1:
    x0, y0 = int(lx / 100 * W), int(ty / 100 * H)
    x1, y1 = x0 + int(bw / 100 * W), y0 + int(bh / 100 * H)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=18, fill=color)
    draw.text((x0 + 18, y0 + 18), label, fill=(255, 255, 255))

img.save("layout_1_previz.png")
```

> **Grid Cell Credit Hack:** Each small cell fills `~20–38%` of a `1080p` frame (`~420–640 px`). Generate individual static-camera (`"Camera does not move"`) `3s` cells in `Omni 1.2 Flash` at **`360p` (`640x360`, `3 cr` per clip at `x1`)** and upscale **only** full-frame Opener/Ending shots to `1080p` (`0 cr` subscribers `<=10s`).

#### Recipe E: Flat 2D X/Y% Overhead Blocking Map (`#2`, `#4`)

Generate or script a clean schematic overhead floor plan before multi-person tabletop/interior scenes so table settings and seat assignments never scramble:

```text
AspectRatio: "16:9" | ImagePaths: []
Prompt:
Flat 2D architectural overhead schematic blocking diagram on pure #FFFFFF white background, zero shading, zero perspective, zero photorealism, zero human faces.
Room boundary rectangle filling 85% of canvas. Top wall: large double window (light entering downward). Left wall: kitchen doorway.
Table centered at X 35% to 65%, Y 35% to 65%.
Three simplified colored outline circle-and-shoulder icons only:
- Blue figure seated at top (X 44% to 56%, Y 20% to 33%) facing down, two individual place mats in front.
- Red figure seated at left (X 22% to 33%, Y 44% to 56%) facing right.
- Green figure standing at right doorway (X 74% to 84%, Y 48% to 60%) facing left toward table.
Thin crisp black coordinate ticks and minimal single-word black labels ("WINDOW", "DOOR", "BLUE", "RED", "GREEN") only.
```

---

### 1.2 Local 3D Previz, `view_file` QC, Pillow Tools & `ffmpeg` Assembly

**Verified VM Toolchain:** `python3` (`3.12`), `PyAV` (`av 19.0.2`), `Pillow` (`13.0.0`), `node` (`v22`), and `playwright` (`1.65.2`) are pre-installed. Install CLI `ffmpeg` and headless `blender` on demand:

```bash
sudo apt-get update && sudo apt-get install -y ffmpeg blender
```

#### A. Headless 3D Greybox Camera Previz (`Blender` `bpy` OR `Three.js + Playwright`, `#4`)

Follow the **"Blender Owns the Shot, Flow Owns the Look"** split (`Outlier Ideas` / `Lundström` / `cosmicbison1038`):
1. **Grounded Real Scale (No Empty Grey Void):** Always include a ground plane, horizon geometry, architectural massing, and doorway/portal openings at real meter scale (`1.75 m` character height).
2. **Capsules & Red Spheres Over Stiff Limbs:** Use smooth `1.75 m` colored capsules/pills for people (`red = hero`, `blue = char 2`) and **a floating red sphere** for leaning/drifting vehicles (`cosmicbison1038`)—articulated mannequin limbs leak robotic stiffness into video diffusion!
3. **Color-Coded Zone Walls (`sega_cut`):** Paint multi-room continuous takes in distinct flat wall colors (`red`, `orange`, `purple`, `green`) so Flow tracks scene transitions cleanly.
4. **Prompt Hand-Off Rule (`Morphic` / `SuccessWiki`):** Whenever attaching a greybox still or `<=3s` playblast to `Nano Banana` or `Omni 1.2 Flash`, **Line 1 MUST state `"spatial and camera composition guide only"`** so surfaces don't render as grey clay.

**Option 1 — Headless Blender (`blender -b -P previz_shot.py`) outputting `previz.mp4`, `start.png`, `end.png`:**

```python
# previz_shot.py — Run with: blender -b -P previz_shot.py
import math
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 72  # 3.0s exact cap for Omni Ingredients!

def mat(name, rgba):
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgba
    return m

# 1. Grounded world context (real meters, never an empty void)
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
bpy.context.active_object.data.materials.append(mat("Ground", (0.35, 0.35, 0.35, 1)))

# Corridor / architectural scale walls (distinct zone hues)
bpy.ops.mesh.primitive_cube_add(size=1, location=(-3.5, 4, 1.5))
w1 = bpy.context.active_object
w1.scale = (0.3, 12, 3.0)
w1.data.materials.append(mat("WallLeft", (0.75, 0.25, 0.2, 1)))

# 2. Hero 1.75m gliding capsule proxy (no stiff articulated limbs)
bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=1.75, location=(0, 2.0, 0.875))
hero = bpy.context.active_object
hero.data.materials.append(mat("HeroRed", (0.85, 0.12, 0.12, 1)))
hero.keyframe_insert("location", frame=1)
hero.location = (0.4, 5.2, 0.875)
hero.keyframe_insert("location", frame=72)

# 3. Physical 3D camera + lens mm + focus target
bpy.ops.object.empty_add(location=(0, 2.5, 1.45))
tgt = bpy.context.active_object
tgt.keyframe_insert("location", frame=1)
tgt.location = (0.4, 5.2, 1.45)
tgt.keyframe_insert("location", frame=72)

bpy.ops.object.camera_add(location=(-1.4, -0.5, 1.5))
cam = bpy.context.active_object
cam.data.lens = 35.0
con = cam.constraints.new(type='TRACK_TO')
con.target, con.track_axis, con.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
cam.keyframe_insert("location", frame=1)
cam.location = (1.1, 2.4, 1.35)
cam.keyframe_insert("location", frame=72)
scene.camera = cam

# Export Start (frame 1), End (frame 72), and 3.0s MP4
for f, out in [(1, "//previz_start.png"), (72, "//previz_end.png")]:
    scene.frame_set(f)
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)

scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = "//previz_3s.mp4"
bpy.ops.render.render(animation=True)
```

**Option 2 — Pre-Installed Zero-`apt` Alternative (`Node/Three.js + Playwright`):** When skipping `blender` installation (or building Three.js product/architecture spline renders), render an HTML5 `<canvas>` WebGL Three.js scene via headless `playwright` (`chromium`) stepping `t = frame / (fps * dur)` deterministically, saving PNG frames (`start.png`, `end.png`, and `PyAV` MP4 assembly).

#### B. `view_file` Multimodal Director QC Protocol

Before spending `720p`/`1080p`/`4K` video credits or shipping a cut, inspect assets directly via `view_file` (supports images, `.mp4`/`.mov`/`.webm`, and `.wav`/`.mp3` up to `100 MB`):
1. **Stills Gate:** Inspect every Character Sheet, Empty Location Plate, and `Nano Banana` Start/End Frame for face drift, extra fingers, mirrored text, and wrong light direction.
2. **Draft Video Gate (`360p x1`):** Run the **Binary Drift Check** (below) AND watch the `360p` MP4 via `view_file` once **visually** (checking gaze, hand/prop physics, `180°` screen direction) and **aurally** (checking gibberish speech, accidental BGM, lip-sync timing).
3. **TTS & Music Gate:** Listen to generated `Gemini 3.8 TTS` `.wav` files and `Lyria 3.5` stems via `view_file` to catch 10–20 ms dropouts, mispronounced brands, or vocals bleeding into underscores.

#### C. Local Python (`PyAV` + `Pillow`) Verification & Cleanup Scripts (`0 Credits`)

**1. Binary Drift Check & Previz Motion-Leak Strip (`mikesoops` + `SuccessWiki`, uses pre-installed `av` + `PIL`):**

```python
# drift_check.py — Stack master Character Sheet over 6 evenly spaced draft frames
import av
from PIL import Image, ImageDraw

SHEET_PATH = "char_master_sheet.png"
DRAFT_MP4 = "shot_01_360p.mp4"
OUT_PATH = "qc_drift_check.jpg"

container = av.open(DRAFT_MP4)
frames = [f.to_image() for f in container.decode(video=0)]
idxs = [int(i * (len(frames) - 1) / 5) for i in range(6)]
sampled = [frames[i] for i in idxs]

tw, th = 320, int(320 * sampled[0].height / sampled[0].width)
sheet = Image.open(SHEET_PATH).convert("RGB")
sheet_h = int(sheet.height * (tw * 3) / sheet.width)
sheet_resized = sheet.resize((tw * 3, sheet_h), Image.Resampling.LANCZOS)

canvas = Image.new("RGB", (tw * 3, sheet_h + th * 2), (20, 20, 20))
canvas.paste(sheet_resized, (0, 0))
draw = ImageDraw.Draw(canvas)

for k, fr in enumerate(sampled):
    r, c = divmod(k, 3)
    x, y = c * tw, sheet_h + r * th
    canvas.paste(fr.resize((tw, th), Image.Resampling.LANCZOS), (x, y))
    draw.text((x + 8, y + 8), f"F{idxs[k]}", fill=(255, 230, 0))

canvas.save(OUT_PATH, quality=92)
print("Saved", OUT_PATH, "— inspect via view_file; REJECT immediately if face/wardrobe drifted.")
```

**2. 50% Pixel-Alignment Overlay Check (`abbaskhaskhaili` locked-camera time-lapse QC):**

```python
from PIL import Image
a = Image.open("master_spring.png").convert("RGB")
b = Image.open("state_winter.png").convert("RGB").resize(a.size)
Image.blend(a, b, 0.5).save("qc_align_overlay.png")
```

**3. Headless Front-Panel Face Erasure (`consultinglab` / `shion_movie_creator`):**

```python
# Crop/mask Panel 1 head area on a 16:9 3-panel sheet so face reads from Panel 3 portrait ONLY
from PIL import Image, ImageDraw
im = Image.open("dressed_sheet_raw.png").convert("RGB")
w, h = im.size
# Adjust box [x0, y0, x1, y1] after checking sheet layout in view_file
ImageDraw.Draw(im).rectangle([0, 0, int(w * 0.34), int(h * 0.24)], fill=(217, 217, 217))
im.save("dressed_sheet_headless.png")
```

**4. Bounding-Box Poster Paste-Back (`edittextimage` / `nikiaroca`, `#5`):**  
Preserves 100% original print resolution (e.g., `2480x3508` 300 dpi) and prevents unrequested badge recoloring outside the edited text region:

```python
from PIL import Image
master = Image.open("poster_master_300dpi.png").convert("RGBA")
ai_edit = Image.open("poster_nanobanana_edit.png").convert("RGBA").resize(master.size, Image.Resampling.LANCZOS)
# Define pixel bounding box (left, top, right, bottom) containing ONLY the changed text
TEXT_BOX = (280, 1840, 1420, 2060)
patch = ai_edit.crop(TEXT_BOX)
master.paste(patch, TEXT_BOX)
master.save("poster_final_300dpi.png")
```

#### D. `ffmpeg` Assembly & Mastering Commands (`0 Credits`)

```bash
# 1. Cut-point detection (avoid 1-frame bleed on multi-beat clips) & hard trim ("Generate Long, Cut Short")
ffmpeg -i flow_take.mp4 -vf "scdet=t=4" -f null - 2>&1 | grep lavfi.scd
ffmpeg -ss 0.35 -to 4.85 -i flow_take.mp4 -c:v libx264 -crf 16 -c:a aac trimmed_beat.mp4

# 2. Slice phone/tripod take for Omni Ingredients (<=3.0s, muted) while keeping real phone audio local
ffmpeg -i tripod_master.mp4 -vn -c:a pcm_s16le master_phone_audio.wav
ffmpeg -ss 12.0 -t 3.0 -i tripod_master.mp4 -an -c:v libx264 -pix_fmt yuv420p ref_beat_3s.mp4

# 3. Previz slow-mo prep (boyp fight rule: <=10.5s -> 0.7x = <=15s for Flow Video Edit, restore 1.43x)
ffmpeg -i raw_fight.mp4 -t 10.5 -vf "setpts=PTS/0.7,scale=-2:720" -an -r 24 previz_in_07x.mp4
ffmpeg -i flow_previz.mp4 -vf "setpts=0.7*PTS" -an -r 24 previz_realtime.mp4

# 4. Zero-Credit 18-deg Dutch Angle Crop (replace 1080:1920 with 1920:1080 for 16:9) + Horizontal Un-Mirror
ffmpeg -i eye_level.mp4 -vf "rotate=18*PI/180:bilinear=1,crop=iw/1.6:ih/1.6,scale=1080:1920" -c:a copy angle_dutch.mp4
ffmpeg -i front_selfie.mp4 -vf "hflip" -c:a copy unmirrored.mp4

# 5. Trim Lyria 3.5 leading/trailing silence + apply telephone/hologram bandpass filter on TTS lines
ffmpeg -i lyria_raw.wav -af "silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_duration=0.05:start_threshold=-50dB,areverse" lyria_clean.wav
ffmpeg -i emily_line.wav -af "highpass=f=400,lowpass=f=3200,acompressor,volume=0.9" emily_phone.wav

# 6. J-Cut / L-Cut Video Join + Sidechain Music Ducking (-14 LUFS / -1 dBTP) + Film Grain + 24fps Lock
# Example: 6s sequence (Shot A 3.0s + Shot B 3.0s), Shot B TTS pre-laps 0.8s (J-cut at t=2.2s),
# music attenuated -18dB and sidechain-ducked 6-10dB under VO (attack 25ms, smooth release 450ms):
ffmpeg -i shot_a.mp4 -i shot_b.mp4 -i shot_a_foley.wav -i shot_b_tts.wav -i lyria_clean.wav \
  -filter_complex "\
    [0:v]trim=0:3.0,setpts=PTS-STARTPTS[va]; \
    [1:v]trim=0:3.0,setpts=PTS-STARTPTS[vb]; \
    [va][vb]concat=n=2:v=1:a=0,fps=24,setsar=1,noise=c0s=9:c0f=t+u[vout]; \
    [2:a]volume=0.8[afoley]; \
    [3:a]adelay=2200|2200,asplit=2[vo_mix][vo_sc]; \
    [4:a]volume=-18dB,afade=t=in:st=0:d=0.4,afade=t=out:st=5.2:d=0.8[mus]; \
    [mus][vo_sc]sidechaincompress=threshold=0.03:ratio=5:attack=25:release=450:knee=4[mus_duck]; \
    [afoley][vo_mix][mus_duck]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[aout]" \
  -map "[vout]" -map "[aout]" -c:v libx264 -crf 16 -pix_fmt yuv420p -video_track_timescale 12288 -c:a aac -b:a 256k master_final.mp4
```

*(To apply one of Shion's `.cube` LUTs right before final grain, insert `lut3d=file=grade.cube,` directly before `noise=c0s=9:c0f=t+u`.)*

---

## 2. Google Flow — Nano Banana Playbook (`2.1` vs `Pro` vs `2 Lite`)

### 2.1 Model Selector & Daily Quota Matrix

Generating and upscaling images with Nano Banana in Google Flow spends **`0` Flow video credits**; it draws from a rolling **24-hour daily image quota** starting at your first generation. *(Failed or filtered generations do not consume quota.)*

| Model | Engine & Status | Resolutions | Flow Daily Quota (`0 Video Cr`) | Max Refs (API / Flow) | Core Strengths & Thinking | When to Pick |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Nano Banana 2 Lite`** | `gemini-3.1-flash-lite-image` | **`1K` ONLY** | Shared w/ `2.1`: **400/day** (Free) · **1,000/day** (Plus/Pro/Ultra) | Up to 14 objects in spec, **NOT optimized for multi-ref or multi-turn**; no search | Ultra-fast (~4–5s) single-shot drafts | Bulk rough composition exploration, rapid ad hook mockups, single-ref tests |
| **`Nano Banana 2.1`** | `gemini-nano-banana-2.1` *(Oct 6, 2026 default workhorse)* | `1K`, `2K`, `4K` | Shared w/ `2 Lite`: **400/day** (Free) · **1,000/day** (Plus/Pro/Ultra) | Up to **14 images** (**4 characters + 10 objects**) + video input | **Mask/Ink-Based Editing**, Web + Image Search grounding, Thinking (`Minimal`/`Medium`/`High`), top product consistency | **Default production model:** keyframes, Start→End edits, relighting, sky swaps, dressing `#D9D9D9` boards, mask fixes |
| **`Nano Banana Pro`** | `gemini-3-pro-image` *(Ultra default)* | `1K`, `2K`, `4K` | **20/day** (Free) · **100/day** (Plus/Pro) · **500/day** (Ultra) | Up to **14 images** (**5 characters + 6 objects + 3 style refs**); no video | Highest multi-subject reasoning, 3 dedicated style refs, Web Search, dense typography/UI | **Protect quota for:** Master Character Turnarounds, 5-person ensembles, 3-style-ref locks, dense poster/label text (`2K` sweet spot) |

* **Flow Image Upscaling Quotas:** `2K` (`200/day` all plans) · `4K` (`200/day` Ultra-only).
* **Lifecycle Note:** `Nano Banana 2` (`gemini-3.1-flash-image`) was deprecated Oct 6, 2026 in favor of `2.1` (only needed for `512px`); original `Nano Banana` (`gemini-2.5-flash-image`) shuts down Mar 15, 2027.

### 2.2 Core Prompting Rules (Google Flow & Nano Banana)

1. **Full Descriptive Sentences (No Keyword Soups):** `[Shot type & subject] on [surface/setting]. [Lighting setup & purpose]. [Camera angle & lens] showing [key detail]. Sharp focus on [anchor].`
2. **Positive Exclusion Only (No Negative Field):** Never rely on `"no cars, no text"`; describe positive emptiness (`"an empty, deserted cobblestone street with zero traffic"`, `"a plain blank wall with nothing on it"`).
3. **Ordinal Reference Assignment:** Name inputs by index (`"Take the ceramic bottle from the first image and apply the terracotta finish from the second image..."`).
4. **Exact Quoted Typography:** Finalize copy first, enclose exact strings in `"quotation marks"`, and describe lettering visually (`"heavy matte black grotesque sans-serif centered at top"`).

---

### 2.3 Copy-Paste Ready Nano Banana Templates

#### Template 2A: Human Turnaround Sheet (`16:9` 3-Panel, Headless Default + Ruler & Side Map, `#1` `#2` `#5`)

> **Use:** `Nano Banana Pro` (master cast lock) or `Nano Banana 2.1`. Pass `Image 1 = front selfie` (and optional `Image 2 = side profile`). Use **Option A (Headless Panel 1)** by default so faces read from ONE portrait only and never beautify/drift. *(Switch to Option B—full head on Panel 1 + explicit `"put portrait face on top"`—only if needed for top-of-head snow/hat/paint framing.)*

```text
Create a 16:9 horizontal 3-panel character turnaround reference photograph on a flat, shadowless #D9D9D9 light-grey studio backdrop with zero borders, zero text captions, and zero dividers between panels.

LEFT PANEL (HEADLESS FULL-BODY FRONT):
From the collarbone down ONLY—HEADLESS FRAMING cropped strictly at the base of the neck so chin, face, and hair stay completely outside the frame. Standing straight, arms slightly away from torso, feet planted flat on the ground line. Full wardrobe top-to-toe: [top garment + sleeve termination e.g. "cuffs reaching mid-hand"], [bottom garment + hem length e.g. "full-length trousers breaking softly over shoes"], [exact footwear]. On character's own LEFT wrist (frame-right in front view): [exact accessory stack].

CENTER PANEL (FULL-BODY 180° BACK VIEW):
Exact same ground line and vertical height as Left Panel, seen cleanly from directly behind. Show rear garment seams, back of shoes, and back of hair/collar. Remember left/right flip: character's own LEFT wrist/pocket sits on frame-left in this rear view. At the far right edge of Center Panel, include one crisp thin vertical black height scale bar from 0 at boot soles to [1.75 m] at crown, ticks every 10 cm, five clean numerals only.

RIGHT PANEL (TIGHT FACE CLOSE-UP):
Large chest-up frontal portrait (or split 3/4 + strict 90° profile if hair tucked behind ear is needed) matching the exact facial geometry of the reference photo(s). [Police-sketch description: face shape, brow thickness, nose bridge/tip, lip fullness, beauty marks, hair texture]. Do not beautify, rejuvenate, slim, or symmetrize the face.

LIGHT & SKIN LOCK:
Soft even shadowless studio light, 85mm lens, neutral white balance, zero color grade. Visible skin pores, fine peach-fuzz hairs, natural skin tone unevenness, individual lash and brow hairs, matte fabric weave with slight natural creases. Photograph, not 3D render or illustration.
```

#### Template 2B: Non-Human / Creature Realism Sheet (`#1` `#2`)

**Variant 1 — Real Animal Anti-Anthropomorphism Sheet (e.g., Cat, Dog, Bird):**

```text
Photorealistic studio reference photograph on a pure seamless #FFFFFF white backdrop, 85mm lens, soft even studio lighting, generous margin around subject, zero room furniture or props.
Two clean views side by side of one real [medium-build grey-blue Scottish Fold cat]:
Left: three-quarter full-body view sitting upright on its haunches with natural folded posture.
Right: tight front portrait showing exact whisker density, iris color, ear fold, and fur markings.
STRICT ANATOMY LOCK: Real animal anatomy and proportions, four legs, paws resting naturally, slim athletic build. Keep strictly non-anthropomorphic—no human hands, no fingers, no upright human posture, no cartoon eyes.
[If dressed, isolate garments cleanly: e.g., "wearing only a small muted green canvas apron; head and paws completely bare."]
Real fur strands catching soft light, tactile photograph, not CGI or illustration.
```

**Variant 2 — Practical-Effects Creature Blend (`riemann_sloth_1027`, 4 Refs on `Nano Banana 2.1`/`Pro`):**

```text
Direct-flash practical-effects makeup studio test photograph on dark charcoal-grey seamless paper, hard camera shadow behind subject, 35mm lens, slight sensor noise, natural unsaturated colors, NOT CGI and NOT cinematic.
Using the first image strictly as the 3-meter silhouette and anatomical posture (remove any sculpted straps or tags so skin continues seamlessly), wrap the creature completely in real biological textures:
- Torso and limbs: wet folded slate-brown giant salamander skin from the second image.
- Joint plates and claws: matte pitted near-black emperor scorpion chitin from the third image.
- Eyes: dull wet blue-grey scallop mantle eyes from the fourth image, non-glowing and organic.
Full body centered with clear margins. No glowing energy, no specular plastic sheen, no text.
```

#### Template 2C: Empty Spatial Location Plate (1 Camera Wall Per Plate, `LEFT`/`RIGHT` Anchors, `#1` `#2`)

> **Golden Rule (`shion_movie_creator` & `kaye`):** Never put people, animals, or readable signage inside empty plates, and build a **separate reverse-angle plate** for OTS/reverse shots (`1 plate = 1 camera direction`).

```text
Photorealistic 16:9 architectural interior plate photograph, chest-height 35mm lens, deep sharp focus, completely empty room with zero people, zero animals, and zero readable text or logos (any wall sign or screen is a plain blank pale rectangle).
TIME & LIGHT PHYSICS: [e.g., "Deep blue dusk outside; multiple warm tungsten practicals lit inside—overhead ceiling fixture plus corner floor lamp—providing clear directional key light from frame-left with soft shadow falloff toward frame-right and cool monitor spill near the archway."]
EXACT SCREEN GEOGRAPHY (LOCKED):
- FRAME-LEFT: [Landmark 1 + exact distance/scale, e.g., "wide open plaster archway leading into a dim kitchen, pale countertop edge visible inside"].
- CENTER / BACKGROUND: [Dominant architectural wall + floor material + hero furniture].
- FRAME-RIGHT: [Landmark 2, e.g., "heavy dark walnut front door with dull brass latch and coat rack beside it"].
SURFACE DISCIPLINE: Matte painted walls, dull aged brass, worn fabric weave, clean ungrained master photograph. No HDR glow, no lens flare streaks, no watermark.
```

#### Template 2D: `#D9D9D9` Wardrobe Board & Charcoal Base Dressing (`consultinglab`, `#5`)

**Step 1 — Flat-Lay Garment Board (`Nano Banana 2.1`, `16:9`):**

```text
Take ONLY the color pattern and textile weave of the garment from the first image; completely ignore the model's face, body, pose, and background.
Studio flat-lay product photograph straight down from above against a solid #D9D9D9 light-grey backdrop, flat shadowless overhead light, deep focus edge-to-edge, zero vignette.
Layout: 1 horizontal row of 2 equal cells with no dividing lines or borders.
- Left cell: exact [garment type, e.g. "cropped 1980s washed denim jacket"] laid flat face-up front view, sleeves angled slightly outward.
- Right cell: exact same garment at identical scale laid flat face-down back view.
Visible real fabric grain, subtle stitching, natural faint wear creases along elbows and hem (never CGI-perfect). Zero mannequins, zero text, zero tags or price labels.
```

*(For shoes, prompt `4` upright views in a row: front, inner side, heel, outer side. For small props, prompt top view + side profile.)*

**Step 2 — Dress the Charcoal-Grey Base Sheet (`Nano Banana 2.1`, up to 6 boards):**  
*(Always dress over a fitted **matte charcoal-grey short-sleeve tee + straight trousers + charcoal socks** on `#D9D9D9`—never underwear, white, or pure black—and name EVERY boundary so nothing stays charcoal!)*

```text
Using the character identity, pose, proportions, and 3-panel #D9D9D9 studio layout from the first image, dress the character exclusively in the garments and shoes from the attached boards:
- Replace the charcoal tee with the garment from the second image, ending cleanly at the hip bone.
- Replace the charcoal trousers with the trousers from the third image, reaching down to break softly over the ankles.
- Put the shoes from the fourth image onto both feet, matching left/right perspective in front and back panels.
Keep the character's exact face in the right portrait, exact hands, body proportions, neutral #D9D9D9 background, and height scale identical. Nothing of the matte charcoal-grey base outfit from the first image remains visible.
```

#### Template 2E: Start→End Keyframe Single-Change Edit & Match-Cut Pair (`#3` `#5` `#7`)

> **Golden Rule (`Dreamdrive`, `artlist`):** Never generate an End Frame from scratch! Create it by single-change editing the approved Start Frame in **`Nano Banana 2.1`** (using **Mask/Ink-Based Editing** whenever altering backgrounds, sky, props, or signs).

**Single-Change Edit / Match-Cut (`gerydt` Wheel→Plate pattern):**

```text
Using the provided image (masking everything except the boy's hands, forearms, and grip geometry), change ONLY the F1 steering wheel into a plain white ceramic dinner plate of the exact same diameter and tilt angle, and replace the F1 helmet, racing suit, and cockpit background with the boy's messy brown hair, soft blue cotton t-shirt, and a warm golden-lit family kitchen table behind him.
Explicitly preserve the boy's exact hand position, finger placement, wrist height, camera focal length, and horizontal frame coordinates completely identical. Keep everything else the same.
```

**Locked-Camera Era / Sky-Only Mask Edit (`abbaskhaskhaili`):**

```text
Edit ONLY the sky and seasonal foliage light in the provided master frame. Keep the camera angle, horizon line at 45% height, foreground scarecrow glove at frame-left, right oak tree trunk, and bottom fence post in their exact pixel positions. Replace the summer blue sky and cumulus clouds with a cold slate-grey autumn overcast sky and scatter fallen amber leaves across the mud path. Preserve every untouched structural edge identically.
```

*(Note: Once a building collapses or landscape permanently changes, chain subsequent states from the **previous era image**, not the original intact master, or destroyed structures resurrect!)*

#### Template 2F: Anti-Slop iPhone & Cinematography Realism Look Lock (`#2` `#3`)

**1. Raw Anti-Gloss iPhone UGC Frame (`parametricparrot1529`, `Nano Banana Pro`/`2.1`):**

```text
Create one raw, believable iPhone photograph, 4:5 vertical, 2K resolution.
Take ONLY the facial identity and natural body proportions from the attached reference images; completely ignore their clothes, pose, lighting, and backgrounds.
Subject: [police-sketch facial landmarks + exact hair + 1 signature accessory e.g. tortoiseshell glasses]. Do not beautify, rejuvenate, slim, symmetrize, or reshape her face. Wearing [ordinary unstyled everyday knitwear with real fabric texture].
Camera & Setting: Another person takes the photo on a handheld phone at chest level; this is not a selfie. She stands in a plain everyday apartment hallway beside a dull white doorframe and bare plaster wall, looking casually mid-thought slightly off-lens.
Light & Imperfections: Overcast daylight from one side window only, ordinary smartphone auto-exposure and auto-white-balance, slight handheld softness, deep crisp smartphone focus, visible skin pores, fine peach fuzz, faint redness around nose, natural lip creases, and stray hairs.
Avoid: beauty filter, plastic skin, retouching, AI gloss, cinematic color grading, HDR, DSLR polish, artificial portrait-mode bokeh, studio softboxes.
```

**2. 3-Line Cinema Anti-Plastic Look Lock (`rahamthebuilder` — paste into Start Image FIRST):**

```text
LOOK: Light from one side—one warm directional key light from frame-left while the far cheek and background fall into soft natural shadow. Unretouched skin with visible pores, subtle unevenness, and tiny highlight sheen only where direct light hits. Fine 35mm organic film grain across the image. No plastic skin, no soft even studio fill, no digital airbrushing.
```

**3. 2D Retro Cel Anime Lock (`alpius` — ban photo words!):**

```text
STYLE LOCK: Mid-1990s Japanese theatrical cel animation frame. Crisp hand-inked black outlines with subtle line-weight variation, strictly flat matte cel color fills with one hard-edged shadow plane (zero soft airbrush gradients), hand-painted gouache background with visible brush texture, grounded realistic adult body proportions. Attach colors strictly to nouns: [moss-green wool coat, dark slate corridor, single warm amber lamp spill].
Strictly 2D traditional animation frame: NOT 3D, NOT CGI, NOT photoreal, NOT glossy, NO depth-of-field blur, NO cinematic lighting, NO octane or 8K render look.
```

---

## 3. Google Flow — Gemini Omni 1.2 Flash (& Veo 3.1 Lite) Playbook

### 3.1 Verified Spec, Cost & Lifecycle Table (Dec 2026)

> **CRITICAL DEC 5, 2026 LIFECYCLE ALERT:** On **December 5, 2026**, Google Flow retires **`Veo 3.1 Fast`**, **`Veo 3.1 Quality`**, and **`Omni Flash 1.1`**. **`Veo Extend`** retired **November 5, 2026**. Route every Flow video generation strictly to **`Omni 1.2 Flash`** or **`Veo 3.1 Lite`**.

| Specification | `Gemini Omni 1.2 Flash` (Flagship) | `Veo 3.1 Lite` (Budget 720p Baseline) |
| :--- | :--- | :--- |
| **Output Switch (MANDATORY)** | **Flip default `x2` → `x1`** before clicking Generate! | **Flip default `x2` → `x1`** |
| **Supported Durations** | **3–10s** (Free tier; peak block ~14–17 UTC) · **3–15s** (Plus/Pro/Ultra) | **4s, 6s, or 8s** fixed durations |
| **`Frames` (First / First+Last)** | **Web-only:** **3–10s** when supplying BOTH Start+End (`3–15s` single Start frame on Plus+) | **4s, 6s, or 8s** (`First` and `First and last`) |
| **`Ingredients` (Refs to Video)** | **3–10s** (Free) / **3–15s** (Plus+); max **6 images** API (keep **2–3** in Flow UI!) + up to **3 videos ≤3s** (`1` video ≤3s for 11–15s) | **8s ONLY**; max **3 reference images** (no video refs) |
| **`Video Edit` (`Materials`)** | **3–10s** Free / **3–15s** Plus+ upload; up to **3 conversational turns**; blocked on uploaded clips in **EEA/UK/CH**; **`Insert`/`Remove`/`Camera` blocked on extended clips** | **Not supported** |
| **`Extend` (`Omni Extend`)** | **+3–10s/turn** up to **30s total** (Plus/Pro/Ultra & **Web-only**; 10s lookback; up to 3 image refs; `@Voice` drops) | **Not supported** |
| **Credit Math (`x1` output)** | **`360p`**: **`1 cr/s`** (`1–10s`), **`2 cr/extra s`** (`11–15s` → `20 cr`)<br>**`720p`**: **`3 cr/s`** (`1–10s`), **`6 cr/extra s`** (`11–15s` → `60 cr`)<br>**Edit / Extend**: same per-sec rate | **`720p` flat:** **`10 credits/clip`** (`5 credits` on Ultra; `0 cr` Lower Priority queue on `$199.99` Ultra 20x) |
| **Upscale Cost & Paths** | **`1080p`** (Plus+): **`0 cr`** (`1–10s`), `+1 cr/extra s` (`15s` = `5 cr`)<br>**`4K`** (Ultra): **`50 cr`** (`1–10s`), `+5 cr/extra s` (`15s` = `75 cr`)<br>*(Paths: `360→720/1080`, `720→1080/4K`; `1080→4K` excluded)* | **`720p` only** in Flow |
| **Aspect Ratios & Audio** | `16:9` / `9:16` (`24 fps`); native single-pass audio (**English** fully evaluated); SynthID + C2PA | `16:9` / `9:16`; native `720p` audio; SynthID |

* **Credit Plan Pools:** All tiers get **`50 credits/day`** (resets 24h after first spend, no rollover). Plus (`$4.99`) adds `+200/mo`; Pro (`$19.99`) adds `+1,000/mo`; Ultra adds `+10,000` or `+25,000/mo`.
* **Default Savings Rule:** Stay `<=10s` whenever possible (`11–15s` bills **double per second**!), draft motion at **`360p x1`** (`1 cr/s`), verify via `view_file` + Binary Drift Check, and upscale `<=10s` winners to **`1080p` (`0 cr` subscribers)** — or route static/single-beat `8s` B-roll to **`Veo 3.1 Lite` (`10 cr`)**.

---

### 3.2 Exact Google Flow Mode Routing & Gotchas

| Need | Exact Flow Mode & Model | Verified Constraints & Gotchas |
| :--- | :--- | :--- |
| **Pure concept / no assets yet** | `Text to Video` (`Omni 1.2 Flash` or `Veo 3.1 Lite`) | Set **`16:9` vs `9:16` in prompt-box Settings** (text cannot override). Start with camera/shot size first or Omni invents cuts. |
| **Multi-shot / character + location carryover** | `Ingredients` (`Omni 1.2 Flash` `3–10s`, or `Veo 3.1 Lite` `8s ONLY`) | Attach **2–3 clean ingredients** (1 sheet + 1 location + 1 prop). **NEVER re-describe traits** already visible in the sheet. **NO deprecated XML tags** (`<FIRST_FRAME>`, `<IMAGE_REF_1>`)—use plain English or `@AssetName`. **Ref video audio is IGNORED.** |
| **Exact composition / previz / match cut** | `Frames` (`First`, or `First and Last`, `Omni 1.2` Web-only `3–10s` or `Veo Lite` `4/6/8s`) | **Cannot enable `Frames` + `Ingredients` simultaneously.** Fuse character+set in `Nano Banana` first, then run `Frames`. Inside Flow, hover a clip and click **`Save frame`** before selecting it as a Frame. |
| **Fix wall, relight, swap prop, switch aspect** | `Video Edit` (`Materials` → `Omni 1.2 Flash` `<=15s`) | Upload via `+`, click **`⋮ -> Add to prompt`**. Keep `<=1–2` turns (`~45ms` audio drift/turn). Unavailable for uploaded clips in **EEA/UK/CH**. **`Insert`/`Remove`/`Camera` blocked after `Extend`!** |
| **Continue winning shot past 10s** | `Extend` (`Omni Extend`, Plus+ & Web-only) | Click `+` on clip timeline; reads final `10s` lookback up to `30s` max. Restate off-screen wardrobe/room tone; **`@Voice` drops out** across `Extend`. |
| **Free prompt ideation & memory** | `Flow Agent` + `Agent Instructions` (`0` credits) | Set **`Confirm before generating = Always`** and **`x1`** outputs; add `"no text, no titles, no signatures"` in `Agent Instructions`. |

---

### 3.3 Copy-Paste Omni 1.2 Flash (& Veo 3.1 Lite) Video Prompt Templates

#### Template 3A: Multi-Beat Scripted Scene (`Ingredients`, `<=10s` Optimal, `#1` `#2`)

> **Compressed Kaye + Shion Grammar for Omni 1.2 Flash:** Plain English, **no deprecated `<tags>`**, **no JSON**, `2–3` camera modifiers max, `"Change BOTH shot size and camera move"` across internal cuts (same room side only), `Frame 0` already moving, and concise negatives at end.

```text
Single continuous 8-second scene (or 2 same-side cuts), 16:9, 35mm film lens, natural skin texture, organic film highlight roll-off.

REFERENCES (SINGLE JOB PER ASSET):
- Use @char_sheet ONLY for the woman's face, hairstyle, and exact burgundy wool coat (ignore its grey studio background, panel borders, and flat studio light). Relight her naturally to match @kitchen_plate.
- Use @kitchen_plate for the exact room layout and warm evening tungsten practical lighting (frame-left hallway archway, wooden table center, window at frame-right).

SCREEN BLOCKING & STATE:
Count of people: 1. Frame 0: She is ALREADY stepping smoothly from frame-left toward the center table, eyes focused on the porcelain mug—never looking into the camera lens.

TIMED BEATS:
- [0.0s–3.5s] MEDIUM WIDE, slow physical dolly push-in (foreground table edge slides past, not a zoom): She stops at frame-left of the table, drops her keys beside the mug with realistic table weight, and exhales quietly.
- [3.5s–8.0s] HARD CUT TO CLOSE-UP 85mm locked-off tripod (frame-right side light, far cheek in soft shadow): She lifts the mug in her left hand only, blinks naturally, and speaks calmly toward frame-right: @Voice: Clara says softly: I told you the train wouldn't wait.

AUDIO & EXCLUSIONS:
Audio: Quiet apartment room tone, soft key clink on wood, ceramic lift. No background music, no score, no subtitles, no on-screen captions, no morphing, no duplicate hands, no looking at lens.
```

#### Template 3B: Frame Interpolation / Match Cut / Hidden Cut (`Frames`, `3–10s`, `#3`)

> **Rule:** Because Start (and optional End) images already lock composition, wardrobe, and light, prompt **ONLY motion, physics, camera trajectory, and sound**!

**Match Cut (`Frames: First + Last`, `4–6s`, `Omni 1.2 Flash` or `Veo 3.1 Lite`):**

```text
Single continuous 4-second shot, 16:9, no cuts, real-time motion.
Use the first image as the exact opening frame and the second image as the exact closing frame.
Camera remains smoothly locked onto the centered hands gripping the round rim at identical scale and screen height. Over seconds 1.5 to 2.5, a rapid light and environment snap transforms the cockpit wheel seamlessly into the ceramic dinner plate while the hands and grip stay frozen in place, ending as the boy blinks and gives a subtle half-wink toward frame-right.
Audio: Sharp race engine roar cuts abruptly at 1.8s into warm quiet kitchen room tone and distant plate clink. No music, no text, no morphing fingers.
```

**Bullet-Time Frozen Orbit (`Frames: First Frame`, `4–5s`, `nnikiw` / `stejalov`):**

```text
Bullet-time frozen moment, 4 seconds, 9:16, 24fps, no cuts.
Use the uploaded image as the exact opening frame. Time is completely frozen: the splash crown, every liquid droplet, and glass position remain rigid like sculpted glass in mid-air. Nothing moves except the camera.
CAMERA: Smooth, continuous gimbal arc orbiting 90 degrees around the centered cup at constant height and radius, showing true 3D foreground-to-background parallax across suspended droplets while room lighting stays fixed.
Audio: Subtle high-speed air whoosh only. No music, no dialogue, no melting droplets, no extra objects.
```

#### Template 3C: Previz-Guided Shot (`#4`)

**Route 1 — Highest Precision (`Nano Banana` Restyled Start+End Frames → `Omni 1.2` `Frames`, `3–10s`):**  
Restyle Frame 0 and End Frame first via Template 2E / `Nano Banana 2.1`, then run Template 3B (`Frames`) with **zero** mention of `"3D"` or `"greybox"`.

**Route 2 — Motion-Clip Guided (`Ingredients`: `<=3s` Previz Clip + `1–2` Styled Sheets, `<=10s` out):**

```text
RULE #1 (SPATIAL & MOTION GUIDE ONLY): The attached 3-second video is a coarse 3D spatial and camera blockout ONLY. Follow its exact camera path, focal perspective, subject screen positions, and timing, but NEVER copy its grey clay walls, colored proxy surfaces, or stiff sliding movement. Replace every proxy completely:
- The red capsule is @char_hero moving with real athletic human stride and natural weight.
- The red sphere gliding below the rider IS the matte black motorcycle from @bike_sheet, leaning dynamically into turns with spinning spoked wheels, suspension compression, and kicked-up desert dust.
- The grey terrain is the sunlit sandstone canyon from @desert_plate.
Single continuous shot, 35mm lens, handheld tracking stability, warm afternoon side sunlight with natural lens dust.
Audio: Gravel tire crunch, low engine growl, dry canyon wind. No music, no dialogue, no grey geometry, no floating blocks, no text.
```

#### Template 3D: Surgical `Video Edit` (`Omni 1.2 Flash`, `<=15s`, `#7`)

> **Mandatory Checks Before Running `Video Edit`:**  
> 1. Confirm you did **NOT** run `Omni Extend` on this clip (`Insert`/`Remove`/`Camera` are blocked on extended clips!).  
> 2. Upload via `+` → click **`⋮ -> Add to prompt`** (confirm thumbnail sits in prompt bar).  
> 3. Cap at **1–2 conversational turns** (max 3 allowed; ~45ms audio drift per edit). Never use generic `"background"` if a stand/table shouldn't shift—name exact surfaces!

* **Object / Weather / Surface Edit (`1` Change Only):**
  ```text
  Change ONLY the painted plaster wall behind the product bottle to deep matte navy limewash plaster with soft afternoon window shadow falling across it from frame-left. Keep the glass bottle, label lettering, tabletop marble, contact shadows, hand motion, camera move, and original audio completely identical. Keep everything else the same.
  ```
* **Two-Edit Stack (Numbered List):**
  ```text
  1. Change the character's jacket to weathered dark olive waxed canvas.
  2. Add light steady raindrops streaking down the exterior glass window behind her.
  Keep her face, performance, camera framing, room furniture, and timing completely identical.
  ```
* **Camera Angle Re-Shoot (`Video Edit -> Camera`, static single shots only):**
  ```text
  Re-shoot this exact moment from a locked high-angle 45-degree camera positioned near the front-right ceiling corner looking down toward the desk. Keep every character movement, gesture, eyeline, mouth movement, prop position, and lighting identical to the input clip. Nobody looks into this new camera. Static locked-off shot, no cuts, no slow motion. Keep everything else the same.
  ```
* **Post-Approval Aspect-Ratio Switch (`16:9` → `9:16`):**
  ```text
  Switch the aspect ratio to 9:16 vertical, reframing cleanly to keep the speaker and hero mug centered in the middle safe zone while preserving all lighting, expressions, dialogue, and action timing identical.
  ```

#### Template 3E: `Omni Extend` Continuation (`+3–10s`, Plus/Pro/Ultra Web-Only)

> Remember: `Omni Extend` reads only the **final 10 seconds**, resets clock references to `0.0s`, drops `@Voice` ingredients, and locks out future `Insert`/`Remove`/`Camera` edits. Attach up to `3` key image refs and **restate wardrobe + room layout**!

```text
Continue seamlessly from the final frame of the clip for 6 seconds, 16:9, single continuous take, no cuts.
RESTATED CONTINUITY: The woman (in her dark burgundy wool coat, hair tucked behind left ear, matching @char_sheet) remains beside the center wooden table in the warm tungsten-lit kitchen (archway frame-left, heavy door frame-right).
CONTINUATION ACTION (0.0s–6.0s): Slowly pulling back on a level dolly toward the frame-left archway, she sets the porcelain mug down firmly onto the coaster, glances once toward the darkened window at frame-right, and steps quietly out frame-left as the practical lamp dims slightly.
Audio: Soft ceramic click on wood, quiet footsteps retreating, warm apartment room tone. No music, no dialogue, no sudden light jump, no extra people.
```

#### Template 3F: Concise Anti-Morph Exclusion Tail (Flow-Safe Replacement for Bloated Caps)

Append **1–2 short plain-English sentences** tuned to the shot's failure risk (Omni ignores long repetitive ALL-CAPS negative blocks):

* **Photoreal Narrative / Dialogue:** `Strict exclusions: no background music, no subtitles or captions, no looking into the camera lens, no plastic airbrushed skin, no extra limbs or merged fingers, no duplicate characters.`
* **Animal / Creature Shots:** `Strict exclusions: real four-legged animal anatomy only, never bipedal, no human hands or fingers, no cartoon eyes, no glowing skin, no background music.`
* **UGC / Product Hardware:** `Strict exclusions: preserve exact label spelling with zero mirror-flipping, no beauty filter, no artificial portrait-mode bokeh, no floating phones, no background music.`
* **2D / Stop-Motion Stylized:** `Strict exclusions: strictly 2D cel / rigid paper cut-out physics with zero 3D CGI gloss, no rubber bending, no depth-of-field blur, no modern digital gradients.`

---

### 3.4 Verified Two-Lane Voice, Dialogue & Dubbing Architecture (`#6`)

#### Confirmed Native Capabilities vs. Hard Flow Boundaries

| Capability | Verified Status (Dec 2026) | Operational Impact |
| :--- | :--- | :--- |
| **Native Single-Pass English Lip-Sync & Multi-Speaker** | **CONFIRMED** (`Omni 1.2 Flash`) | Generates synchronized speech + lip-sync + room tone in one pass. **English is the ONLY fully evaluated language.** |
| **`@Voice: <Name>` + `Create New Voice` + `Character Cards`** | **CONFIRMED** (`Omni Flash` → `Ingredients` → `Voices`) | Restyle a preset `Base Voice` via text `Voice Performance` + 8s `Sync` preview, bind to a `Character Card` (`1–2` images + bio), invoke via `@Voice: <Name>` (single-speaker per clip; requires `>=1` visual ingredient; **drops out on `Extend`**). |
| **Personal Avatar `@me`** | **CONFIRMED (Regional Gate)** | QR mobile audio + facial scan; **English only; unavailable in EEA, UK, Switzerland**; cannot be shared publicly or in Flow Tools. |
| **Upload External `.wav` / `.mp3` Audio Ref** | **UNSUPPORTED** | Google Flow and public Gemini API have **NO external audio upload slot** (1s audio refs are enterprise Vertex AI allowlist-only). |
| **Audio Inside Uploaded `Ingredients` Videos** | **IGNORED** | `Omni 1.2 Flash` **ignores all audio inside `reference_videos`**. |
| **Voice Editing / Dubbing Uploaded Videos** | **PROHIBITED / UNAVAILABLE** | Blocked in **all regions** by Flow policy; Flow cannot change what someone says or dub an existing video. Each `Video Edit` pass also adds `~45ms` (~1 frame) audio drift. |

#### Lane A: Flow Native On-Camera English Lip-Sync (Direct-to-Camera Beats)

1. **Create Cast Voices Upfront (`Voices` → `Create New Voice`):** Never prompt without a voice reference (which falls back to Flow's repetitive default voice). Pick distinct `Base Voice` presets per character, write a sharp `Voice Performance` cue (e.g., *"Dry, slightly gravelly 50-year-old Manhattan detective, clipped sarcastic cadence"*), test with `Sync`, save, and bind to the character's `Character Card`.
2. **Punctuation & Formatting Rule (COLON vs QUOTES):**
   * **Spoken Dialogue → COLON, NO QUOTES:** `Elena says quietly: Did you check the back lock?` *(Adding quotation marks around speech risks burning captions onto the video; always append `"No on-screen subtitles or captions"`!)*
   * **On-Screen Text / Signs → QUOTES:** `A neon storefront sign reading "OPEN LATE".`
3. **Word-Count & Mouth-Isolation Budget:**
   * Pace lines at **`2.2–2.8 words/sec`** with **20% breath/reaction handles** (`6–8 words` in `4s`, `10–12 words` in `6s`, `14–16 words` in `8s`, `18–20 words` in `10s`). Never squeeze faster speech—cut words!
   * When multiple faces share a shot, declare **`ONE MOUTH ONLY`**: *"Only Elena's mouth moves while speaking; Marcus listens silently, blinking naturally and shifting his gaze."*

#### Lane B: `Gemini 3.8 Flash TTS` + `ffmpeg` Hybrid Sync Workflow

Use **Lane B** for: **(1)** Narration & Voiceover, **(2)** Non-English dialogue & authentic regional accents, **(3)** Complex multi-turn emotional acting / `|backchannel|` overlap, **(4)** Custom `Voice Design` / `30s Voice Replication` cast consistency across `20+` shots, and **(5)** Replacing garbled/drifted Flow dialogue without re-rolling video.

1. **Generate Master `Gemini 3.8 TTS` `.wav` Files First** (Section 4 below) so exact spoken durations lock your shot timings.
2. **Match Character Personas Across Lanes** if a character appears both on- and off-camera: paste the identical age/timbre/accent description into Flow's `Create New Voice` (`Voice Performance`) AND AI Studio's `Voice Design`.
3. **Generate Silent-Mouth / Cutaway Flow Video Clips** (`Omni 1.2 Flash` or `Veo 3.1 Lite` `10 cr`):
   * Always end the Flow video prompt with: **`"No dialogue, no speech, no background music; ambient room tone and subtle foley only."`**
   * Choose **zero-lip-sync-clash framing**:
     * **J-Cut Pre-Lap (`0.5–1.5s`):** Voice starts over the previous establishing/insert shot before cutting to a tight on-camera reaction.
     * **L-Cut Overhang (`0.5–2.0s`):** Speaker finishes a Lane A on-camera line, then cut to **listener reaction**, **over-the-shoulder (OTS)** behind speaker, **back-of-head**, **wide silhouette**, **masked/helmeted**, or **macro hand/product insert** while Lane B `Gemini 3.8 TTS` carries the rest of the speech!
4. **Assemble & Duck Locally in `ffmpeg`:** Overlay the `24 kHz WAV` voice track at exact frame timestamps, apply bandpass EQ (`400–3200 Hz`) for phone/radio dialogue, layer room tone + foley, and sidechain-duck `Lyria 3.5` music (`-14 LUFS`).

---

## 4. Google AI Studio — Gemini 3.8 Flash TTS / Flash-Lite TTS Playbook (`#6`)

### 4.1 Model Selector, Pricing & Persistence ("The Two Clocks")

| Spec | `gemini-3.8-flash-tts` (Flagship Acting) | `gemini-3.8-flash-lite-tts` (High-Throughput) |
| :--- | :--- | :--- |
| **Role** | Hero VO, nuanced character acting, heavy vocal bursts, tough `/IPA/`, regional accents | Draft animatic timing reads, high-volume localization, background reads (identical API schema) |
| **Languages** | **130+ languages** (auto-detected) + minority dialects | **101 languages** (excludes Finnish, Swedish, Thai, Lithuanian, Slovenian) |
| **Streaming TTFB & Context** | ~1,900 ms TTFB · `8,192` input / `16,384` output tokens (~10m 55s audio) | ~700 ms TTFB · Same token limits |
| **API Cost (thru Dec 31, 2026)** | `$0.50/1M` text in · `$9.00/1M` audio out (~`1.35¢/min`; *doubles Jan 1, 2027*; AI Studio UI free) | `$0.50/1M` text in · `$6.00/1M` audio out (~`0.9¢/min`; *doubles Jan 1, 2027*) |
| **Audio Export Format** | Complete **RIFF WAV (`audio/wav`) — 24 kHz, mono, 16-bit signed LE PCM** (unary/UI); raw `audio/l16` streaming | Same export format |

#### Casting & Voice Persistence Rules

> **Free-Tier Default vs. Paid Feature Gate:** On free Google AI Studio accounts, **`Voice Design`**, **`Voice Remixing`**, and persistent **`store=True` `voice_...` IDs** require a Paid Tier 1+ project. **Always default Lane B casting to distinct free available Studio / Speech Playground voices** (assigning a different preset per character—e.g., `Aoede`, `Leda`, `Sulafat`, `Callirrhoe`, `Puck`, `Algenib`, `Charon`, `Fenrir`) steered via `speech_metadata.style` + `<angle-bracket>` tags. Only emit `Voice Design` / `Voice Remixing` Handoff Cards when the user explicitly confirms a Paid AI Studio tier.

1. **Curated & Extended Voice Libraries (Free Available Default):**
   * **30 Curated Studio Voices:** `Zephyr` (Bright), `Puck` (Upbeat), `Charon` (Informative), `Kore` (Firm), `Fenrir` (Excitable), `Leda` (Youthful), `Orus` (Firm), `Aoede` (Breezy), `Callirrhoe` (Easy-going), `Autonoe` (Bright), `Enceladus` (Breathy), `Iapetus` (Clear), `Umbriel` (Easy-going), `Algieba` (Smooth), `Despina` (Smooth), `Erinome` (Clear), `Algenib` (Gravelly), `Rasalgethi` (Informative), `Laomedeia` (Upbeat), `Achernar` (Soft), `Alnilam` (Firm), `Schedar` (Even), `Gacrux` (Mature), `Pulcherrima` (Forward), `Achird` (Friendly), `Zubenelgenubi` (Casual), `Vindemiatrix` (Gentle), `Sadachbia` (Lively), `Sadaltager` (Knowledgeable), `Sulafat` (Warm).
   * **`2,000+` (`2,089`) Extended Voice Library:** Filterable via `GET /v1beta/voices` / Voice Library starter template (`language_code`, `region`, `accent`, `gender`, `pitch`, `persona`, `context`)—note AI Studio's basic Speech Playground dropdown surfaces ~`70` voices directly.
2. **Voice Design (`type: "prompted"` — Paid Tier 1+):** Describe **immutable vocal traits** in **1–2 concise sentences** (`age, gender, timbre/texture, regional accent, baseline cadence`) to mint a reusable `voice_...` ID.
3. **Voice Remixing (Launched Nov 4, 2026 — Paid Tier 1+):** Pass any prebuilt, Extended Library, or designed voice as `base_voice` (`type: "prompted"`) with relative tweaks (*"slightly older, warmer, slower conversational cadence"*) to spin non-destructive `voice_...` variants.
4. **30-Second Consented Voice Replication (`type: "replicated"`):** Supply **`10–30s`** natural casual speech (`source_audio`, `15–20s` unscripted talk > stiff reading) + Google's verbatim spoken **`consent_audio`** recorded on the exact same mic in the same quiet room (`24 kHz` mono PCM WAV). Automated verification rejects mismatched mics or pre-watermarked synthetic audio. **REGIONAL BLOCK:** Unavailable in AI Studio in **Illinois, Texas, EEA, UK, Switzerland, and India**.
5. **The Two Clocks (Expiration Trap!):**
   * **`store=True` → `voice_...` ID:** Requires **Paid Tier 1+** project; **200 stored voices max per project** (shared across Design/Remix/Replication); **1-year TTL** from creation/last use.
   * **`store=False` → `voicekey_...` key:** **Voice Replication only**; **expires in 7 days!** Always save Voice Design prompt strings in your `project_bible/` and prefer `store=True` for multi-week shoots.

---

### 4.2 Exact Gemini 3.8 Prompting Rules (Breaking Migration From 3.1!)

1. **Verbatim `text` Rule:** Input `text` is read **100% verbatim**. Never put `"Say cheerfully:"`, `"Speaker 1:"`, or `[laughs]` / `(whispering)` inside `text`—3.8 will speak stage directions out loud!
2. **`speech_metadata.style` (Short 2–5 Word Delivery Only):**
   * Use `style` strictly for **turn-level mood/pace/volume**: `"whispering"`, `"out of breath"`, `"muttering"`, `"sarcastic"`, `"speaking rapidly"`, `"speaking slowly"`, `"monotone and flat"`.
   * Leave `style` **empty** for baseline natural reads first.
   * **NEVER put legacy `Audio Profile` / `Director's Notes` paragraphs or immutable persona traits (age/gender/accent) in `style`**—that is the #1 documented cause of **voice drift** in Gemini 3.8!
3. **Confirmed `<angle-bracket>` Inline Vocal Tags (REPLACED 3.1 `[brackets]`!):**
   * Always write tags in **English** even when scripting Spanish, Japanese, Hindi, etc. Human non-speech vocalizations only (not general SSML):
     * **Breathing:** `<breath>`, `<heavy breath>`, `<exhales>`, `<pant>`, `<sigh>`
     * **Laughter:** `<laugh>`, `<chuckle>`, `<giggle>`, `<snicker>`, `<cackle>`
     * **Reactions:** `<gasp>`, `<cough>`, `<sneeze>`, `<throat-clearing>`, `<snort>`
     * **Emotional Sounds:** `<sob>`, `<cry>`, `<whimper>`, `<groan>`, `<yawn>`
     * **Pauses & Interjections:** `<short pause>`, `<long pause>`, `<tsk>`, `<argh>`
4. **Emphasis, Disfluencies, Phonetics & Overlap:**
   * **Stress:** `ALL CAPS` (`"This is a VERY bad idea."`)
   * **Cadence & Hesitation:** `,`, `--`, `...`, `"Oh uh yeah... hm"`
   * **Phonetics:** **`/IPA/`** between slashes (`/niːv/`, `/ʃɪˈvɔːn/`)
   * **Backchannels & Overlap (`flash-tts`):** **`|reaction|`** pipes mid-line (`"So the shoot is Friday |oh hmm| are the lights booked?"`, `"Hello |oh| there |my| goodness..."`)
5. **Chunk Limits & Multi-Speaker Stability Workarounds (Verified Dev-Log Mitigations):**
   * **Chunk Limit (`<250 words` / `<30s`):** Single calls exceeding `~290` words split internally and re-anchor without prior audio context, causing **`0.8–2.1 dB` volume jumps** and booth/timbre shifts. Split scripts into **scene beats `<250 words` (`<30s`)**!
   * **Two-Speaker Rule (`Prebuilt` vs `Custom`):** Native single-request 2-speaker mode supports **2 prebuilt voices** (`speech_config` + `speech_metadata.speaker`, or `Name (style): line` in Speech Playground) and still carries **Line-5 turn-bleed risk** on long `6–11` turn calls. **Rules:**
     1. Cap 2-speaker prebuilt calls at **`2–4` alternating turns (`<30s`)** with contrasting pitch/gender voices.
     2. For **custom `Voice Design` (`voice_...`) or `Voice Replication` characters** (or `3+` speakers), generate **each character's turn as a separate single-speaker request** and stitch/overlap cleanly in `ffmpeg`!

---

### 4.3 Copy-Paste Gemini 3.8 TTS Templates

#### Template 4A: Character Voice Design Card (Save to `project_bible/voices.md`)

```yaml
character_id: char_elena
voice_source: Google AI Studio -> Voices -> Voice Design (store=True)
voice_design_prompt: >
  A sharp, grounded woman in her late 30s with a slight Chicago accent,
  warm low-mid chest register, understated dry conversational cadence, no announcer polish.
# Optional Voice Remix variant (same character exhausted):
# base_voice: <voice_elena_id> | remix_prompt: "slightly breathier, quieter, and slower, as if after midnight"
matching_flow_voice_performance: >
  Make the voice sound like a grounded late-30s woman with a subtle Chicago accent, calm dry cadence.
```

#### Template 4B: Single-Speaker Hero Narration / OTS Line (`<250` words)

* **AI Studio Speech Playground / API `style` (`speech_metadata.style`):** `"quiet, wry, slightly tired"`
* **Verbatim `text`:**
  ```text
  <exhales> Look, I checked the manifest twice. <short pause> Every crate from /ʃɪˈvɔːn/ Logistics was cleared before dawn-- <sigh> except THIS one.
  ```

#### Template 4C: 2-Speaker Prebuilt Banter (`<=4` Turns, `<30s`, `gemini-3.8-flash-tts`)

* **Speaker Config:** `Speaker A = Algenib` (Gravelly) · `Speaker B = Aoede` (Breezy)
* **Turn 1 (`Speaker A`, `style: "deadpan, unimpressed"`):**
  `You told me the van started on the first try |uh huh| didn't you.`
* **Turn 2 (`Speaker B`, `style: "cheerful, defensive"`):**
  `<chuckle> Technically it turned over on the THIRD try, <short pause> which is basically the first if you count the cold!`
* **Turn 3 (`Speaker A`, `style: "muttering, dry"`):**
  `<groan> Great. <short pause> Grab the jumper cables.`

#### Template 4D: Local `ffmpeg` Stitch for Custom `Voice Design` / Multi-Character Turns

When characters use custom `voice_...` IDs (cannot share one multi-speaker API call), export `turn_01_elena.wav`, `turn_02_marcus.wav`, `turn_03_elena.wav` and overlap cleanly (`150 ms` rapid interruptions or `400 ms` beat pauses):

```bash
# Rapid-fire overlap stitch: Turn 2 interrupts 150ms before Turn 1 finishes; Turn 3 enters cleanly at t=4.1s
ffmpeg -i turn_01_elena.wav -i turn_02_marcus.wav -i turn_03_elena.wav \
  -filter_complex "\
    [1:a]adelay=2450|2450[t2]; \
    [2:a]adelay=4100|4100[t3]; \
    [0:a][t2][t3]amix=inputs=3:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=11[dialogue]" \
  -map "[dialogue]" -ar 24000 -ac 1 -c:a pcm_s16le scene_dialogue_24k.wav
```

---

## 5. Google Flow Music (`Lyria 3.5`) Playbook (`#6`)

### 5.1 Workspace, Models & Plan Linkage

* **Official Surface:** **`flowmusic.app`** (NO hyphen; separate from `flow.google.com`, same Google account). Tick the **Google One benefits** checkbox on first login so Google AI Plus (`3,000 cr/mo` Starter), Pro (`10,000 cr/mo` Plus), or Ultra (`30,000 cr/mo` Member) credits carry over. Free accounts get daily refills (`2` concurrent) plus **Turntable** A/B rating bonus credits—and **still get full WAV/MP3/M4A + 4-stem downloads**.
* **Models:** `lyria-3.5` (structured ~`1–3 min` tracks; default in `flowmusic.app`), `lyria-3-pro-preview` (tighter adherence to sub-minute timestamps), `lyria-3-clip-preview` (fixed `30s` stings/motifs).
* **Visual Mood Conditioning:** Upload up to **`10` reference images** (`Add -> Photos`—e.g., your approved Hero Style Frame or Location Plate) to match sonic texture to color palette.

### 5.2 The 3-Marker Locked-Cut Brief & Prompt Grammar

Because Flow Music does not inspect a video timeline, lock your silent cut (`cut-v1`) first, mark **3 exact cue timestamps**:
1. **Wake up** (where pulse/music enters cleanly after the opening hook or first spoken sentence)
2. **Main Lift** (the visual demo reveal, match cut, or emotional turn)
3. **Clean Resolve** (exact final frame—no long reverb tail bleeding past black)

**Exact Prompt Formula (No Negative Prompt Field Exists!):**
`[Genre & Film Purpose] + [1–2 Word Mood] + [Specific Named Instruments] + [BPM, Time Signature & Key] + [3-Marker Structure / Timestamps] + ["Instrumental only, no vocals. Leave room for narration."]`

* **Mandatory Anti-Vocal Lock:** Lyria 3.5 defaults to singing lyrics! For film underscore, **omit lyrics**, write **`"Instrumental only, no vocals"`** (and `"no drums"` if ambient), write **`"Leave room for narration."`**, AND turn ON the **`Instrumental` toggle** in Flow Music advanced settings. Never name copyrighted artists—describe vocal/instrument timbre instead.

---

### 5.3 Copy-Paste Flow Music (`Lyria 3.5`) Templates

#### Template 5A: 60s Product / Explainer Underscore (Dialogue-Safe)

* **Settings:** `Instrumental`: **ON** · `Allow community remix`: **OFF** · `Duration target`: `60s`
* **Prompt:**
  ```text
  Instrumental electronic underscore for a 60-second product film. Restrained and curious at first, then quietly confident. Soft analog synth pulse, muted brushed percussion, and warm sub bass pads. 112 BPM, 4/4, C minor. Instrumental only, no vocals, no lead melody solo. Leave room for narration.
  [0:00 - 0:12] Intro: minimal dry synth pulse only, wide open midrange for opening speech.
  [0:12 - 0:34] Pulse: add soft muted percussion groove.
  [0:34 - 0:46] Build: warm pad swell rising gently.
  [0:46 - 1:00] Main Lift and Resolve: confident full groove lifting at 0:46, resolving cleanly to a crisp end at 1:00 with no long reverb tail.
  ```

#### Template 5B: 30s Narrative Emotional Score (`6/8` Waltz / Period Feel)

* **Settings:** `Instrumental`: **ON** · `Allow community remix`: **OFF**
* **Prompt:**
  ```text
  Intimate acoustic chamber score for a 30-second narrative short film. Wistful and warm. Solo felt piano, soft plucked harp, warm legato cello, and gentle brushed strings. 96 BPM, 6/8 time signature, D major. Instrumental only, no vocals, no pop drums, no trailer booms, no finger snaps. Leave room for narration.
  [0:00 - 0:14] Quiet felt piano and sparse harp motif.
  [0:14 - 0:24] Emotional swell as cello and warm strings enter together.
  [0:24 - 0:30] Gentle quiet resolution landing softly at 0:30.
  ```

#### Template 5C: 15s Short-Form Hook / Ad Sting (`140 BPM`)

```text
High-energy modern trap underscore for a 15-second vertical hook. Punchy 808 sub bass, crisp minimal hi-hats, short plucked dark bell motif. 140 BPM, 4/4. Instrumental only, no vocals. Duration: 15 seconds. Immediate pulse at 0:00, hard drop at 0:03, abrupt clean stop at 0:15.
```

#### Template 5D: Vocal Track / Music Video (`Lyrics:` Header Format)

```text
Moody indie-pop song for a night-drive short film. Smoldering, nostalgic. Warm chorus-drenched electric guitar, tight live snare, pulsing bassline. 118 BPM. Smoky, breathy female alto with slow natural vibrato.
Lyrics:
[Verse 1]
Streetlights blur along the wet glass
(hold on, hold on)
Checking mirrors as the mile markers pass
[Chorus]
We keep driving past the red line tonight
```

---

### 5.4 Stems, Surgical Section Edits & Critical Production Caveats

1. **Iterate Without Re-Rolling Everything:** Use **`Compose`** (`Lyrics`, `Sound`, `Details`, `Dynamics`) to tweak one layer, or **`Remix -> Replace section`** to fix only a weak bridge/intro while keeping BPM, key, and vibe intact (and **`Cover`** to re-skin an approved melody into a new genre).
2. **Download 4 Stems for Film Mixing:** Export **WAV + 4 Stems (`Drums`, `Bass`, `Other`, `Vocals`)**. Under `Gemini 3.8 TTS` or Flow `@Voice` dialogue, mute `Vocals` (if any leaked) and lower `Other`/melody busyness, restoring full energy during B-roll reveals.
3. **Duration Overshoot & Silence Trimming (`ffmpeg` Mandatory):** Lyria 3.5 treats timestamps proportionally and frequently overshoots (`30s` prompt → ~1 min; `90s` → ~3 min), adds **~1s leading and ~2s trailing near-silence**, and masters hot near **`0 dBFS`**. Never stretch video cuts to fit music—always run the Section 1.2D `silenceremove` trim, attenuate `-18 to -24 dB` under dialogue (`sidechaincompress`), and align musical phrases cleanly in `ffmpeg`.
4. **Privacy & Commercial Clearance Hygiene:**
   * Always toggle **`Allow community remix` OFF** on original/client projects before sharing.
   * Every export embeds **SynthID** watermark metadata. While Google claims no ownership, `flowmusic.app` does **not** publish an explicit commercial-use license per plan tier and *Kogon v. Google* remains open—archive dated prompt logs, downloaded stems, and subscription terms before deploying on paid commercial media buys.
