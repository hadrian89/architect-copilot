# Palette — allowed node and group types

Use ONLY these `type` values in diagram specs. The renderer owns colours
and shapes; never invent styles.

## C4 (default for context/container/component diagrams)

| type | meaning | colour |
|------|---------|--------|
| person | human user/actor | dark blue #08427B |
| system | software system (C4 L1) | blue #1168BD |
| container | deployable unit: app, service, db wrapper (C4 L2) | mid blue #438DD5 |
| component | module inside a container (C4 L3) | light blue #85BBF0 |
| external | out-of-scope system | grey #999999 |
| datastore | database/object store (cylinder) | green #2E7D32 |
| queue | message queue/topic (hexagon) | teal #00838F |

## Agentic-AI

| type | meaning | colour |
|------|---------|--------|
| orchestrator | supervisor/orchestrator agent (bold) | deep purple #4527A0 |
| agent | subagent/worker agent | purple #6A3FBF |
| guardrail | input/output validator, policy gate | red #C62828 |
| tool | tool, MCP server, function boundary | orange #F57C00 |

Memory stores use `datastore`; human-in-the-loop uses `person`.

## AWS deployment (default cloud per REQUIREMENTS decision)

| type | meaning | colour |
|------|---------|--------|
| aws.compute | Lambda/ECS/EC2/Bedrock AgentCore runtime | AWS orange #ED7100 |
| aws.storage | S3/DynamoDB/RDS | AWS green #7AA116 |
| aws.network | VPC/ALB/API Gateway/CloudFront | AWS purple #8C4FFF |
| aws.ml | Bedrock/SageMaker | AWS teal #01A88D |

Azure/GCP: to be added as `azure.*` / `gcp.*` when `iconSet` support lands.

## Groups (`style` values)

| style | use for | border |
|-------|---------|--------|
| default | logical grouping | grey dashed |
| trust | trust/security boundary | red dashed |
| cloud | cloud account/VPC boundary | orange dashed |

## Edges

`style`: `solid` (default, synchronous/primary flow) or `dashed`
(async, events, optional). Always label edges with verbs
("invokes", "publishes", "reads/writes").
