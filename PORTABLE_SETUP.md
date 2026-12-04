# Portable Setup Guide — New Laptop, New Muse Account, Sentinel Safety & Sheet/Bridge Wiring

Everything that makes **AI Filmmaking Director** smart—the skill instructions, prompt playbooks, verifier rules, and failure memory—lives cleanly inside this Git repository and Google Drive. Local secrets stay strictly in gitignored `.env` and `.director_state/`.

---

## 1. Move to a Brand-New Laptop (2 Minutes)

Your director intelligence and learned quality gates travel automatically via Git:
- **[`verifiers/rules.json`](verifiers/rules.json)** (baseline `VR-001`–`VR-012` + promoted `VR-101+` user rules) and **[`verifiers/observed_failures.tsv`](verifiers/observed_failures.tsv)** are tracked in Git—every defect you ever caught on your old machine automatically guards future runs on the new one.
- `.env` and `.director_state/` are gitignored, so zero secrets or machine-specific paths leak across machines.

### Steps
1. **Clone the repository:**
   ```bash
   git clone https://github.com/sagomedia/ai-filmmaking-director.git
   cd ai-filmmaking-director
   ```
2. **Run the idempotent setup script:**
   ```bash
   ./setup.sh --install-deps
   ```
   *(Run `./setup.sh` without `--install-deps` in offline/managed Python environments to inspect dependencies without modifying site-packages.)*
   This checks Python `3.10+`, verifies `pillow`/`av`/`fastapi`/`uvicorn`, creates `.env` from [`config.example.env`](config.example.env) if missing (never overwrites existing `.env`), checks `ffmpeg`/`gdrive`/`gsheets`/`musegadget`, links `~/.gemini/skills/ai-filmmaking-director`, and runs unit tests if present.
3. **Edit `.env` for the new machine:**
   - Keep `DIRECTOR_REFERENCE_DRIVE_ID=135Vtvsbq27QE2IQqVmfBps87P8yDOr9U` (`UGC AD CLIPS/` read-only reference library).
   - Run `python3 scripts/workspace_sync.py bootstrap-drive` to create your writable `AI Filmmaking Director — Productions` folder in My Drive and put its `folder_id` into `DIRECTOR_DRIVE_ROOT_ID`.
   - Fill `DIRECTOR_SHEET_ID` if connecting a live Google Sheet (`DIRECTOR_SHEET_BACKEND=gsheets` or `mcp`), or keep `local-json` for offline state.
   - Optionally set `MUSE_BRIDGE_URL` and a fresh random `MUSE_BRIDGE_TOKEN` if using the webhook/MCP bridge.
4. **Reconnect Antigravity Plugins:**
   - Reconnect **`gdrive`**, **`gsheets`**, and **`github`** on your Antigravity Customizations/Plugins page (and ensure `ffmpeg` is installed via `apt`/`brew` for local assembly).

---

## 2. Switch to a Different Meta Muse Account (60 Seconds)

Because **Antigravity is the Brain** and **Meta Muse is Stateless Browser Hands**, switching Meta Muse accounts requires zero migration of film context or continuity bibles:

1. **Sign into Google once** inside the new Meta Muse account's browser (`flow.google.com`, `aistudio.google.com`, `flowmusic.app`, `drive.google.com`, `docs.google.com`).
2. **Apply the 4 official permission settings** in Meta Muse (exact clicks in **Section 3** below).
3. **Paste [`muse_pack/MUSE_RUNNER_PROMPT.md`](muse_pack/MUSE_RUNNER_PROMPT.md)** once into Meta Muse chat and tell it:
   > *"Save this as a skill called `browser-runner`"*
   Keep [`muse_pack/SITE_CHEATSHEET.md`](muse_pack/SITE_CHEATSHEET.md) handy for UI click details.
4. **Optional (Linux `muse-gadget-sdk` users only):** Re-pair the local gadget daemon to the new Muse account:
   ```bash
   musegadget unpair && musegadget pair
   ```

---

## 3. Stop Repetitive Muse Permission Popups Safely (Official Meta Sentinel Settings)

> [!IMPORTANT]
> **Honest Platform Rule:** Meta's host-side **Sentinel** security layer enforces action approvals *outside* the agent and browser skill. **Neither Antigravity, `browser-runner`, nor any script can auto-approve Sentinel prompts.** Never attempt to bypass, click around, or defeat Sentinel, Google 2FA, login walls, or CAPTCHA/anti-bot gates. When a security prompt appears, `browser-runner` stops cleanly with `BLOCKED: AUTH_REQUIRED` or `BLOCKED: CAPTCHA_GATE` for human sign-in.

To reduce repetitive popups safely using Meta's official UI controls:

1. Open Meta Muse **`Settings -> Permissions`** and choose **`Ask for some actions`**.
2. Click **`Allow for this site`** **ONLY** on the 5 Google Creative Stack & Drive/Sheets surfaces:
   - `flow.google.com`
   - `aistudio.google.com`
   - `flowmusic.app`
   - `drive.google.com`
   - `docs.google.com`
