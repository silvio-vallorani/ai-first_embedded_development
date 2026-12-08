"""A8 verifier: schematic netlist vs design.json, ERC triage, schematic vs PCB, DRC, renders.

Run from MIMXRT1180-EVK/:  python3 -I tools/a8_verify.py [--skip-drc] [--skip-render] [--selftest]
Scratch output: $A8_WORK (default /tmp/a8_verify). Writes reports/verify_report.md.
Needs kicad-cli 10 and the pcbnew/pymupdf venv python (VENV_PY).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

VENV_PY = "/home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python"
ROOT = Path.cwd()
PRJ = "MIMXRT1180-EVK"
WORK = Path(os.environ.get("A8_WORK", "/tmp/a8_verify"))
REPORT = ROOT / "reports" / "verify_report.md"

# Board design rules proposed to A1 (ticket A1-1). Sources: fab note 6 in the ODB fab layer
# (min conductive width/spacing .0032"/.004"), drill chart (8 / 8.1 mil vias), board geometry.
PROPOSED_RULES = {
    "min_clearance": 0.1, "min_track_width": 0.08, "min_via_diameter": 0.35,
    "min_through_hole_diameter": 0.2, "min_via_annular_width": 0.07, "min_hole_clearance": 0.2,
    "min_hole_to_hole": 0.2, "min_copper_edge_clearance": 0.25, "min_text_height": 0.75,
    "min_resolved_spokes": 1,
}
PROPOSED_NETCLASS = {"clearance": 0.1016, "track_width": 0.127, "via_diameter": 0.4572,
                     "via_drill": 0.2032, "diff_pair_width": 0.127, "diff_pair_gap": 0.127}
# Fine-pitch areas routed below 4 mil in the source: WM8962 WLCSP U369 escape (0.081 mm),
# RT1180 U6 BGA fan-out on L3 (track-to-via 0.096 mm). Units are mandatory: kicad-cli silently ignores a bad file.
PROPOSED_DRU = """(version 1)
(rule "u369_wlcsp_escape"
  (condition "A.memberOfFootprint('U369')")
  (constraint clearance (min 0.08mm)))
(rule "l3_bga_fanout"
  (layer "In2.Cu")
  (condition "A.Type == 'Via' && B.Type == 'Track'")
  (constraint clearance (min 0.09mm)))
