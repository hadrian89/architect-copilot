# Handoff — build state as of 2026-08-01

Read CLAUDE.md first, then this. **Phase 1 has exited** (owner rated 5/5
on all 5 eval prompts, 2026-08-01). Phase 2 (`adr` skill etc.) is now
in scope — see ROADMAP.md.

## Phase 1 — shipped

- `skills/drawio-architect/scripts/render_drawio.py` — spec→mxGraph XML,
  longest-path layered layout with DFS back-edge removal (feedback cycles
  handled), group bounding boxes, legend, title, per-edge exit/entry
  anchor spreading so parallel edges don't overlay. Stdlib only.
- `scripts/validate_drawio.py` — well-formedness, unique ids, edge
  integrity, node-overlap, legend, ≤20-node rule. Artifact gate.
- `scripts/render_mermaid.py` — same spec → Mermaid flowchart (R9).
- `scripts/parse_drawio.py` — .drawio → spec; round-trip preserves
  ids/types/edges.
- Three templates in `assets/templates/`: agentic-supervisor,
  c4-container, aws-deployment. All render + validate PASS.
- 5 eval prompts in `evals/prompts.md`, all runs archived in
  `evals/runs/` (11 real diagrams + 1 intentional-fail counter-example).
- `commands/diagram.md`, `hooks/validate_artifacts.sh`,
  `references/palette.md`.

## Known issues / deferred to Phase 2+

1. **Group-box overlap**: bounding boxes of two groups can intersect when
   their members interleave across layers. Cosmetic, validator-clean.
   Fix by adding vertical band separation per group before computing
   boxes.
2. **Barycentre within-layer ordering**: current ordering is
   group-then-label alphabetical. Barycentre would further reduce
   crossings on bigger diagrams; not needed for anything in Phase 1
   evals.
3. **Structurizr DSL renderer** (R9 second half) for C4-type specs —
   `scripts/render_structurizr.py`, same spec input.
4. **AWS icon shapes**: nodes are colour-coded rectangles; upgrade to real
   draw.io AWS shape library styles (`shape=mxgraph.aws4.*`) behind the
   existing `iconSet` spec field.
5. **Structural eval automation**: wrap the render+validate loop of
   `evals/prompts.md` into a script.

## Resolved during Phase 1

- **Edge overlap** (was known issue #3 in prior handoff): fixed by
  `compute_endpoints()` in `render_drawio.py` — per-edge exit/entry
  anchors are spread along source/target boundaries, ordered by target
  y-position. Back edges route over the top instead of through the
  middle. Verified on eval4 (`orch` 4-way fan-out) and eval5 detail
  diagrams (`platform` 5-way fan-out).

## Rules reminders

- Fix specs, never XML. Keep renderer stdlib-only.
- Any new requirement → PROPOSED row in REQUIREMENTS.md before code.
- Phase 2 items now permitted: `adr` (R3), `arch-review` (R4),
  `stakeholder-pack` (R5), `design-doc` (R6), MCP integrations (R7).
  See ROADMAP.md Phase 2 exit criteria.
