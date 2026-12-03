#!/usr/bin/env bash
set -euo pipefail

ACE_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ACE_ROOT"

echo "===================================================================="
echo "  ACE (Automation Chief Executive) - Mac/Linux Installer"
echo "===================================================================="

if ! command -v python3 >/dev/null 2>&1; then
  echo "[FIX THIS] python3 is not installed. Install Python 3.10+ first."
  exit 1
fi

echo "[1/3] Setting up local Python environment (.venv)..."
if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install --upgrade pip -q
.venv/bin/python -m pip install -r requirements.txt -q
echo "      [OK] Python packages installed!"

echo "[2/3] Installing 'ace-social-manager' AI Skill..."
install_target() {
  local parent="$1"
  local dst="$parent/ace-social-manager"
  mkdir -p "$parent"
  rm -rf "$dst"
  cp -R "$ACE_ROOT/skills/ace-social-manager" "$dst"
  printf "%s\n" "$ACE_ROOT" > "$dst/ace_workspace.txt"
  echo "      [OK] Installed to: $dst"
}

install_target "$HOME/.agents/skills"
for extra in "$HOME/.claude/skills" "$HOME/.cursor/skills" "$HOME/.codex/skills"; do
  if [ -d "$extra" ]; then
    install_target "$extra"
  fi
done

echo "[3/3] Running ACE Setup Doctor..."
.venv/bin/python "skills/ace-social-manager/scripts/ace_doctor.py" --offline

echo ""
echo "===================================================================="
echo "  INSTALL COMPLETE!"
echo "  You are the Boss. ACE is your Chief Executive."
echo "  Open any new AI chat and type:  run automation"
echo "===================================================================="