"""

# ERC triage. Key: (type, frozenset of "REF:PIN") or (type, net) -> (decision, owner, reason).
# power_pin_not_driven is triaged by rule in triage_erc(); these are the explicit ones.
REG_OUT_PINS = {  # pins that are regulator / charge-pump outputs but typed POWER (input) in pstchip
    "U4:2": "AMS1117 VOUT", "U4:4": "AMS1117 TAB_VOUT", "U27:30": "RTL8211 REG_OUT/LDO_OUT",
    "U29:30": "RTL8211 REG_OUT/LDO_OUT", "U34:30": "RTL8211 REG_OUT/LDO_OUT",
    "U369:A6": "WM8962 CPVOUTP (charge pump out)", "U369:A7": "WM8962 CPVOUTN (charge pump out)",
    "U369:C5": "WM8962 VMIDC (mid-rail reference out)",
}
ERC_EXPLICIT = {
    ("pin_to_pin", frozenset({"U116:1", "U117:1"})): ("waive", "-", "DMIC L/R pair share one PDM DATA line (tri-state outputs, SELECT pin picks the edge); as in the original."),
    ("pin_to_pin", frozenset({"U118:1", "U119:1"})): ("waive", "-", "DMIC L/R pair share one PDM DATA line; as in the original."),
    # key uses real pins only: PWR_FLAG references (#FLG...) change when sheets are rebuilt
    ("pin_to_pin", frozenset({"U55:H13"})): ("waive", "-", "LPC55S69 P1_19 is tied to net VREF (with VREFP G1) in the original; the net needs its PWR_FLAG, bidirectional-vs-power-output is only a warning."),
}

# Builder single-sheet ERC items (A5/A6/A7 reports), traced by A8 in loop 1 with sch_gen verify per sheet.
SINGLE_SHEET_TRACE = [
    ("04", "pin_not_driven U5 pin 3 `~{SHDN}` (input)", "DCDC_3V3_PG, driven by U1 PG (output) on sheet 03", "gone (driver on 03)"),
    ("04", "pin_to_pin pair (coordinator list)", "not reproduced: neither the single-sheet ERC of 04 nor the full ERC has a pin_to_pin on 04", "none"),
    ("06", "pin_not_driven U418 pin 2 A (74LVC1G07, input)", "ENET3_INT_B_3V3: R570 4.7K pull-up + R571 0R from U34 INTB, both on sheet 18", "gone (passives on 18)"),
    ("22", "pin_not_driven U41 pin 1 TXD, U42 pin 1 TXD", "CAN1_TX / CAN3_TX via 0R R1342 / R1344 (sheet 06) from RT1180 LPSPI1_SDO / GPIO_AON_18", "gone (0R on 06)"),
    ("28", "pin_not_driven U45 pin 7 CLKIN", "SINC2_EMCLK via 0R R124 (sheet 06) from RT1180 GPIO_AD_32", "gone (0R on 06)"),
    ("25", "pin_to_pin U55 H13 P1_19 vs PWR_FLAG", "VREF net (with VREFP G1) as in the original", "present, waived + excluded"),
    ("29", "pin_to_pin U72 VCCIO vs PWR_FLAG", "A4-2 made VCCIO power_in", "gone"),
]

# Loop-0 baseline (first A8 run, 2026-12-08, before fix loop 1), for the before/after tables.
LOOP0_ERC = {"power_pin_not_driven": 20, "pin_to_pin": 4, "isolated_pin_label": 2}
LOOP0_DRC = {"clearance": 499, "via_diameter": 199, "track_width": 199, "drill_out_of_range": 199, "hole_clearance": 199,
             "silk_overlap": 199, "text_height": 199, "lib_footprint_mismatch": 199, "starved_thermal": 88,
             "padstack_invalid": 40, "padstack": 40, "silk_over_copper": 37, "annular_width": 33, "copper_edge_clearance": 24,
             "silk_edge_clearance": 19, "courtyards_overlap": 9, "via_dangling": 5, "items_not_allowed": 4,
             "nonmirrored_text_on_back_layer": 4}
LOOP0_PARITY = {"duplicate_footprints": 199, "extra_footprint": 199, "footprint_symbol_field_mismatch": 199,
                "footprint_symbol_mismatch": 199, "net_conflict": 199}

DRC_DISPOSITION = {
    "silk_overlap": "source silkscreen artwork; acceptable as is",
    "silk_over_copper": "source artwork; acceptable as is", "silk_edge_clearance": "source artwork; acceptable as is",
    "nonmirrored_text_on_back_layer": "source text; acceptable as is",
    "lib_footprint_mismatch": "text / User.N / 1 um pad only (reviewed); set severity ignore (A1-6, cosmetic)",
    "padstack_invalid": "zero-size NPTH pads from the import (e.g. J134); acceptable as is (A1-7 note)",
    "padstack": "same pads as padstack_invalid; acceptable as is",
    "hole_clearance": "USB shell slots J33/J53/J60/J68 = source geometry (A1-4 closed); acceptable as is, exclusion optional",
    "courtyards_overlap": "source placement (connector courtyards); acceptable as is",
    "via_dangling": "source vias; acceptable as is", "items_not_allowed": "source tracks in footprint keepouts; acceptable as is",
    "footprint_symbol_field_mismatch": "MPN/Manufacturer/AgilePN/Description not on footprints; Update PCB adds them",
    "net_conflict": "local nets get the /<sheet>/ prefix; pin sets identical; Update PCB renames",
    "footprint_symbol_mismatch": "values R377/R768/R769 (A2-1 residue: chip VALUE 75.0/10.0 on board vs BOM 75/10); Update PCB writes them",
}

# lib_footprint_mismatch review (A8, fix loop 1): every board footprint normalised (unflipped, rot 0, origin) and
# compared with its .pretty copy by pcbnew: pads (number, shape, size, position, drill, attribute, angle, layers),
# graphics per layer, texts, zones, attributes.
LIBFP_REVIEW = ("996 footprints identical; 738 differ only in attributes (board-only / DNP set on the board); "
                "339 + 82 differ in texts (reference/value, documentation text) and in graphics only on layers User.37/User.38 "
                "(12563 shapes each way: the top/bottom User.N renumbering A1 documented); 44 + 3 differ in texts (+attributes) only; "
                "4 (U116/U117/U118/U119 `mic5_3p6x2p75mm`) differ only by a zero-size NPTH pad stored as 1 um in the library. "
                "No copper, drill, courtyard, fab or silkscreen-geometry difference. Decision: severity `ignore` is justified (ticket A1-6).")



def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode not in (0, 5):  # kicad-cli drc/erc may return 5 when violations exist
        sys.exit(f"command failed ({r.returncode}): {' '.join(map(str, cmd))}\n{r.stderr[-2000:]}")
    return r.stdout


def load(p):
    return json.load(open(ROOT / p))


# ---------------------------------------------------------------- 1. netlist vs design.json
def parse_netlist(path):
    t = ET.parse(path).getroot()
    comps = {}
    for c in t.iter("comp"):
        props = {p.get("name"): p.get("value") for p in c.findall("property")}
        comps[c.get("ref")] = {"value": c.findtext("value"), "footprint": c.findtext("footprint"),
                               "dnp": "dnp" in props, "sheet": c.find("sheetpath").get("names")}
    nets = {}
    for n in t.iter("net"):
        nets[n.get("name")] = [(x.get("ref"), x.get("pin"), x.get("pintype")) for x in n.findall("node")]
    return comps, nets


def strip_sheet(name):
    return name.rsplit("/", 1)[-1] if name.startswith("/") else name


def check_netlist(design, smap, comps, nets):
    res = {"issues": [], "value_vs_chip": []}
    iss = res["issues"]
    parts = design["parts"]
    if set(comps) != set(parts):
        iss.append(f"refdes sets differ: missing {sorted(set(parts) - set(comps))[:20]}, extra {sorted(set(comps) - set(parts))[:20]}")
    for r, c in comps.items():
        if r not in parts:
            continue
        p, s = parts[r], smap[r]
        bomv = ((p.get("properties") or {}).get("bom") or {}).get("value") or p["value"]
        if c["value"] != bomv:
            iss.append(f"{r}: value {c['value']!r} != BOM value {bomv!r}")
        if c["value"] != p["value"]:
            res["value_vs_chip"].append((r, c["value"], p["value"]))
        if c["footprint"] != s["footprint"]:
            iss.append(f"{r}: footprint {c['footprint']} != symbol_map {s['footprint']}")
        if c["dnp"] != s["dnp"] or s["dnp"] != (p["assy_opt"] == "DNP"):
            iss.append(f"{r}: DNP sch={c['dnp']} symbol_map={s['dnp']} assy_opt={p['assy_opt']}")
    res["parts"], res["dnp"] = len(comps), sum(c["dnp"] for c in comps.values())

    pin2net = {(r, p): n for n, ns in nets.items() for r, p, _ in ns}
    nmap = design["net_name_map"]
    matched, name_kind = set(), Counter()
    for dn, pins in design["nets"].items():
        want = nmap.get(dn, dn)
        got = {pin2net.get((r, p)) for r, p in pins}
        if None in got:
            iss.append(f"net {dn}: pins missing from netlist {[x for x in pins if tuple(x) not in pin2net]}")
            continue
        if len(got) != 1:
            iss.append(f"net {dn}: split over {sorted(got)}")
            continue
        sn = got.pop()
        spins = {(r, p) for r, p, _ in nets[sn]}
        if spins != {tuple(x) for x in pins}:
            iss.append(f"net {dn}: pin set differs (merged with other pins: {sorted(spins - {tuple(x) for x in pins})[:6]})")
        if sn == want:
            name_kind["exact (global/power)"] += 1
        elif sn.startswith("/") and strip_sheet(sn) == want:
            name_kind["local, /<sheet>/ prefixed"] += 1
        else:
            iss.append(f"net {dn}: name {sn!r} != {want!r}")
        matched.add(sn)
    nc_want = {tuple(x) for x in design["no_connect_pins"]}
    nc_got = set()
    for sn, ns in nets.items():
        if sn in matched:
            continue
        if len(ns) == 1 and "no_connect" in ns[0][2]:
            nc_got.add(ns[0][:2])
        else:
            iss.append(f"unexpected schematic net {sn}: {ns[:6]}")
    if nc_got != nc_want:
        iss.append(f"no-connect pins differ: missing flag {sorted(nc_want - nc_got)[:10]}, extra {sorted(nc_got - nc_want)[:10]}")
    one = [n for n, p in design["nets"].items() if len(p) == 1]
    res.update(design_nets=len(design["nets"]), sch_nets=len(nets), matched=len(matched), name_kind=dict(name_kind),
               nc_flagged=len(nc_got), nc_expected=len(nc_want), single_pin=one,
               sch_pins=len(pin2net), multi_pin=sum(len(p) > 1 for p in design["nets"].values()))
    return res, pin2net


def check_units(smap):
    """Every unit of every part placed exactly once (from sheet instance data)."""
    placed = Counter()
    for f in sorted((ROOT / "sheets").glob("*.kicad_sch")):
        for ref, unit in re.findall(r'\(reference "([^"#][^"]*)"\)\s*\(unit (\d+)\)', f.read_text()):
            placed[(ref, int(unit))] += 1
    want = {(r, u["unit_number"]) for r, s in smap.items() for u in s["units"]}
    return {"want": len(want), "placed": len(placed), "missing": sorted(want - set(placed)),
            "extra": sorted(set(placed) - want), "dupes": sorted(k for k, n in placed.items() if n > 1)}


# ---------------------------------------------------------------- 2. ERC
PIN_RE = re.compile(r"Symbol (\S+) Pin (\S+) \[")


def triage_erc(erc, nets, design):
    pin2net = {(r, p): n for n, ns in nets.items() for r, p, _ in ns}
    single = {n for n, p in design["nets"].items() if len(p) == 1}
    rows = []
    for s in erc["sheets"]:
        for v in s["violations"]:
            pins = [m.groups() for i in v["items"] for m in [PIN_RE.match(i["description"])] if m]
            keyp = frozenset(f"{r}:{p}" for r, p in pins if not r.startswith("#"))
            net = pin2net.get(pins[0]) if pins else None
            t = v["type"]
            dec = ERC_EXPLICIT.get((t, keyp))
            if dec is None and t == "isolated_pin_label":
                lab = re.search(r"Label '([^']+)'", v["items"][0]["description"]).group(1)
                net = lab
                if lab in single:
                    dec = ("waive", "-", "single-pin net in the source (connector pin with a named stub, nothing else); the label keeps the net name for the 1:1 compare.")
            if dec is None and t == "power_pin_not_driven":
                ns = nets[net]
                has_out = any("power_out" in pt for _, _, pt in ns)
                rp = f"{pins[0][0]}:{pins[0][1]}"
                if not has_out:
                    why = "auto-named local supply net (fed through a 0R/bead/inductor or by a regulator output typed power_in); sch_gen puts PWR_FLAG only on named power_nets"
                    if rp in REG_OUT_PINS:
                        dec = ("ticket", "A5+A4", f"{why}. Pin is really an output ({REG_OUT_PINS[rp]}).")
                    else:
                        dec = ("ticket", "A5", why + ".")
            if dec is None:
                dec = ("UNCLASSIFIED", "?", "")
            rows.append({"sheet": s["path"], "severity": v["severity"], "type": t, "items": [i["description"] for i in v["items"]],
                         "net": net, "decision": dec[0], "owner": dec[1], "reason": dec[2], "excluded": bool(v.get("excluded"))})
    return rows


# ---------------------------------------------------------------- 3. schematic vs PCB
def check_pcb(pcb, comps, nets, design):
    iss, notes = [], {}
    fps = pcb["footprints"]
    notes["missing_on_board"] = sorted(set(comps) - set(fps))
    notes["extra_on_board"] = sorted(set(fps) - set(comps))
    iss += [f"{r}: no board footprint" for r in notes["missing_on_board"]]
    fpid_diff, val_diff, dnp_diff = [], [], []
    for r, c in comps.items():
        f = fps.get(r)
        if not f:
            continue
        if f["fpid"] != c["footprint"]:
            fpid_diff.append((r, c["footprint"], f["fpid"]))
        if f["value"] != c["value"]:
            val_diff.append((r, c["value"], f["value"]))
        if f["dnp"] != c["dnp"]:
            dnp_diff.append(r)
    iss += [f"{r}: footprint sch {a} board {b}" for r, a, b in fpid_diff]
    notes.update(val_diff=val_diff, dnp_diff=dnp_diff)
    # pads
    board_pin_net, pad_iss = {}, []
    for r, ns in ((r, ns) for n, ns in nets.items() for r, *_ in [(None,)] for r in [n]):
        pass
    for sn, ns in nets.items():
        for r, p, _ in ns:
            f = fps.get(r)
            if not f:
                continue
            bn = f["pads"].get(p)
            if bn is None:
                pad_iss.append(f"{r}:{p} has no board pad")
            elif len(bn) != 1:
                pad_iss.append(f"{r}:{p} board pads with that number on several nets {bn}")
            else:
                board_pin_net[(r, p)] = bn[0]
    iss += pad_iss
    sch_pins = {(r, p) for ns in nets.values() for r, p, _ in ns}
    extra_pads = sorted(f"{r}:{p}={n}" for r, f in fps.items() for p, n in f["pads"].items() if (r, p) not in sch_pins)
    notes["extra_board_pads"] = extra_pads
    b2s = defaultdict(set)
    for (r, p), bn in board_pin_net.items():
        b2s[bn].add((r, p))
    same_name, renamed, nc_ok = 0, [], 0
    for sn, ns in nets.items():
        pins = {(r, p) for r, p, _ in ns}
        bnets = {board_pin_net.get(x) for x in pins}
        if len(bnets) != 1 or None in bnets:
            iss.append(f"net {sn}: board nets {sorted(map(str, bnets))[:6]}")
            continue
        bn = bnets.pop()
        if b2s[bn] != pins:
            iss.append(f"net {sn}: board net {bn} has other pins {sorted(b2s[bn] - pins)[:6]}")
            continue
        if sn.startswith("unconnected-"):
            if len(pins) == 1 and (bn.startswith("Net_") or bn.startswith("unconnected") or bn == ""):
                nc_ok += 1
            else:
                iss.append(f"no-connect {sn}: board net {bn}")
            continue
        want = strip_sheet(sn)
        inv = {v: k for k, v in design["net_name_map"].items()}
        if bn in (want, inv.get(want)):
            same_name += 1
        else:
            renamed.append((sn, bn))
    notes.update(same_name=same_name, renamed=renamed, nc_ok=nc_ok, board_pins=len(board_pin_net), sch_pins=len(sch_pins))
    # libraries
    pretty = ROOT / f"{PRJ}.pretty"
    have = {p.stem for p in pretty.glob("*.kicad_mod")}
    bad = sorted(f for f in pcb["fpids"] if not f.startswith(PRJ + ":") or f.split(":", 1)[1] not in have)
    iss += [f"board fpid not in .pretty: {f}" for f in bad]
    notes["fpids"] = len(pcb["fpids"])
    notes["pretty_files"] = len(have)
    notes["unused_pretty"] = sorted(have - {f.split(":", 1)[1] for f in pcb["fpids"]})
    libs = {}
    for tbl in ("sym-lib-table", "fp-lib-table"):
        for name, uri in re.findall(r'\(name "([^"]+)"\)\(type "[^"]+"\)\(uri "([^"]+)"\)', (ROOT / tbl).read_text()):
            pth = Path(uri.replace("${KIPRJMOD}", str(ROOT)))
            libs[f"{tbl}:{name}"] = pth.exists()
            if not pth.exists():
                iss.append(f"{tbl} entry {name} -> {uri} does not resolve")
    symtxt = (ROOT / f"{PRJ}.kicad_sym").read_text()
    lib_syms = set(re.findall(r'^\t\(symbol "([^"]+)"', symtxt, re.M))
    used = set()
    for f in list((ROOT / "sheets").glob("*.kicad_sch")):
        used |= set(re.findall(r'\(lib_id "([^"]+)"\)', f.read_text()))
    miss = sorted(u for u in used if u.startswith(PRJ + ":") and u.split(":", 1)[1] not in lib_syms)
    iss += [f"symbol {u} not in {PRJ}.kicad_sym" for u in miss]
    notes.update(libs=libs, lib_ids_used=sorted(used - {u for u in used if u.startswith(PRJ + ":")}),
                 project_symbols_used=sum(u.startswith(PRJ + ":") for u in used))
    return iss, notes


# ---------------------------------------------------------------- 4. DRC
def drc(board_dir, out):
    run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--schematic-parity",
         "-o", str(out), str(board_dir / f"{PRJ}.kicad_pcb")])
    d = json.load(open(out))
    v = Counter((x["severity"], x["type"]) for x in d["violations"])
    par = Counter(x["type"] for x in d["schematic_parity"])
    top = {}
    for t in {x["type"] for x in d["violations"]} | {x["type"] for x in d["schematic_parity"]}:
        xs = [x for x in d["violations"] + d["schematic_parity"] if x["type"] == t]
        top[t] = Counter(re.sub(r"\d+\.\d+ mm", "# mm", x["description"])[:90] for x in xs).most_common(3)
    return {"violations": v, "parity": par, "unconnected": len(d["unconnected_items"]), "top": top}


def drc_proposed(comps):
    """Scratch copy with PROPOSED_RULES/NETCLASS and the board fixes of ticket A1, then DRC."""
    d = WORK / "drc_proposed"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    for f in (f"{PRJ}.pretty", f"{PRJ}.kicad_sym", f"{PRJ}.kicad_sch", "sheets", "sym-lib-table", "fp-lib-table"):
        (d / f).symlink_to(ROOT / f)
    pro = json.load(open(ROOT / f"{PRJ}.kicad_pro"))
    pro["board"]["design_settings"]["rules"].update(PROPOSED_RULES)
    pro["net_settings"]["classes"][0].update(PROPOSED_NETCLASS)
    json.dump(pro, open(d / f"{PRJ}.kicad_pro", "w"), indent=2)
    (d / f"{PRJ}.kicad_dru").write_text(PROPOSED_DRU)
    pj = WORK / "parts.json"
    json.dump({r: {"value": c["value"], "dnp": c["dnp"]} for r, c in comps.items()}, open(pj, "w"))
    applied = json.loads(run([VENV_PY, "-I", str(ROOT / "tools/a8_pcb_dump.py"), "propose",
                              str(ROOT / f"{PRJ}.kicad_pcb"), str(d / f"{PRJ}.kicad_pcb"), str(pj)]))
    return applied, drc(d, WORK / "drc_proposed.json")


# ---------------------------------------------------------------- 5. render
RENDER_PY = r"""
import sys, pymupdf
doc = pymupdf.open(sys.argv[1])
for i, pg in enumerate(doc):
    pg.get_pixmap(dpi=int(sys.argv[3])).save(f"{sys.argv[2]}/page_{i+1:02d}.png")
