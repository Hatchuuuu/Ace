# Installing ACE Across AI Coding Agents

ACE ships as a standard portable `SKILL.md` package inside `skills/ace-social-manager/`.
Once installed, simply open **any new AI conversation** and type:

```text
run automation
```

---

## Automatic Install (Recommended)

- **Windows:** Double-click `1_Install_ACE_Skill.bat`
- **macOS / Linux:** Run `bash install_ace.sh`

This installs the skill into `~/.agents/skills/ace-social-manager`, links it back to your local `ACE` workspace (`ace_workspace.txt`), and sets up Python `.venv`.

---

## Manual Paths by AI Agent

If your AI tool reads skills from a different directory, copy `skills/ace-social-manager/` into that tool's skills folder and create a 1-line `ace_workspace.txt` containing the full path to your `ACE` folder:

| AI Agent / IDE | Global Skills Directory |
| :--- | :--- |
| **Antigravity / Universal Agent Skills** | `~/.agents/skills/ace-social-manager/` |
| **Claude Code** | `~/.claude/skills/ace-social-manager/` |
| **Cursor** | `~/.cursor/skills/ace-social-manager/` *(or `.cursor/rules/`)* |
| **OpenAI Codex CLI** | `~/.codex/skills/ace-social-manager/` |
| **Project-Only Mode (Any Agent)** | Open the `ACE` folder directly as your workspace — no global copy required! |

---

## Verify Installation

Run the beginner health check anytime:
- **Windows:** Double-click `0_Check_My_Setup.bat`
- **macOS / Linux:** `.venv/bin/python skills/ace-social-manager/scripts/ace_doctor.py`
