#!/usr/bin/env python3 -I
import json, os, collections
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reports")
d = json.load(open(os.path.join(R, "drc.json")))
out = []
for sec in ("violations", "unconnected_items", "schematic_parity"):
    c = collections.Counter((v["severity"], v["type"]) for v in d.get(sec, []))
    out.append(f"== {sec}: {sum(c.values())}")
    out += [f"  {n:6d}  {s:8s} {t}" for (s, t), n in c.most_common()]
open(os.path.join(R, "drc_summary.txt"), "w").write("\n".join(out) + "\n")
assert "violations" in d
print("\n".join(out))
