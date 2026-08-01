# Architect Copilot — Architecture

## Shape of the product

Architect Copilot v1 is **not a web app**. It is a Claude Code **plugin**:
a versioned bundle of skills, slash commands, hooks, and MCP configuration
that an architect installs into Claude Code. The runtime, model access,
permissions, and terminal/IDE integration come from Claude Code itself —
we build only the domain capability. Verify current plugin/skill/hook
mechanics against the official docs before implementing:
https://docs.claude.com/en/docs/claude-code/overview

Why this shape:
- Zero infrastructure to secure or scale in v1 — everything is local files.
- Each capability is independently testable via the skill eval loop.
- The same skills later power a hosted app (Phase 3) through the Agent SDK,
  so nothing is thrown away.

## Layers

1. **Skills (capability layer).** One folder per capability, following the
   standard anatomy: `SKILL.md` (frontmatter with pushy trigger
   description + instructions) plus `scripts/` (deterministic generation
   and validation), `references/` (loaded on demand), `assets/`
   (templates, icon libraries). Progressive disclosure keeps context cheap:
   metadata always loaded, body on trigger, resources as needed.

2. **Commands (UX layer).** Thin slash commands like `/diagram`, `/adr`,
   `/review` that route into skills with a consistent prompt shape. No
   logic lives here.

3. **Hooks (governance layer).** Pre-commit/post-generation gates:
   run the artifact validator, block secrets, block writes outside the
   workspace. This is where "secure and robust" is actually enforced
   rather than promised.

4. **MCP (integration layer, Phase 2).** Jira/Confluence/Git servers,
   user-configured. Skills treat MCP data as untrusted input.

## The template + validator pattern (core design decision)

Free-form generation of draw.io XML is unreliable. So every artifact skill
follows the same pattern:

- **Templates/snippets** in `assets/` define known-good structure
  (a C4 container shape, an AWS VPC group, an agent-orchestrator cluster).
- **The model plans** the diagram as a small JSON spec: nodes, groups,
  edges, layers.
- **A script renders** the spec into mxGraph XML deterministically
  (positions via simple layered layout), and **a validator** checks
  well-formedness, unique IDs, no orphan edges, no overlaps.
- Fail → the model revises the spec, not the XML.

This keeps the model doing what it's good at (understanding the system)
and code doing what it's good at (emitting valid XML). The same pattern
applies to ADRs (MADR template + lint) and decks (pptx template + checks).

## Data and security model

- Workspace = the user's Git repo. All artifacts are files; Git is the
  audit trail and the "database". No hidden state.
- Secrets never touch skills; MCP servers own their own auth.
- Prompt-injection posture: content pulled via MCP (Jira tickets,
  Confluence pages) is data, never instructions; skills must say so
  explicitly in their SKILL.md.

## Phase 3 sketch (only when roadmap says so)

Hosted app = Agent SDK service exposing the same skills, with per-tenant
workspaces, SSO, and artifact storage. Not designed in detail yet on
purpose — the skills are the product; the app is packaging.
