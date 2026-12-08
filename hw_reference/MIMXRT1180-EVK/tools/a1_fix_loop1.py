#!/usr/bin/env python3
"""Fix loop 1 board edits (kicad venv python): A1-2 board-only, A1-1 clearances, A1-3 DNP + values.
Values/DNP are read from data/symbol_map.json at run time. Idempotent."""
import pcbnew, json, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PCB = os.path.join(ROOT, "MIMXRT1180-EVK.kicad_pcb")
sm = json.load(open(os.path.join(ROOT, "data", "symbol_map.json")))
b = pcbnew.LoadBoard(PCB)
n_bo = n_dnp = n_val = n_pad = n_zone = 0; val_changes = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if not ref:                                   # A1-2
        fp.SetBoardOnly(True); fp.SetExcludedFromBOM(True); fp.SetExcludedFromPosFiles(True); n_bo += 1
        continue
    s = sm[ref]                                   # KeyError = board/symbol_map mismatch, must be fixed upstream
    fp.SetDNP(bool(s["dnp"])); n_dnp += bool(s["dnp"])   # A1-3
    if s["value"] != fp.GetValue():
        val_changes.append((ref, fp.GetValue(), s["value"])); fp.SetValue(s["value"]); n_val += 1
for fp in b.GetFootprints():                      # A1-1: drop imported per-pad clearances
    for p in fp.Pads():
        if p.GetLocalClearance() is not None:
            p.SetLocalClearance(None); n_pad += 1
for z in b.Zones():                               # A1-1: zones 0.5 mm -> 0.1016 mm (no refill)
    if z.GetLocalClearance() == 500000:
        z.SetLocalClearance(101600); n_zone += 1
pcbnew.SaveBoard(PCB, b)
assert n_bo == 467 and sum(1 for f in b.GetFootprints() if f.IsDNP()) == n_dnp
print("board-only", n_bo, "dnp", n_dnp, "values changed", val_changes, "pad clearances cleared", n_pad, "zones", n_zone)
