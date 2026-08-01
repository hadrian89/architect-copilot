#!/usr/bin/env python3
"""Render the same diagram spec (JSON) into Mermaid flowchart syntax (R9).

Usage: python render_mermaid.py spec.json out.mmd
One spec, multiple renders: .drawio for editing, .mmd for diffs and docs.
"""
from __future__ import annotations

import json
import re
import sys

CLASS_COLOURS = {
    "person": "#08427B", "system": "#1168BD", "container": "#438DD5",
    "component": "#85BBF0", "external": "#999999", "agent": "#6A3FBF",
    "orchestrator": "#4527A0", "guardrail": "#C62828", "tool": "#F57C00",
    "datastore": "#2E7D32", "queue": "#00838F",
    "aws.compute": "#ED7100", "aws.storage": "#7AA116",
    "aws.network": "#8C4FFF", "aws.ml": "#01A88D",
}


def mid(s):
    """Mermaid-safe id."""
    return re.sub(r"[^A-Za-z0-9_]", "_", s)


def q(label):
    return '"' + label.replace('"', "'") + '"'


def shape(nid, n):
    t = n.get("type", "system")
    label = n["label"] + (f"<br/><i>{n['tech']}</i>" if n.get("tech") else "")
    if t in ("datastore", "aws.storage"):
        return f'{nid}[({q(label)})]'
    if t == "queue":
        return f'{nid}{{{{{q(label)}}}}}'
    if t == "person":
        return f'{nid}([{q(label)}])'
    return f'{nid}[{q(label)}]'


def render(spec):
    lines = ["flowchart LR", f'  %% {spec.get("title", "Untitled")}']
    grouped = {}
    for n in spec.get("nodes", []):
        grouped.setdefault(n.get("group"), []).append(n)

    group_labels = {g["id"]: g.get("label", g["id"]) for g in spec.get("groups", [])}
    for gid, nodes in grouped.items():
        indent = "  "
        if gid:
            lines.append(f'  subgraph {mid(gid)}[{q(group_labels.get(gid, gid))}]')
            indent = "    "
        for n in nodes:
            lines.append(indent + shape(mid(n["id"]), n))
        if gid:
            lines.append("  end")

    for e in spec.get("edges", []):
        arrow = "-.->" if e.get("style") == "dashed" else "-->"
        label = f'|{q(e["label"])}|' if e.get("label") else ""
        lines.append(f'  {mid(e["from"])} {arrow}{label} {mid(e["to"])}')

    used = sorted({n.get("type", "system") for n in spec.get("nodes", [])})
    for t in used:
        c = CLASS_COLOURS.get(t, "#1168BD")
        dark_text = t == "component"
        fc = "#000000" if dark_text else "#FFFFFF"
        lines.append(f'  classDef {mid(t)} fill:{c},color:{fc},stroke:#333;')
    for n in spec.get("nodes", []):
        lines.append(f'  class {mid(n["id"])} {mid(n.get("type", "system"))};')
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1]) as f:
        spec = json.load(f)
    with open(sys.argv[2], "w") as f:
        f.write(render(spec))
    print(f"Rendered Mermaid -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
