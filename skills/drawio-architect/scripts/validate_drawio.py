#!/usr/bin/env python3
"""Validate a generated .drawio file. Exit 0 = pass, 1 = fail.

Checks: well-formed XML, mxfile/mxGraphModel structure, unique cell ids,
edges reference existing vertices, no overlapping non-group vertices,
legend present. Usage: python validate_drawio.py file.drawio
"""
from __future__ import annotations

import sys
import xml.etree.ElementTree as ET

errors: list[str] = []


def fail(msg):
    errors.append(msg)


def rects_overlap(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return not (ax + aw <= bx or bx + bw <= ax or ay + ah <= by or by + bh <= ay)


def main(path):
    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        print(f"FAIL: XML not well-formed: {e}")
        return 1
    root = tree.getroot()
    if root.tag != "mxfile":
        fail("root element is not <mxfile>")
    model = root.find(".//mxGraphModel")
    if model is None:
        fail("missing <mxGraphModel>")
        report(path)
        return 1

    cells = model.findall(".//mxCell")
    ids = [c.get("id") for c in cells]
    if len(ids) != len(set(ids)):
        dupes = {i for i in ids if ids.count(i) > 1}
        fail(f"duplicate cell ids: {sorted(dupes)}")

    vertex_ids = {c.get("id") for c in cells if c.get("vertex") == "1"}
    for c in cells:
        if c.get("edge") == "1":
            s, t = c.get("source"), c.get("target")
            if s not in vertex_ids:
                fail(f"edge {c.get('id')} has unknown source '{s}'")
            if t not in vertex_ids:
                fail(f"edge {c.get('id')} has unknown target '{t}'")

    # overlap check on non-group, non-legend, non-title vertices
    rects = {}
    for c in cells:
        cid = c.get("id", "")
        if c.get("vertex") != "1":
            continue
        if cid.startswith(("grp-", "legend", "title")):
            continue
        g = c.find("mxGeometry")
        if g is None:
            fail(f"vertex {cid} missing geometry")
            continue
        rects[cid] = (float(g.get("x", 0)), float(g.get("y", 0)),
                      float(g.get("width", 0)), float(g.get("height", 0)))
    keys = sorted(rects)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            if rects_overlap(rects[a], rects[b]):
                fail(f"nodes overlap: {a} and {b}")

    if not any((c.get("id") or "").startswith("legend") for c in cells):
        fail("no legend found")

    node_count = len(rects)
    if node_count > 20:
        fail(f"{node_count} nodes (>20) — split into multiple linked diagrams")

    return report(path)


def report(path):
    if errors:
        print(f"FAIL: {path}")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"PASS: {path}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
