#!/usr/bin/env python3
"""Render a diagram spec (JSON) into a valid draw.io (mxGraph XML) file.

Usage: python render_drawio.py spec.json out.drawio

The model plans the SPEC; this script owns positions, styles and XML.
Layout: layered left-to-right (longest-path layering), groups drawn as
bounding boxes behind their member nodes, legend at the bottom.
Stdlib only — no external dependencies.
"""
from __future__ import annotations

import json
import sys
import html
from collections import defaultdict
from xml.sax.saxutils import quoteattr

# ---------------------------------------------------------------- palette
# Keep in sync with references/palette.md
NODE_STYLES = {
    "person":    "rounded=1;whiteSpace=wrap;html=1;fillColor=#08427B;strokeColor=#052E56;fontColor=#FFFFFF;",
    "system":    "rounded=1;whiteSpace=wrap;html=1;fillColor=#1168BD;strokeColor=#0B4884;fontColor=#FFFFFF;",
    "container": "rounded=1;whiteSpace=wrap;html=1;fillColor=#438DD5;strokeColor=#2E6295;fontColor=#FFFFFF;",
    "component": "rounded=1;whiteSpace=wrap;html=1;fillColor=#85BBF0;strokeColor=#5D82A8;fontColor=#000000;",
    "external":  "rounded=1;whiteSpace=wrap;html=1;fillColor=#999999;strokeColor=#6B6B6B;fontColor=#FFFFFF;",
    "agent":     "rounded=1;whiteSpace=wrap;html=1;fillColor=#6A3FBF;strokeColor=#4A2C86;fontColor=#FFFFFF;",
    "orchestrator": "rounded=1;whiteSpace=wrap;html=1;fillColor=#4527A0;strokeColor=#311B92;fontColor=#FFFFFF;fontStyle=1;",
    "guardrail": "rounded=1;whiteSpace=wrap;html=1;fillColor=#C62828;strokeColor=#8E1B1B;fontColor=#FFFFFF;",
    "tool":      "rounded=1;whiteSpace=wrap;html=1;fillColor=#F57C00;strokeColor=#B25B00;fontColor=#FFFFFF;",
    "datastore": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;fillColor=#2E7D32;strokeColor=#1B5E20;fontColor=#FFFFFF;",
    "queue":     "shape=hexagon;perimeter=hexagonPerimeter2;whiteSpace=wrap;html=1;fillColor=#00838F;strokeColor=#005662;fontColor=#FFFFFF;",
    # AWS deployment basics (simple colour-coded; vendor icon shapes are a later enhancement)
    "aws.compute": "rounded=1;whiteSpace=wrap;html=1;fillColor=#ED7100;strokeColor=#B25400;fontColor=#FFFFFF;",
    "aws.storage": "shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;size=12;fillColor=#7AA116;strokeColor=#5A7710;fontColor=#FFFFFF;",
    "aws.network": "rounded=1;whiteSpace=wrap;html=1;fillColor=#8C4FFF;strokeColor=#6538BD;fontColor=#FFFFFF;",
    "aws.ml":      "rounded=1;whiteSpace=wrap;html=1;fillColor=#01A88D;strokeColor=#017A67;fontColor=#FFFFFF;",
}
GROUP_STYLES = {
    "default": "rounded=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#666666;dashed=1;verticalAlign=top;fontStyle=2;fontColor=#666666;",
    "trust":   "rounded=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#C62828;dashed=1;verticalAlign=top;fontStyle=2;fontColor=#C62828;",
    "cloud":   "rounded=1;whiteSpace=wrap;html=1;fillColor=none;strokeColor=#ED7100;dashed=1;verticalAlign=top;fontStyle=2;fontColor=#ED7100;",
}
EDGE_STYLE_SOLID = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=1;jettySize=auto;"
                    "strokeColor=#555555;fontColor=#333333;fontSize=11;")
EDGE_STYLE_DASHED = EDGE_STYLE_SOLID + "dashed=1;"

NODE_W, NODE_H = 180, 80
X_GAP, Y_GAP = 120, 60
MARGIN = 40
GROUP_PAD = 30


