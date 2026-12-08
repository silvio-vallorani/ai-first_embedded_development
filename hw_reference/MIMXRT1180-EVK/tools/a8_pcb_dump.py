"""A8: board helper for tools/a8_verify.py (run with the pcbnew venv python, -I).

  dump    <board>                      -> JSON on stdout: footprints, pad nets, copper stats
  propose <board> <out_board> <parts>  -> copy of the board with the A1 ticket fixes applied
                                          (parts = JSON {ref: {value, dnp}} from the schematic)
"""
import json
import sys
from collections import Counter

import pcbnew

MM = 1e-6  # nm -> mm
ZONE_CLEARANCE_MM = 0.1016  # 4 mil, fab note 6 (min spacing .004")


def dump(path):
    b = pcbnew.LoadBoard(path)
    fps, fpids, noref = {}, Counter(), 0
    for fp in b.GetFootprints():
        fpids[fp.GetFPIDAsString()] += 1
        ref = fp.GetReference()
        if not ref:
            noref += 1
            continue
        pads = {}
        for p in fp.Pads():
            if p.GetNumber():
                pads.setdefault(p.GetNumber(), set()).add(p.GetNetname())
        fps[ref] = {"fpid": fp.GetFPIDAsString(), "value": fp.GetValue(), "dnp": bool(fp.IsDNP()),
                    "board_only": bool(fp.IsBoardOnly()), "pads": {k: sorted(v) for k, v in pads.items()}}
    tracks, vias, min_track, holes, padclr = Counter(), Counter(), {}, Counter(), Counter()
    for t in b.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias[(round(t.GetWidth(pcbnew.F_Cu) * MM, 4), round(t.GetDrillValue() * MM, 4))] += 1
        else:
            w, ln = round(t.GetWidth() * MM, 4), b.GetLayerName(t.GetLayer())
            tracks[w] += 1
            min_track[ln] = min(min_track.get(ln, 9e9), w)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            npth = p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH
            if p.GetDrillSize().x > 0:
                holes[(round(p.GetDrillSize().x * MM, 4), npth)] += 1
            lc = p.GetLocalClearance()
            if lc:
                padclr[(round(lc * MM, 4), npth)] += 1
    zoneclr = Counter(round((z.GetLocalClearance() or 0) * MM, 4) for z in b.Zones())
    out = {
        "footprints": fps, "noref_footprints": noref, "total_footprints": len(b.GetFootprints()),
        "fpids": dict(fpids), "copper_layers": b.GetCopperLayerCount(),
        "track_widths": sorted([w, n] for w, n in tracks.items()), "min_track_by_layer": min_track,
        "vias": sorted([d, h, n] for (d, h), n in vias.items()),
        "pad_holes": sorted([h, npth, n] for (h, npth), n in holes.items()),
        "pad_local_clearance": sorted([c, npth, n] for (c, npth), n in padclr.items()),
        "zone_local_clearance": sorted([c, n] for c, n in zoneclr.items()),
    }
    assert out["total_footprints"] == len(fps) + noref == sum(fpids.values())
    json.dump(out, sys.stdout)


def propose(src, dst, parts_path):
    """Apply the A1 ticket fixes to a scratch copy (never to the project board)."""
    parts = json.load(open(parts_path))
    b = pcbnew.LoadBoard(src)
    n = Counter()
    for fp in b.GetFootprints():
        for p in fp.Pads():  # imported antipad/keepout-derived local clearances (0.254 mm on ~all pads)
            if p.GetLocalClearance() is not None:
                p.SetLocalClearance(None)
                n["pad_clearance_cleared"] += 1
        ref = fp.GetReference()
        if not ref:
            fp.SetBoardOnly(True)
            n["board_only_set"] += 1
            continue
        s = parts[ref]
        if s["dnp"] != fp.IsDNP():
            fp.SetDNP(s["dnp"])
            n["dnp_set"] += 1
        if s["value"] != fp.GetValue():
            fp.SetValue(s["value"])
            n["value_set"] += 1
    for z in b.Zones():
        if (z.GetLocalClearance() or 0) > pcbnew.FromMM(ZONE_CLEARANCE_MM):
            z.SetLocalClearance(pcbnew.FromMM(ZONE_CLEARANCE_MM))
            n["zone_clearance_set"] += 1
    assert n["board_only_set"] > 0
    b.Save(dst)
    json.dump(dict(n), sys.stdout)


if __name__ == "__main__":
    {"dump": dump, "propose": propose}[sys.argv[1]](*sys.argv[2:])
