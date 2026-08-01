#!/usr/bin/env python3
"""Parse a renderer-produced .drawio file back into a diagram spec (JSON).

Usage: python parse_drawio.py in.drawio spec.json
Round-trips files produced by render_drawio.py (style→type reverse lookup).
Hand-drawn files parse best-effort: unknown styles map to type "system".
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET

from render_drawio import NODE_STYLES, GROUP_STYLES

STYLE_TO_TYPE = {v: k for k, v in NODE_STYLES.items()}
STYLE_TO_GROUP = {v: k for k, v in GROUP_STYLES.items()}


def main(inp, outp):
    tree = ET.parse(inp)
    cells = tree.getroot().findall(".//mxCell")
    title = "Untitled"
    groups, nodes, edges = [], [], []
    node_ids = set()

    # group membership by geometry containment
    group_rects = {}
    for c in cells:
        cid = c.get("id", "")
        if cid == "title":
            title = c.get("value", title).split("\n")[0]
        elif cid.startswith("grp-"):
            g = c.find("mxGeometry")
            gid = cid[4:]
            group_rects[gid] = (float(g.get("x")), float(g.get("y")),
                                float(g.get("width")), float(g.get("height")))
            groups.append({"id": gid, "label": c.get("value", gid),
                           "style": STYLE_TO_GROUP.get(c.get("style", ""), "default")})

    def owning_group(x, y, w, h):
        for gid, (gx, gy, gw, gh) in group_rects.items():
            if x >= gx and y >= gy and x + w <= gx + gw and y + h <= gy + gh:
                return gid
        return None

    for c in cells:
        cid = c.get("id", "")
        if c.get("vertex") == "1" and not cid.startswith(("grp-", "legend", "title")):
            g = c.find("mxGeometry")
            x, y = float(g.get("x", 0)), float(g.get("y", 0))
            w, h = float(g.get("width", 0)), float(g.get("height", 0))
            label = (c.get("value") or "").split("\n")[0]
            node = {"id": cid, "label": label,
                    "type": STYLE_TO_TYPE.get(c.get("style", ""), "system")}
            grp = owning_group(x, y, w, h)
            if grp:
                node["group"] = grp
            nodes.append(node)
            node_ids.add(cid)

    for c in cells:
        if c.get("edge") == "1":
            e = {"from": c.get("source"), "to": c.get("target")}
            if c.get("value"):
                e["label"] = c.get("value")
            if "dashed=1" in (c.get("style") or ""):
                e["style"] = "dashed"
            edges.append(e)

    spec = {"title": title, "groups": groups, "nodes": nodes, "edges": edges}
    with open(outp, "w") as f:
        json.dump(spec, f, indent=2)
    print(f"Parsed {len(nodes)} nodes, {len(edges)} edges -> {outp}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    main(sys.argv[1], sys.argv[2])
