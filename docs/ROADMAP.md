# Architect Copilot — Roadmap

Current phase: **Phase 1**. Do not start work from a later phase without
owner approval recorded in REQUIREMENTS.md.

## Phase 1 — Prove the wedge (drawio-architect)  ← CURRENT

Goal: an architect can describe a system in plain English and get a
polished, valid .drawio file for C4 and agentic-AI designs.

- Build `skills/drawio-architect/` (R1, R2): SKILL.md, spec→XML renderer,
  validator, C4 + AI-system template library, 5 eval prompts.
- Build `/diagram` command.
- Hook: validator gate on every generated .drawio.
- Exit criteria: 5/5 eval prompts produce diagrams that open cleanly in
  diagrams.net and the owner rates ≥4/5 on layout quality.

## Phase 2 — Close the design loop

- `adr` skill (R3) + `arch-review` skill (R4) + `stakeholder-pack` (R5).
- `design-doc` skill (R6) with traceability table.
- MCP: Jira read, Confluence publish (R7).
- Package everything as an installable plugin; write install docs.
- Exit criteria: one full end-to-end run — Jira epic in, design doc +
  diagram + ADR + review report + exec deck out — done by a real architect
  who is not the owner.

## Phase 3 — Productize

- Hosted app via Agent SDK (R8): SSO, tenant workspaces, artifact store.
- Pricing/packaging exploration; only after Phase 2 has external users.

## Honest risk register

- **Diagram layout quality** is the make-or-break risk. If layered layout
  isn't enough, budget time for ELK/graphviz-assisted positioning.
- **Crowded market**: differentiation is agentic generation + validation +
  the full loop, not "another diagram tool". Revisit if a major vendor
  ships the same loop.
- **Scope creep**: every "wouldn't it be cool" goes into REQUIREMENTS.md
  as PROPOSED, not into code.
