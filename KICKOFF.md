# Kickoff prompt for the building model

Paste this as the first message in a Claude Code session opened in this
repo (CLAUDE.md will already be loaded automatically):

---

Read docs/REQUIREMENTS.md, docs/ARCHITECTURE.md, and docs/ROADMAP.md.
We are in Phase 1. Implement the drawio-architect skill exactly as
specified in skills/drawio-architect/SKILL.md using the template +
validator pattern from ARCHITECTURE.md:

1. `scripts/render_drawio.py` — JSON spec → mxGraph XML with layered
   layout and the C4 style palette.
2. `scripts/validate_drawio.py` — the checks listed in SKILL.md.
3. `references/palette.md` and 3 starter templates in `assets/templates/`
   (C4 container, AWS deployment, agentic supervisor-subagent).
4. 5 eval prompts under `skills/drawio-architect/evals/`, then run the
   skill against each and show me the outputs for review before any
   revision.

Do not build anything from Phase 2 or 3. If a requirement is ambiguous,
propose a PROPOSED row for docs/REQUIREMENTS.md and stop for my approval.

---