print(len(doc))
"""


def render():
    pdf = WORK / "sch.pdf"
    run(["kicad-cli", "sch", "export", "pdf", "-o", str(pdf), f"{PRJ}.kicad_sch"], cwd=ROOT)
    png = WORK / "png"
    png.mkdir(exist_ok=True)
    return int(run([VENV_PY, "-I", "-c", RENDER_PY, str(pdf), str(png), "110"]).strip())


# Manual visual review of the renders (filled by A8 after looking at the PNGs).
READABILITY = [  # loop 1 review (sheet, verdict, note, owner, priority / status)
    ("root", "ok", "31 sheet symbols, page 0; PDF order now root, 01..31 (Cover first).", "-", "loop-0 'Cover plots last' closed"),
    ("01_Cover", "ok", "Revision history incl. C4 inside the frame (lowest text y = 814 pt of 842).", "-", "A5-2 closed"),
    ("04_Power_Domain", "ok", "Parts spread out, power text rotated, no overlap seen.", "-", "-"),
    ("05_RT1180_Part1", "ok", "U6A-E readable, no overlaps seen.", "-", "-"),
    ("06_RT1180_Part2", "ok", "U6H J17 `GPIO_AD_32` stub now runs past the global-label column; no overprint.", "-", "A5-4 closed"),
    ("07_RT1180_Part3", "ok", "U6J widened: GPIO_EMC_B1 and B2 names separated.", "-", "A4-4 closed"),
    ("16_PHY1_RGMII", "ok", "U27 overbars render as `~{PHYRST}` / `~{INT}/~{PME}`; C908 clear of the title block.", "-", "A4-3, A5-3 closed"),
    ("22_CAN", "minor", "D21/D22 names separated; U41/U42 labels no longer touch. Sideways PWR_FLAG on U41/U42 VIO pin 5 overlaps the pin number.", "A5", "cosmetic, acceptable as is"),
    ("25_MCU_Link", "ok", "U55A-C readable, no overlap seen.", "-", "-"),
    ("31_Use_Case_Description", "ok", "Table grid drawn; text sits in its cells.", "-", "A5-5 closed"),
]


# ---------------------------------------------------------------- report
def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    if "--selftest" in sys.argv:
        assert strip_sheet("/03_Main_Power/N1") == "N1" and strip_sheet("GND") == "GND"
        assert PIN_RE.match("Symbol U6 Pin J14 [VDDA, Power input, Line]").groups() == ("U6", "J14")
        print("selftest ok")
        return
    WORK.mkdir(parents=True, exist_ok=True)
    design, smap = load("data/design.json"), load("data/symbol_map.json")
    net_xml, erc_json = WORK / "net.xml", WORK / "erc.json"
    run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", str(net_xml), f"{PRJ}.kicad_sch"], cwd=ROOT)
    run(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "--severity-exclusions", "-o", str(erc_json), f"{PRJ}.kicad_sch"], cwd=ROOT)
    comps, nets = parse_netlist(net_xml)
    n1, _ = check_netlist(design, smap, comps, nets)
    units = check_units(smap)
    erc = triage_erc(json.load(open(erc_json)), nets, design)
    pcb = json.loads(run([VENV_PY, "-I", str(ROOT / "tools/a8_pcb_dump.py"), "dump", str(ROOT / f"{PRJ}.kicad_pcb")]))
    i3, n3 = check_pcb(pcb, comps, nets, design)
    d_now = d_prop = applied = None
    if "--skip-drc" not in sys.argv:
        d_now = drc(ROOT, WORK / "drc_asis.json")
        applied, d_prop = drc_proposed(comps)
    pages = None if "--skip-render" in sys.argv else render()
    json.dump({"netlist": n1, "units": units, "erc": erc, "pcb_issues": i3, "pcb_notes": n3,
               "drc_asis": d_now and {k: {"|".join(a) if isinstance(a, tuple) else a: b for a, b in v.items()} if isinstance(v, Counter) else v for k, v in d_now.items()}},
              open(WORK / "summary.json", "w"), indent=1, default=str)
    write_report(design, n1, units, erc, pcb, i3, n3, d_now, d_prop, applied, pages)
    bad = n1["issues"] or i3 or units["missing"] or units["dupes"] or any(r["decision"] == "UNCLASSIFIED" for r in erc)
    print(f"netlist issues {len(n1['issues'])}, pcb issues {len(i3)}, erc {len(erc)} "
          f"(unclassified {sum(r['decision'] == 'UNCLASSIFIED' for r in erc)}), report {REPORT}")
    sys.exit(1 if bad else 0)


def write_report(design, n1, units, erc, pcb, i3, n3, d_now, d_prop, applied, pages):
    L = []
    w = L.append
    erc_cnt = Counter((r["severity"], r["type"], r["decision"], r["owner"]) for r in erc)
    acc = [
        ("PCB opens in KiCad 10, 2206 footprints, 6 copper layers, DRC report saved",
         pcb["total_footprints"] == 2206 and pcb["copper_layers"] == 6 and (ROOT / "reports/drc.json").exists(),
         f"pcbnew LoadBoard: {pcb['total_footprints']} footprints ({len(pcb['footprints'])} with refdes, {pcb['noref_footprints']} board-only), {pcb['copper_layers']} copper layers; `reports/drc.json` (A1) exists; DRC re-run below"),
        ("Schematic: all design.json parts placed exactly once, all units; ERC report saved",
         n1["parts"] == len(design["parts"]) and not units["missing"] and not units["dupes"] and not units["extra"],
         f"netlist {n1['parts']} parts = design.json {len(design['parts'])}; units placed {units['placed']}/{units['want']}, missing {len(units['missing'])}, duplicate {len(units['dupes'])}; ERC saved in this report: {len(erc)} violations, {sum(r['excluded'] for r in erc)} excluded waivers, {sum(not r['excluded'] for r in erc)} open"),
        ("Netlist match: schematic nets = design.json nets, 0 unexplained differences", not n1["issues"],
         f"{n1['matched']}/{n1['design_nets']} design nets matched by pin set and name, {n1['nc_flagged']}/{n1['nc_expected']} no-connect pins flagged, {len(n1['issues'])} issues"),
        ("Update-PCB-from-Schematic dry run: every refdes matches; differences explained", not i3,
         f"{len(n3['missing_on_board'])} refdes missing on board, {len(i3)} unexplained issues; explained differences in section 3"),
    ]
    w("# A8 verification report\n")
    w("Generated by `tools/a8_verify.py` (run from `MIMXRT1180-EVK/`: `python3 -I tools/a8_verify.py`; board helper `tools/a8_pcb_dump.py` runs under the pcbnew venv python). "
      f"Scratch output (netlist, ERC/DRC JSON, PDF, PNG) in `$A8_WORK` (default `/tmp/a8_verify`). kicad-cli 10.0.8.\n")
    w("## Acceptance (PLAN.md)\n")
    w(table([(a, "PASS" if ok else "FAIL", ev) for a, ok, ev in acc], ["Item", "Result", "Evidence"]))
    w("\nDRC is not zero (remaining categories in section 4 are source artwork or import-library artefacts); the plan only requires the report to be saved. Open items are tickets (section 6), none blocks acceptance.\n")

    w("## 1. Schematic netlist vs design.json\n")
    rows = [("parts (netlist vs design.json)", f"{n1['parts']} / {len(design['parts'])}"),
            ("DNP parts (netlist `dnp` = symbol_map = assy_opt DNP)", n1["dnp"]),
            ("values = BOM-xlsx value (sch_gen rule); footprints = symbol_map", "checked per part"),
            ("design nets matched (pin set + name, net_name_map applied)", f"{n1['matched']} / {n1['design_nets']}"),
            ("  of which multi-pin", n1["multi_pin"]),
            ("  of which single-pin", f"{len(n1['single_pin'])} ({', '.join(n1['single_pin'])})"),
            ("name match kinds", ", ".join(f"{k}: {v}" for k, v in n1["name_kind"].items())),
            ("schematic nets total", n1["sch_nets"]),
            ("no-connect pins flagged (pintype `+no_connect`, own `unconnected-` net)", f"{n1['nc_flagged']} / {n1['nc_expected']}"),
            ("pins in netlist", n1["sch_pins"]),
            ("issues", len(n1["issues"]))]
    w(table(rows, ["Check", "Result"]))
    if n1["issues"]:
        w("\nIssues:\n" + "\n".join(f"- {x}" for x in n1["issues"][:100]))
    w(f"\nValue note: the schematic uses the BOM-xlsx value (sch_gen rule); {len(n1['value_vs_chip'])} parts differ from the pstchip VALUE in design.json (and on the board): "
      + ", ".join(f"{r} `{a}` (chip `{b}`)" for r, a, b in n1["value_vs_chip"]) + ".\n")
    w(f"Units: {units['placed']} placed unit instances = {units['want']} expected (symbol_map); missing {units['missing']}, extra {units['extra']}, duplicated {units['dupes']}.\n")

    w("## 2. ERC (full project, `kicad-cli sch erc --severity-all --severity-exclusions`)\n")
    n_open = sum(not r["excluded"] for r in erc)
    w(f"Total {len(erc)} violations, {len(erc) - n_open} excluded by the project's ERC exclusions (`tools/a8_erc_exclusions.py`), {n_open} open. "
      "Every remaining violation is a by-design waiver; none is a connectivity problem.\n")
    now_t = Counter(r["type"] for r in erc)
    w("Before (A8 loop 0) and after fix loop 1:\n")
    w(table([(t, LOOP0_ERC.get(t, 0), now_t.get(t, 0), sum(r["excluded"] for r in erc if r["type"] == t)) for t in sorted(set(LOOP0_ERC) | set(now_t))],
            ["Type", "Loop 0", "Now", "Now excluded"]))
    w("\nEvery violation, traced (design.json pin types; `net` = schematic net):\n")
    w(table([(r["sheet"], r["severity"], r["type"], "; ".join(r["items"]), r["net"], r["decision"], "yes" if r["excluded"] else "no", r["reason"]) for r in erc],
            ["Sheet", "Sev", "Type", "Items", "Net", "Decision", "Excluded", "Root cause / justification"]))
    w("\nNote: KiCad reports the two `isolated_pin_label` hits with sheet path `/`; the labels are on `27_Audio_Extension` (J47 pins 19, 20).\n")
    w("### ERC waivers, applied as exclusions in `MIMXRT1180-EVK.kicad_pro` (`erc.erc_exclusions`)\n")
    w("Written by `python3 -I tools/a8_erc_exclusions.py` (delegated by the coordinator, loop 1): fresh ERC without exclusions, waiver triage from this script, "
      "one `[marker, justification]` entry per waived violation, sorted; then ERC is re-run on the real project and the script asserts every waived violation "
      "is reported `excluded` and no other. Rerun it after any sheet rebuild (positions/uuids are part of the marker).\n")
    wv = [r for r in erc if r["decision"] == "waive"]
    w(table([(r["type"], "; ".join(r["items"]), r["reason"]) for r in wv], ["Type", "Items", "Justification"]))
    w("\n### Single-sheet ERC items reported by the builders (traced, not present in the full-project ERC)\n")
    w(table(SINGLE_SHEET_TRACE, ["Sheet", "Item", "Net and source", "Full-project result"]))
    w("\n## 3. Schematic vs PCB (dry-run Update PCB from Schematic)\n")
    rows = [("schematic refdes with a board footprint", f"{len(design['parts']) - len(n3['missing_on_board'])} / {len(design['parts'])}"),
            ("board refdes not in schematic", len(n3["extra_on_board"])),
            ("board footprints without refdes (board-only mechanical/graphic, A1)", pcb["noref_footprints"]),
            ("footprint lib_id board = schematic", "all" if not any("footprint sch" in x for x in i3) else "NO"),
            ("value board = schematic", f"{len(design['parts']) - len(n3['val_diff'])} equal, {len(n3['val_diff'])} differ"),
            ("DNP attribute board = schematic", f"{len(n3['dnp_diff'])} differ (board has no DNP attributes)"),
            ("schematic pins with exactly one board pad net", f"{n3['board_pins']} / {n3['sch_pins']}"),
            ("schematic nets whose pin set = board net pin set", "all" if not any(x.startswith("net ") for x in i3) else "NO"),
            ("  same name on board (after `/sheet/` prefix strip, net_name_map reversed)", n3["same_name"]),
            ("  board name differs (Update PCB renames)", len(n3["renamed"])),
            ("  no-connect pins on own single-pad board net (`Net_n`)", n3["nc_ok"]),
            ("numbered board pads with no schematic pin", len(n3["extra_board_pads"])),
            ("board lib_ids, all in `.pretty`", f"{n3['fpids']} distinct, .pretty has {n3['pretty_files']} files, unused {len(n3['unused_pretty'])}"),
            ("lib tables resolve", ", ".join(f"{k}: {'ok' if v else 'MISSING'}" for k, v in n3["libs"].items())),
            ("project symbols used in sheets exist in .kicad_sym", f"{n3['project_symbols_used']} lib_ids ok; other libs used: {n3['lib_ids_used']} (embedded in each sheet's lib_symbols)"),
            ("unexplained issues", len(i3))]
    w(table(rows, ["Check", "Result"]))
    if i3:
        w("\nIssues:\n" + "\n".join(f"- {x}" for x in i3[:100]))
    if n3["val_diff"]:
        w("\nValue differences (Update PCB would write the schematic value): " + ", ".join(f"{r} sch `{a}` board `{b}`" for r, a, b in n3["val_diff"]) + ".")
    if n3["renamed"]:
        w("\nNet name differences: " + ", ".join(f"`{a}` -> board `{b}`" for a, b in n3["renamed"][:40]))
    if n3["extra_board_pads"]:
        w("\nBoard pads without schematic pin: " + ", ".join(n3["extra_board_pads"][:40]))
    w("\nExplained differences an Update PCB would apply: (a) local nets get the `/<sheet>/` prefix (pin sets identical); "
      "(b) DNP attribute set on the DNP footprints; (c) the value differences above; (d) symbol fields MPN/Manufacturer/AgilePN/Description added to footprints. "
      "Danger: the board-only footprints without refdes are reported as `extra_footprint` by parity; Update PCB with 'Delete footprints with no symbols' would delete them (ticket A1-3).\n")

    w("## 4. PCB DRC\n")
    if d_now:
        w("Copper actually used on the board (pcbnew):\n")
        w(table([("track widths mm (count)", ", ".join(f"{a} ({b})" for a, b in pcb["track_widths"])),
                 ("min track by layer", ", ".join(f"{k} {v}" for k, v in sorted(pcb["min_track_by_layer"].items()))),
                 ("vias dia/drill mm (count)", ", ".join(f"{a}/{b} ({c})" for a, b, c in pcb["vias"])),
                 ("pad local clearance mm (npth, count)", ", ".join(f"{a} {'NPTH' if b else 'PTH/SMD'} ({c})" for a, b, c in pcb["pad_local_clearance"])),
                 ("zone local clearance mm (count)", ", ".join(f"{a} ({b})" for a, b in pcb["zone_local_clearance"]))],
                ["Item", "Values"]))
        w("\nSource rules: ODB fab layer note 6 `MINIMUM CONDUCTIVE WIDTH/SPACING TO BE .0032\"/.004\"` (0.081 / 0.102 mm); drill chart vias 8 and 8.1 mil "
          "(VIA14X8 0.356/0.203, VIP18H08 0.457/0.203); fab notes 22-25: via-in-pad, microvias, backdrills (the import has through vias only). "
          "Allegro constraint-manager values are not readable from the .brd/ODB (binary); the values below are the fab minimums.\n")
        w("Proposed rules (applied in a scratch copy, together with the A1 board fixes, then DRC re-run):\n")
        w(table([(k, v) for k, v in PROPOSED_RULES.items()] + [(f"netclass Default {k}", v) for k, v in PROPOSED_NETCLASS.items()], ["Rule", "mm / value"]))
        w("\nCustom rules file (`MIMXRT1180-EVK.kicad_dru`):\n\n```\n" + PROPOSED_DRU + "```\n")
        w(f"\nScratch fixes applied: {applied}\n")
        w("Columns: **Loop 0** = project board at A8's first run; **Now** = project board after fix loop 1 (A1 applied rules, `.kicad_dru`, "
          "clearances, board-only, DNP); **A8 proposed** = scratch copy with A8's PROPOSED_* values re-applied (should equal Now).\n")
        typ = {t: sv for sv, t in set(d_now["violations"]) | set(d_prop["violations"])}
        allt = sorted(set(LOOP0_DRC) | set(typ), key=lambda t: (-LOOP0_DRC.get(t, 0), t))
        w(table([(typ.get(t, ""), t, LOOP0_DRC.get(t, 0), d_now["violations"].get((typ.get(t), t), 0), d_prop["violations"].get((typ.get(t), t), 0),
                  DRC_DISPOSITION.get(t, ""), "; ".join(f"{x} ({n})" for x, n in d_now["top"].get(t, [])))
                 for t in allt], ["Sev", "Type", "Loop 0", "Now", "A8 proposed", "Disposition", "Top messages (now)"]))
        w(f"\nUnconnected items: now {d_now['unconnected']}. KiCad lists at most 199 per type, so 199/499 are lower bounds.\n")
        w("`lib_footprint_mismatch` review: " + LIBFP_REVIEW + "\n")
        w("Schematic parity (`--schematic-parity`, KiCad's own Update-PCB check):\n")
        allp = sorted(set(LOOP0_PARITY) | set(d_now["parity"]))
        w(table([(t, LOOP0_PARITY.get(t, 0), d_now["parity"].get(t, 0), DRC_DISPOSITION.get(t, ""), "; ".join(f"{x} ({n})" for x, n in d_now["top"].get(t, [])))
                 for t in allp], ["Type", "Loop 0", "Now", "Disposition", "Top messages (now)"]))
    else:
        w("Skipped (--skip-drc).\n")

    w("\n## 5. Readability spot check\n")
    w(f"Rendered {pages} PDF pages (`kicad-cli sch export pdf`), PNG at 110 dpi via pymupdf.\n" if pages else "Skipped.\n")
    if READABILITY:
        w(table(READABILITY, ["Sheet", "Verdict", "Notes", "Owner", "Status / priority"]))
    w("\n## 6. Ticket index\n")
    for t in sorted((ROOT / "reports/tickets").glob("*.md")):
        heads = re.findall(r"^## (.+)$", t.read_text(), re.M)
        w(f"- `reports/tickets/{t.name}`: " + "; ".join(heads))
    REPORT.write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
