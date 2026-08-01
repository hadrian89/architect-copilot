---
description: Generate an architecture diagram (draw.io + Mermaid) from a description
---
Use the drawio-architect skill. Steps: clarify (one round max) → write a
JSON spec using only palette types → render with scripts/render_drawio.py
and scripts/render_mermaid.py → run scripts/validate_drawio.py → deliver
both files with a two-sentence design summary. Fix failures in the SPEC,
never the XML. Request: $ARGUMENTS
