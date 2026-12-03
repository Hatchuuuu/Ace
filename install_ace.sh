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
SKILL_DST="$HOME/.agents/skills/ace-social-manager"
mkdir -p "$HOME/.agents/skills"
rm -rf "$SKILL_DST"
cp -R "$ACE_ROOT/skills/ace-social-manager" "$SKILL_DST"
printf "%s\n" "$ACE_ROOT" > "$SKILL_DST/ace_workspace.txt"
echo "      [OK] Installed to: $SKILL_DST"

echo "[3/3] Running ACE Setup Doctor..."
.venv/bin/python "skills/ace-social-manager/scripts/ace_doctor.py" --offline

echo ""
echo "===================================================================="
echo "  INSTALL COMPLETE!"
echo "  Next: run '.venv/bin/python skills/ace-social-manager/scripts/setup_ace.py'"
echo "  Then open any new AI chat and type:  run automation"
echo "===================================================================="
