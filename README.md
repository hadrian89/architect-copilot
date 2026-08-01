# Architect Copilot

AI-native productivity workspace for senior solution architects, delivered
as Claude Code skills. Start here:

1. `CLAUDE.md` — how to work on this repo (auto-loaded by Claude Code)
2. `docs/REQUIREMENTS.md` — approved requirements register
3. `docs/ROADMAP.md` — current phase and exit criteria
4. `docs/HANDOFF.md` — exact state of the build and next actions
5. `KICKOFF.md` — prompt to paste into a fresh Claude Code session

Quick demo (no dependencies beyond Python 3.11+):

```bash
cd skills/drawio-architect
python3 scripts/render_drawio.py assets/templates/agentic-supervisor.json out.drawio
python3 scripts/validate_drawio.py out.drawio
python3 scripts/render_mermaid.py assets/templates/agentic-supervisor.json out.mmd
```

Open `out.drawio` at https://app.diagrams.net.