def layer_nodes(nodes, edges):
    """Longest-path layering. Cycles are broken by dropping DFS back edges
    before layering, so feedback loops (e.g. response back to the user)
    don't inflate the layout."""
    ids = [n["id"] for n in nodes]
    idset = set(ids)
    out = defaultdict(list)
    for e in edges:
        if e.get("from") in idset and e.get("to") in idset:
            out[e["from"]].append(e["to"])

    # DFS to identify back edges (grey = on current stack)
    WHITE, GREY, BLACK = 0, 1, 2
    colour = {i: WHITE for i in ids}
    dag = defaultdict(list)

    def dfs(u):
        colour[u] = GREY
        for v in out[u]:
            if colour[v] == GREY:
                continue  # back edge — drop from layering
            dag[u].append(v)
            if colour[v] == WHITE:
                dfs(v)
        colour[u] = BLACK

    for i in ids:
        if colour[i] == WHITE:
            dfs(i)

    # longest-path layering via topological order (iterative Kahn)
    indeg = {i: 0 for i in ids}
    for u in dag:
        for v in dag[u]:
            indeg[v] += 1
    queue = [i for i in ids if indeg[i] == 0]
    layer = {i: 0 for i in ids}
    while queue:
        u = queue.pop(0)
        for v in dag[u]:
            layer[v] = max(layer[v], layer[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                queue.append(v)
    return layer


def compute_positions(spec):
    nodes = spec.get("nodes", [])
    edges = spec.get("edges", [])
    layers = layer_nodes(nodes, edges)
    # group nodes of the same group adjacently within a layer
    by_layer = defaultdict(list)
    for n in nodes:
        by_layer[layers[n["id"]]].append(n)
    for lst in by_layer.values():
        lst.sort(key=lambda n: (n.get("group") or "", n["label"]))

    pos = {}
    for lx in sorted(by_layer):
        col = by_layer[lx]
        total_h = len(col) * NODE_H + (len(col) - 1) * Y_GAP
        y0 = MARGIN + 60  # leave room for title
        for i, n in enumerate(col):
            x = MARGIN + lx * (NODE_W + X_GAP)
            y = y0 + i * (NODE_H + Y_GAP)
            pos[n["id"]] = (x, y)
        # centre shorter columns vertically against the tallest column
    max_h = max((len(v) for v in by_layer.values()), default=1)
    tallest = max_h * NODE_H + (max_h - 1) * Y_GAP
    for lx in sorted(by_layer):
        col = by_layer[lx]
        col_h = len(col) * NODE_H + (len(col) - 1) * Y_GAP
        shift = (tallest - col_h) / 2
        for n in col:
            x, y = pos[n["id"]]
            pos[n["id"]] = (x, y + shift)
    return pos, layers


def compute_endpoints(spec, pos, layers):
    """Spread edge anchor points along source/target boundaries so parallel
    edges don't overlay each other's initial/final orthogonal segments.

    For each source, edges are ranked by target y-position and exit points
    are spaced evenly along the right edge (forward) or top edge (back).
    Same treatment for incoming edges on the target's left/top boundary.
    """
    edges = spec.get("edges", [])
    idset = {n["id"] for n in spec.get("nodes", [])}
    valid = [i for i, e in enumerate(edges)
             if e.get("from") in idset and e.get("to") in idset]

    by_source: dict[str, list[int]] = defaultdict(list)
    by_target: dict[str, list[int]] = defaultdict(list)
    for i in valid:
        by_source[edges[i]["from"]].append(i)
        by_target[edges[i]["to"]].append(i)
    for idxs in by_source.values():
        idxs.sort(key=lambda i: (pos[edges[i]["to"]][1], pos[edges[i]["to"]][0]))
    for idxs in by_target.values():
        idxs.sort(key=lambda i: (pos[edges[i]["from"]][1], pos[edges[i]["from"]][0]))

    ep: dict[int, dict[str, tuple[float, float]]] = {i: {} for i in valid}
    for src, idxs in by_source.items():
        n = len(idxs)
        for rank, i in enumerate(idxs):
            back = layers[edges[i]["to"]] < layers[src]
            frac = (rank + 1) / (n + 1)
            # back edges leave from top of source (edge loops up and over);
            # forward and same-layer edges leave from right side.
            ep[i]["exit"] = (frac, 0.0) if back else (1.0, frac)
    for tgt, idxs in by_target.items():
        n = len(idxs)
        for rank, i in enumerate(idxs):
            back = layers[tgt] < layers[edges[i]["from"]]
            frac = (rank + 1) / (n + 1)
            # back edges enter target from the top too, so the loop reads as a U-turn.
            ep[i]["entry"] = (frac, 0.0) if back else (0.0, frac)
    return ep


def group_boxes(spec, pos):
    boxes = {}
    for g in spec.get("groups", []):
        members = [n["id"] for n in spec.get("nodes", []) if n.get("group") == g["id"]]
        if not members:
            continue
        xs = [pos[m][0] for m in members]
        ys = [pos[m][1] for m in members]
        x0, y0 = min(xs) - GROUP_PAD, min(ys) - GROUP_PAD
        x1 = max(xs) + NODE_W + GROUP_PAD
        y1 = max(ys) + NODE_H + GROUP_PAD
        boxes[g["id"]] = (x0, y0, x1 - x0, y1 - y0)
    return boxes


def esc(s):
    return html.escape(str(s), quote=True)


def cell(cid, value, style, x, y, w, h, vertex=True):
    return (f'<mxCell id={quoteattr(cid)} value={quoteattr(value)} style={quoteattr(style)} '
            f'vertex="1" parent="1"><mxGeometry x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" '
            f'height="{h:.0f}" as="geometry"/></mxCell>')


def edge_cell(cid, value, style, src, tgt):
    return (f'<mxCell id={quoteattr(cid)} value={quoteattr(value)} style={quoteattr(style)} '
            f'edge="1" parent="1" source={quoteattr(src)} target={quoteattr(tgt)}>'
            f'<mxGeometry relative="1" as="geometry"/></mxCell>')


def node_label(n):
    label = n["label"]
    if n.get("desc"):
        label += f'\n\n{n["desc"]}'
    tech = n.get("tech")
    if tech:
        label = f'{n["label"]}\n[{tech}]' + (f'\n\n{n["desc"]}' if n.get("desc") else "")
    return label


def render(spec):
    pos, layers = compute_positions(spec)
    boxes = group_boxes(spec, pos)
    endpoints = compute_endpoints(spec, pos, layers)
    cells = []

    # groups first (behind nodes)
    for g in spec.get("groups", []):
        if g["id"] not in boxes:
            continue
        x, y, w, h = boxes[g["id"]]
        style = GROUP_STYLES.get(g.get("style", "default"), GROUP_STYLES["default"])
        cells.append(cell(f'grp-{g["id"]}', g.get("label", g["id"]), style, x, y, w, h))

    # nodes
    for n in spec.get("nodes", []):
        style = NODE_STYLES.get(n.get("type", "system"), NODE_STYLES["system"])
        x, y = pos[n["id"]]
        cells.append(cell(n["id"], node_label(n), style, x, y, NODE_W, NODE_H))

    # edges
    for i, e in enumerate(spec.get("edges", [])):
        base = EDGE_STYLE_DASHED if e.get("style") == "dashed" else EDGE_STYLE_SOLID
        anchors = endpoints.get(i)
        if anchors:
            ex, ey = anchors["exit"]
            ax, ay = anchors["entry"]
            base += (f"exitX={ex:.3f};exitY={ey:.3f};exitDx=0;exitDy=0;"
                     f"entryX={ax:.3f};entryY={ay:.3f};entryDx=0;entryDy=0;")
        cells.append(edge_cell(f'e{i}', e.get("label", ""), base, e["from"], e["to"]))

    # title
    all_x = [p[0] for p in pos.values()] or [0]
    width = max(all_x) + NODE_W
    cells.insert(0, cell("title", spec.get("title", "Untitled"),
                         "text;html=1;fontSize=18;fontStyle=1;align=left;", MARGIN, 10, width, 30))

    # legend
    used_types = sorted({n.get("type", "system") for n in spec.get("nodes", [])})
    ly = max((pos[n["id"]][1] for n in spec.get("nodes", [])), default=100) + NODE_H + 80
    cells.append(cell("legend-title", "Legend", "text;html=1;fontStyle=1;fontSize=12;align=left;",
                      MARGIN, ly, 100, 20))
    for i, t in enumerate(used_types):
        lx = MARGIN + i * 150
        cells.append(cell(f'legend-{t}', t, NODE_STYLES.get(t, NODE_STYLES["system"]),
                          lx, ly + 30, 120, 30))

    body = "\n        ".join(cells)
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<mxfile host="app.diagrams.net" type="device">
  <diagram id="d1" name={quoteattr(spec.get("title", "Diagram"))}>
    <mxGraphModel dx="1000" dy="800" grid="1" gridSize="10" guides="1" tooltips="1"
      connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1600"
      pageHeight="1200" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {body}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
'''


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    with open(sys.argv[1]) as f:
        spec = json.load(f)
    xml = render(spec)
    with open(sys.argv[2], "w") as f:
        f.write(xml)
    print(f"Rendered {len(spec.get('nodes', []))} nodes, "
          f"{len(spec.get('edges', []))} edges -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
