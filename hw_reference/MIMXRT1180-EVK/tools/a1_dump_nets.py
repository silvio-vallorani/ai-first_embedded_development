#!/usr/bin/env python3
"""Dump board nets and footprints to data/pcb_nets.json (kicad venv python)."""
import pcbnew, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
b = pcbnew.LoadBoard(os.path.join(ROOT, "MIMXRT1180-EVK.kicad_pcb"))
nets, fps, npads = {}, {}, 0
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if not ref: continue   # ref-less board-only graphics symbols
    assert ref not in fps, ref
    c = fp.GetPosition()
    fps[ref] = {"fpid": str(fp.GetFPID().GetUniStringLibId()), "value": fp.GetValue(),
                "side": "B" if fp.IsFlipped() else "F", "x": round(c.x / 1e6, 4), "y": round(c.y / 1e6, 4),
                "rot": round(fp.GetOrientationDegrees(), 3)}
    for p in fp.Pads():
        n = p.GetNetname()
        if n:
            nets.setdefault(n, []).append([ref, p.GetNumber()]); npads += 1
for v in nets.values(): v.sort()
assert len(fps) == 1739 and nets
json.dump({"nets": dict(sorted(nets.items())), "footprints": dict(sorted(fps.items()))},
          open(os.path.join(ROOT, "data", "pcb_nets.json"), "w"), indent=0)
print(len(fps), "footprints", len(nets), "nets", npads, "net pads")