3. Under **`Manage permissions -> Connectors`**, set Google **Drive** and Google **Sheets** read/write connector actions to **`Always allow`** (keep destructive delete/trash actions disabled or on `Ask`).
4. **Keep high-risk categories strictly on `Ask`:**
   - Banking & financial sites
   - Email send / outbound mail
   - Messenger & Facebook Marketplace
   - Saved-password auto-fill

---

## 4. Connect Google Form -> Google Sheet, `muse_bridge.py` Tunnel & Linux `muse-gadget-sdk`

### A. 3-Tab Google Sheet + Google Form + Drive Bus
1. **Create & Seed Automatically (Recommended when `gsheets` & `gdrive` are connected):**
   ```bash
   python3 scripts/workspace_sync.py bootstrap-drive --name "AI Filmmaking Director — Productions"
   python3 scripts/workspace_sync.py bootstrap-sheet --title "AI Filmmaking Director — Control Sheet"
   ```
   *(Or manually create a 3-tab Google Sheet named `Requests`, `Jobs`, `Verifiers` and import [`templates/sheets/01_Requests.csv`](templates/sheets/01_Requests.csv), [`02_Jobs.csv`](templates/sheets/02_Jobs.csv), and [`03_Verifiers.csv`](templates/sheets/03_Verifiers.csv). Leave `max_credits` blank for unlimited with full credit logging; `quality_mode=NORMAL` defaults to `360p x1` draft -> `720p` upscale, `HQ` uses `720p -> 1080p`, `ULTRA_4K` uses `720p -> 4K`.)*
2. **Optional Google Form:** Attach a Google Form whose responses populate the `Requests` columns (`what_i_want`, `prompt_notes`, `asset_or_drive_links`, `format`, `aspect_ratio`, `quality_mode`, `autonomy_mode`, `plan_tier`, `max_credits`).
3. **Copy the Sheet & Drive IDs** into `.env`:
   ```ini
   DIRECTOR_REFERENCE_DRIVE_ID=135Vtvsbq27QE2IQqVmfBps87P8yDOr9U
   DIRECTOR_DRIVE_ROOT_ID=<WRITABLE_PRODUCTIONS_FOLDER_ID>
   DIRECTOR_SHEET_ID=<SHEET_ID>
   DIRECTOR_SHEET_BACKEND=gsheets
   ```
   Pull edits from the live Sheet (and merge Sheet verifier toggles back into `verifiers/rules.json`) anytime via:
   ```bash
   python3 scripts/workspace_sync.py pull-sheet --merge-verifiers
   ```
4. **Drive Folder Layout:** Reference clips stay untouched in read-only `UGC AD CLIPS/` (`135Vtvsbq27QE2IQqVmfBps87P8yDOr9U`), while new productions organize cleanly under your writable `DIRECTOR_DRIVE_ROOT_ID`:
   `productions/<REQUEST_ID>/{inputs,assets,previz,audio,renders,logs,final}`.

### B. Optional Webhook / MCP Bridge (`scripts/muse_bridge.py`) + HTTPS Tunnel
When driving remote Muse sessions without direct `musegadget` socket access:

1. **Generate a strong bearer token** and save it in `.env` (never commit `.env`):
   ```bash
   python3 -c 'import secrets; print("MUSE_BRIDGE_TOKEN=" + secrets.token_urlsafe(32))'
   ```
2. **Start `muse_bridge.py` locally with `uvicorn`:**
   ```bash
   uvicorn scripts.muse_bridge:create_app --factory --host 127.0.0.1 --port 8765
   ```
   *(All routes except `GET /health` validate `Authorization: Bearer <MUSE_BRIDGE_TOKEN>` via constant-time `hmac.compare_digest`.)*
3. **Expose cleanly over HTTPS** using either tool:
   - **Cloudflare Tunnel:**
     ```bash
     cloudflared tunnel --url http://127.0.0.1:8765
     ```
   - **Tailscale Funnel:**
     ```bash
     tailscale funnel 8765
     ```
4. Paste the public `https://...` endpoint into `.env` as `MUSE_BRIDGE_URL=https://...` so [`scripts/muse_relay.py`](scripts/muse_relay.py) can dispatch jobs over `webhook` transport (and Muse can reach `/mcp` or `/jobs`).

### C. Linux `muse-gadget-sdk` (`/etc/musegadget/commands.d/`)
Parameterize the two manifests in [`muse_pack/commands.d/`](muse_pack/commands.d/) using your real repository path (never commit hardcoded local paths or usernames back to Git):

```bash
REPO_PATH="$(pwd -P)"
sudo mkdir -p /etc/musegadget/commands.d
sed "s|<REPO_PATH>|${REPO_PATH}|g" muse_pack/commands.d/run_director.json | sudo tee /etc/musegadget/commands.d/run_director.json >/dev/null
sed "s|<REPO_PATH>|${REPO_PATH}|g" muse_pack/commands.d/check_status.json | sudo tee /etc/musegadget/commands.d/check_status.json >/dev/null
```

- `run_director.json` invokes unmodified `agy -p "{prompt}"` inside `<REPO_PATH>`.
- `check_status.json` runs `python3 <REPO_PATH>/scripts/workspace_sync.py status`.
- Verify `MUSEGADGET_SOCK=/run/musegadget/musegadget.sock` matches your daemon socket before running `muse-gadget` transport.
