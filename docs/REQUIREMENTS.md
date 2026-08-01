# Architect Copilot — Requirements

Status legend: `APPROVED` (build it) · `PROPOSED` (needs owner sign-off) ·
`SHIPPED` (done, keep stable). This file is append-mostly: new requirements
get new IDs; approved text is never silently rewritten.

## Users and problem

Primary user: a senior solution architect in an enterprise (often
regulated). Their day: turning fuzzy business requirements into designs,
drawing and redrawing diagrams, defending decisions in reviews, writing
ADRs and design docs, and translating everything for executives. Pain:
these artifacts live in five disconnected tools and none of them are
AI-assisted end to end.

Product promise: one AI-native workspace where every step of the design
loop is agent-assisted and every output is a real, validated artifact.

## Functional requirements

| ID | Requirement | Priority | Status |
|----|-------------|----------|--------|
| R1 | **drawio-architect skill**: generate valid draw.io (mxGraph XML) diagrams from a natural-language system description — C4 context/container/component, AWS/Azure/GCP deployment views, and agentic-AI system designs (orchestrator/subagents, RAG pipelines, guardrail layers) | P0 | SHIPPED (Phase 1 exit 2026-08-01, 5/5 evals ≥4/5) |
| R2 | Diagrams must open cleanly in draw.io/diagrams.net with sensible layout (no overlapping nodes), consistent styling, and a legend | P0 | SHIPPED (Phase 1 exit 2026-08-01) |
| R3 | **adr skill**: generate Architecture Decision Records (MADR format) from a decision discussion, including options considered and consequences | P0 | APPROVED |
| R4 | **arch-review skill**: run a structured review of a design doc/diagram against AWS Well-Architected pillars + a security/threat-model checklist; output a findings report with severity | P1 | APPROVED |
| R5 | **stakeholder-pack skill**: turn a design (doc + diagram) into an executive summary and a short slide deck | P1 | APPROVED |
| R6 | **design-doc skill**: scaffold a full solution design document from requirements, with traceability table (requirement → component → diagram element → ADR) | P1 | PROPOSED |
| R7 | MCP integrations: Jira (pull requirements/epics), Confluence (publish docs), Git (ADR repo) | P2 | PROPOSED |
| R8 | Hosted web app wrapping the skills for non-Claude-Code users | P3 | PROPOSED |
| R9 | Diagram-as-code export: alongside every .drawio, emit a Mermaid (and, for C4, Structurizr DSL) version from the same JSON spec, so diagrams are diffable and version-control-friendly | P0 | Mermaid SHIPPED (Phase 1); Structurizr DSL still APPROVED, deferred |

## Non-functional requirements

| ID | Requirement | Status |
|----|-------------|--------|
| N1 | Local-first: no data leaves the machine except user-configured MCP servers | APPROVED |
| N2 | Every generated artifact passes an automated validator before delivery (XML well-formedness, schema, lint) | APPROVED |
| N3 | Deterministic where possible: templates + scripts for structure; the model fills content, scripts guarantee validity | APPROVED |
| N4 | No client-identifiable data in examples, tests, or templates | APPROVED |
| N5 | Each skill ships with 3+ eval prompts and passes them before merge | APPROVED |

## Explicitly out of scope (v1)

- Real-time collaboration / multi-user editing
- Fine-tuned or self-hosted models
- Auto-provisioning of cloud infrastructure from diagrams
- Anything requiring the hosted app (R8) before Phase 3

## Resolved decisions

1. **Diagram-as-code: APPROVED** (see R9). Same JSON spec renders to
   .drawio, Mermaid, and Structurizr DSL — one source, three outputs.
2. **ADR storage: user's project repo**, convention `docs/adr/NNNN-title.md`
   (MADR format). The adr skill (R3) creates the folder if absent and
   auto-increments NNNN.

2. **Default cloud icon set: AWS** for deployment diagrams; Azure/GCP
   available via a spec-level `iconSet` option.

## Open questions for owner

_None currently._
