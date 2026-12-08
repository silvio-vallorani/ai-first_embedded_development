#!/usr/bin/env python3 -I
"""A1-1: board design rules in .kicad_pro (rules + Default netclass only) and .kicad_dru. Idempotent."""
import json, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
pro = os.path.join(R, "MIMXRT1180-EVK.kicad_pro")
p = json.load(open(pro))
p["board"]["design_settings"]["rules"].update({
    "min_clearance": 0.1, "min_track_width": 0.08, "min_via_diameter": 0.35, "min_through_hole_diameter": 0.2,
    "min_via_annular_width": 0.07, "min_hole_clearance": 0.2, "min_hole_to_hole": 0.2,
    "min_copper_edge_clearance": 0.25, "min_text_height": 0.75, "min_resolved_spokes": 1})
d = next(c for c in p["net_settings"]["classes"] if c["name"] == "Default")
d.update({"clearance": 0.1016, "track_width": 0.127, "via_diameter": 0.4572, "via_drill": 0.2032,
          "diff_pair_width": 0.127, "diff_pair_gap": 0.127})
json.dump(p, open(pro, "w"), indent=2); open(pro, "a").write("\n")
open(os.path.join(R, "MIMXRT1180-EVK.kicad_dru"), "w").write('''(version 1)
(rule "u369_wlcsp_escape"
  (condition "A.memberOfFootprint('U369')")
  (constraint clearance (min 0.08mm)))
(rule "l3_bga_fanout"
  (layer "In2.Cu")
  (condition "A.Type == 'Via' && B.Type == 'Track'")
  (constraint clearance (min 0.09mm)))
''')
assert json.load(open(pro))["net_settings"]["classes"][0]["via_diameter"] == 0.4572
print("rules + dru written")
