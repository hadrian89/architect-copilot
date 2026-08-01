# Eval prompts — drawio-architect (run all 5 before any release)

Pass criteria per prompt: validator passes; opens cleanly in diagrams.net;
owner rates layout >= 4/5; both .drawio and .mmd produced from one spec.

1. "Draw a C4 container diagram for an online banking system: customers use
   a mobile app and web app, both call an API gateway, which routes to an
   accounts service and a payments service; payments publishes to Kafka;
   both services use a shared PostgreSQL; auth via external OIDC provider."

2. "Design an agentic AI system diagram: a supervisor agent on a frontier
   model routes to three subagents (retrieval, analysis, report-writer),
   with input and output guardrails, a vector memory store, and MCP tools
   for web search and Jira. Show the trust boundary."

3. "AWS deployment diagram for a RAG chatbot: CloudFront, API Gateway,
   Lambda orchestrator, Bedrock for the model, OpenSearch for vectors,
   S3 for documents, DynamoDB for sessions. Everything except CloudFront
   inside a VPC."

4. "Take the agentic-supervisor template and add a human-in-the-loop
   approval step between the output guardrail and the user, plus an audit
   log datastore written by the orchestrator." (tests edit/extend flow)

5. "Draw a context diagram for a mortgage origination platform with 30
   integrations." (tests the >20-node rule: must propose splitting, not cram)
