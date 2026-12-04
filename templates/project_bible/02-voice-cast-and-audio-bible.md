# Voice Cast & Audio Architecture Bible (`project_bible/02-voice-cast-and-audio-bible.md`)

> Cast voices and lock `Gemini 3.8 Flash TTS` (`24 kHz WAV`) timings **before** generating video clips so word counts govern shot durations.

---

## 1. Two-Lane Dialogue Partition

| Character | Lane Assignment | Source / Voice ID | Immutable Persona / `Voice Performance` Prompt | Default Turn `style` (`2–5 words`) |
| :--- | :--- | :--- | :--- | :--- |
| `[Hero]` | **Lane A** (`Flow @Voice`) + **Lane B** (`Gemini 3.8 TTS`) | Flow `@Voice: Hero` · AI Studio: `[e.g., Aoede / voice_...]` | `[Age, gender, timbre, regional accent, natural rhythm]` | `[quiet, dry]` |
| `[Narrator / Partner]` | **Lane B** (`Gemini 3.8 Flash TTS` ONLY) | AI Studio: `[e.g., Algenib / Charon / voice_...]` | `[Immutable voice persona]` | `[measured, calm]` |

### Lane B (`Gemini 3.8 Flash TTS`) Safety Checklist
- [ ] **Free Tier Default:** Using distinct prebuilt Studio/Playground voices (`Aoede`, `Leda`, `Sulafat`, `Algenib`, `Charon`, etc.) unless Paid Tier 1+ `Voice Design` / `Voice Remixing` is confirmed.
- [ ] **Short Chunks:** Every request `<250 words` and `<30s` (`2–4` turns max) to avoid `~290`-word volume shifts & speaker bleed.
- [ ] **Verbatim `text` + English `<angle-bracket>` Tags:** No `"Speaker 1:"` or `[laughs]` inside `text`—use `<breath>`, `<sigh>`, `<short pause>`, `|backchannel|`, `ALL CAPS`, and `/IPA/`.
- [ ] **Short `speech_metadata.style`:** `2–5` words only (no `Audio Profile` blocks).

### Lane A (`Flow @Voice`) Lip-Sync Checklist
- [ ] Spoken dialogue formatted with **COLON, NO QUOTES** (`Hero says quietly: Wait here.`).
- [ ] Word budget locked at `2.2–2.8 wps` (`4s: 6–8w | 6s: 10–12w | 8s: 14–16w | 10s: 18–20w`, max `25w`).
- [ ] Multi-face shots include **`CRITICAL — ONE MOUTH ONLY`**.
- [ ] Video prompts explicitly end with **`"No music, room tone and subtle foley only."`**

---

## 2. Score Brief (`Google Flow Music` — `Lyria 3.5` at `flowmusic.app`)

- **Cut Version Locked:** `[cut-v1]` · **Target Duration:** `[e.g., 30s]` · **BPM / Time Signature / Key:** `[e.g., 112 BPM, 4/4, C minor]`
- **Settings:** `Instrumental`: **ON** · `Allow community remix`: **OFF** · **Export:** `WAV + 4 Stems`
- **3-Marker Cue Map (`@sonilo`):**
  1. **Wake up (`[0:00–0:04]`):** `[Minimal pulse leaving wide midrange open for opening line]`
  2. **Main Lift (`[0:14–0:24]`):** `[Energy lifts under product/story reveal]`
  3. **Clean Resolve (`[0:28–0:30]`):** `[Crisp ending on final frame, zero reverb overhang]`
- **Copy-Paste Lyria 3.5 Prompt:**
  ```text
  [Genre & Purpose]. [1–2 word mood]. [Named instruments]. [BPM, time signature, key]. Instrumental only, no vocals. Leave room for narration. [0:00-0:XX ...]
  ```

---

## 3. 4-Layer Final `ffmpeg` Mix Plan (`-14.0 LUFS` / `-1.0 dBTP`)
- **Layer 1 (Dialogue/VO):** Normalized clean stems; `0.5–1.5s` J/L-cuts over silent OTS/inserts.
- **Layer 2 (Hard SFX/Foley):** Single isolated cues placed within `±1 frame` of visual impact.
- **Layer 3 (Room Tone):** Continuous ambient bed (`HVAC/wind/room`) bridging all cuts.
- **Layer 4 (Music):** Lyria `silenceremove` trim + `-18 dB` base attenuation + `sidechaincompress` ducking under speech (`25ms` attack, `450ms` release).
