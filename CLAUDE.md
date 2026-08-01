# Architect Copilot — CLAUDE.md

This file is loaded automatically at the start of every Claude Code session.
It is the single source of truth for HOW to work on this project.
WHAT to build lives in `docs/REQUIREMENTS.md`. Never re-ask the owner for
context that already exists in `docs/`.

## Project

**Architect Copilot** — an AI-native productivity workspace for senior
solution architects. One secure place for the full design loop:
requirement → solution design → diagram → architecture review → ADR →
stakeholder pack.

**Owner:** Abhinav (Lead AI Engineer). Enterprise/financial-services
background — treat security and auditability as first-class, not add-ons.

## Delivery philosophy (non-negotiable)

- **AI-first, not traditional SDLC.** We ship capability as Claude Code
  skills, slash commands, hooks, and MCP servers FIRST. A hosted app is a
  later phase (see `docs/ROADMAP.md`). Do not scaffold a web frontend
  unless the roadmap phase explicitly calls for it.
- **Artifacts over chat.** Every feature must produce a durable file
  (.drawio, .md ADR, .pptx, checklist) committed to the repo — never just
  a chat answer.
- **Spec-driven iterations.** Before coding a feature, read its section in
  `docs/REQUIREMENTS.md`. If the requirement is missing or ambiguous,
  propose an update to that file and get approval BEFORE implementing.
  Approved requirements are appended there — that file is append-mostly;
  never silently rewrite an approved requirement.
- **Verify Anthropic product facts** (skills format, hooks, plugin
  manifest, MCP) against the official docs, not memory:
  https://docs.claude.com/en/docs/claude-code/overview

## Repository layout

```
architect-copilot/
├── CLAUDE.md                  ← you are here (how to work)
├── docs/
│   ├── REQUIREMENTS.md        ← approved requirements (what to build)
│   ├── ARCHITECTURE.md        ← system design of the product itself
│   └── ROADMAP.md             ← phases; only build the current phase
├── skills/                    ← one folder per skill (SKILL.md + resources)
│   └── drawio-architect/
├── commands/                  ← slash commands (thin wrappers over skills)
├── hooks/                     ← quality/security gates
└── mcp/                       ← MCP server configs (Jira, Confluence, Git)
```

## Working rules for every session

1. Read `docs/ROADMAP.md` and work only on the current phase.
2. One feature = one skill or command, small and testable. Prefer
   deterministic scripts inside skills for anything repeatable (XML
   generation, validation) over free-form generation.
3. Every generated artifact must pass its validator script before being
   presented (e.g. drawio XML must pass `scripts/validate_drawio.py`).
4. Write/update tests or eval prompts for each skill you touch
   (skill-creator loop: draft → test prompts → review → revise).
5. Update `docs/REQUIREMENTS.md` status column when a requirement ships.
6. Conventional commits; never commit secrets; no client (Barclays/IBM)
   data or names in examples — use fictional companies.

## Security baseline

- All skills run locally; no telemetry, no external calls except
  explicitly configured MCP servers.
- Hooks must block: committing credentials, writing outside the repo,
  and shipping artifacts that fail validation.
- Assume outputs may be pasted into regulated-industry documents:
  no fabricated citations, no invented compliance claims.

## Style

- Python 3.11+, typed, `uv` for deps; keep skill scripts dependency-light.
- Markdown docs: sentence-case headings, one idea per section, no fluff.
- Diagrams default to C4 conventions unless the user specifies otherwise.
