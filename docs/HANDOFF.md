# Handoff — build state as of 2026-08-01

Read CLAUDE.md first, then this. We are mid-Phase-1 (see ROADMAP.md).

## Done and tested

- `skills/drawio-architect/scripts/render_drawio.py` — spec→mxGraph XML,
  longest-path layered layout with DFS back-edge removal (feedback cycles
  handled), group bounding boxes, legend, title. Stdlib only.
- `scripts/validate_drawio.py` — well-formedness, unique ids, edge
  integrity, node-overlap, legend, ≤20-node rule. Used as the artifact gate.
- `scripts/render_mermaid.py` — same spec → Mermaid flowchart (R9).
- `scripts/parse_drawio.py` — .drawio → spec; round-trip test passed
  (ids/types/edges preserved) on the agentic template.
- Three templates in `assets/templates/` (agentic-supervisor,
  c4-container, aws-deployment): all render + validate PASS.
- `commands/diagram.md`, `hooks/validate_artifacts.sh`,
  `references/palette.md`, `evals/prompts.md` (5 prompts, not yet run
  as full evals with owner review).

## Known issues / next actions (in order)

1. **Run the 5 eval prompts** in `evals/prompts.md` end-to-end and show
   outputs to the owner for a layout rating. This is the Phase 1 exit gate.
2. **Group-box overlap**: bounding boxes of two groups can intersect when
   their members interleave across layers (e.g. tools box nudges into the
   agents box). Cosmetic, validator-clean, but fix by adding vertical
   band separation per group before computing boxes.
3. **Edge crossing minimisation**: within-layer ordering is
   group-then-label alphabetical; switch to barycentre ordering to reduce
   crossings on bigger diagrams.
4. **Structurizr DSL renderer** (R9 second half) for C4-type specs —
   `scripts/render_structurizr.py`, same spec input.
5. **AWS icon shapes**: nodes are colour-coded rectangles; upgrade to real
   draw.io AWS shape library styles (`shape=mxgraph.aws4.*`) behind the
   existing `iconSet` spec field.
6. Structural eval automation: wrap the render+validate loop of
   `evals/prompts.md` into a script.

## Rules reminders

- Fix specs, never XML. Keep renderer stdlib-only.
- Any new requirement → PROPOSED row in REQUIREMENTS.md before code.
- Phase 2 items (ADR skill etc.) are off-limits until Phase 1 exit
  criteria in ROADMAP.md are met.
