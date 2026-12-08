#!/usr/bin/env python3 -I
"""Parse source pstxprt.dat + pstchip.dat -> tools/a1_fpmap.json {refdes: {prim, jedec, value}}.
Used to name board footprints (the Allegro import loses footprint names)."""
import re, json, os
here = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(here, "..", "..", "MIMXRT1180-EVK-DESIGNFILE-RevC4", "Schematic", "allegro")
chip = {}
txt = open(os.path.join(src, "pstchip.dat"), errors="replace").read()
for m in re.finditer(r"primitive '([^']+)';(.*?)end_primitive;", txt, re.S):
    body = m.group(2)
    g = lambda k: (re.search(k + r"='([^']*)'", body) or [None, ""])[1]
    chip[m.group(1)] = {"jedec": g("JEDEC_TYPE"), "value": g("VALUE"), "pn": g("PART_NUMBER"), "cls": g("CLASS")}
out = {}
txt = open(os.path.join(src, "pstxprt.dat"), errors="replace").read()
for m in re.finditer(r"PART_NAME\s+(\S+)\s+'([^']+)'", txt):
    ref, prim = m.groups()
    c = chip.get(prim)
    assert c is not None, (ref, prim)
    out[ref] = {"prim": prim, **c}
assert len(out) > 1500, len(out)
json.dump(out, open(os.path.join(here, "a1_fpmap.json"), "w"), indent=0, sort_keys=True)
print(len(out), "refdes;", len({v["jedec"] for v in out.values()}), "jedec types")
