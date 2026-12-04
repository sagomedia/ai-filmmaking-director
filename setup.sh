#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
INSTALL_DEPS=false
LINK_SKILL=true
RUN_TESTS=true

usage() {
  cat <<'EOF'
Usage: ./setup.sh [OPTIONS]

Idempotent bootstrap for ai-filmmaking-director.

Options:
  --install-deps   Install missing Python packages (pillow, av, fastapi, uvicorn) via pip
  --no-link        Skip creating/updating ~/.gemini/skills/ai-filmmaking-director symlink
  --skip-tests     Skip running python3 -m unittest discover -s tests
  -h, --help       Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --install-deps)
      INSTALL_DEPS=true
      shift
      ;;
    --no-link)
      LINK_SKILL=false
      shift
      ;;
    --skip-tests)
      RUN_TESTS=false
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "[ERROR] Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

echo "==> Repository root: $REPO_ROOT"

# 1. Check python3 >= 3.10
if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 is required (>= 3.10) but was not found on PATH." >&2
  exit 1
fi

PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")')"
if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
  echo "[ERROR] python3 >= 3.10 is required (found $PY_VER)." >&2
  exit 1
fi
echo "[OK] python3 $PY_VER"

# 2. Check Python dependencies (pillow, av, fastapi, uvicorn)
DEP_SPECS=(
  "pillow:PIL"
  "av:av"
  "fastapi:fastapi"
  "uvicorn:uvicorn"
)
MISSING_PKGS=()

for spec in "${DEP_SPECS[@]}"; do
  pkg="${spec%%:*}"
  mod="${spec##*:}"
  if python3 -c "import ${mod}" >/dev/null 2>&1; then
    echo "[OK] Python package '${pkg}' (${mod}) installed"
  else
    echo "[MISSING] Python package '${pkg}' (${mod})"
    MISSING_PKGS+=("${pkg}")
  fi
done

if [[ ${#MISSING_PKGS[@]} -gt 0 ]]; then
  if [[ "$INSTALL_DEPS" == true ]]; then
    echo "==> Installing missing Python packages: ${MISSING_PKGS[*]}"
    python3 -m pip install "${MISSING_PKGS[@]}"
  else
    echo "[INFO] Re-run with --install-deps or run manually:"
    echo "       python3 -m pip install ${MISSING_PKGS[*]}"
  fi
fi

# 3. Copy config.example.env -> .env only if .env does not exist
EXAMPLE_ENV="${REPO_ROOT}/config.example.env"
TARGET_ENV="${REPO_ROOT}/.env"

if [[ ! -f "$EXAMPLE_ENV" ]]; then
  echo "[WARN] Missing ${EXAMPLE_ENV}; cannot initialize .env"
elif [[ -f "$TARGET_ENV" ]]; then
  echo "[SKIP] .env already exists; leaving existing file untouched"
else
  cp "$EXAMPLE_ENV" "$TARGET_ENV"
  echo "[OK] Created .env from config.example.env"
fi

# 4. Check external CLI tools cleanly (never abort if missing)
for tool in ffmpeg gdrive gsheets musegadget; do
  tool_path="$(command -v "$tool" 2>/dev/null || true)"
  if [[ -n "$tool_path" ]]; then
    echo "[OK] ${tool} -> ${tool_path}"
  else
    case "$tool" in
      ffmpeg)
        echo "[INFO] ffmpeg not found (install via apt/brew for local video/audio assembly)"
        ;;
      gdrive|gsheets)
        echo "[INFO] ${tool} not found (connect the Google Drive / Sheets plugin or install CLI)"
        ;;
      musegadget)
        echo "[INFO] musegadget not found (optional; install muse-gadget-sdk on Linux for direct Muse relay)"
        ;;
    esac
  fi
done

# 5. Symlink ~/.gemini/skills/ai-filmmaking-director -> repo root
if [[ "$LINK_SKILL" == true ]]; then
  SKILLS_DIR="${HOME}/.gemini/skills"
  LINK_PATH="${SKILLS_DIR}/ai-filmmaking-director"
  mkdir -p "$SKILLS_DIR"

  if [[ -L "$LINK_PATH" ]]; then
    CURRENT_TARGET="$(cd "$LINK_PATH" 2>/dev/null && pwd -P || true)"
    if [[ "$CURRENT_TARGET" == "$REPO_ROOT" ]]; then
      echo "[OK] Skill symlink already points to ${REPO_ROOT}"
    else
      ln -sfn "$REPO_ROOT" "$LINK_PATH"
      echo "[OK] Updated skill symlink ${LINK_PATH} -> ${REPO_ROOT}"
    fi
  elif [[ -e "$LINK_PATH" ]]; then
    EXISTING_REAL="$(cd "$LINK_PATH" 2>/dev/null && pwd -P || true)"
    if [[ "$EXISTING_REAL" == "$REPO_ROOT" ]]; then
      echo "[OK] ${LINK_PATH} is already this repository directory"
    else
      echo "[WARN] ${LINK_PATH} exists and is not a symlink; leaving untouched" >&2
    fi
  else
    ln -s "$REPO_ROOT" "$LINK_PATH"
    echo "[OK] Created skill symlink ${LINK_PATH} -> ${REPO_ROOT}"
  fi
else
  echo "[SKIP] Skill symlink skipped (--no-link)"
fi

# 6. Run unit tests if tests/ exists and contains test files
if [[ "$RUN_TESTS" == true ]]; then
  if [[ -d "${REPO_ROOT}/tests" ]] && find "${REPO_ROOT}/tests" -maxdepth 2 -name 'test_*.py' -print -quit | grep -q .; then
    echo "==> Running unit tests in ${REPO_ROOT}/tests"
    (cd "$REPO_ROOT" && python3 -m unittest discover -s tests)
    echo "[OK] Unit tests passed"
  else
    echo "[SKIP] No test_*.py files found under tests/"
  fi
else
  echo "[SKIP] Unit tests skipped (--skip-tests)"
fi

echo "==> Setup complete."
