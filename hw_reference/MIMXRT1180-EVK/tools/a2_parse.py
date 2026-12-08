#!/usr/bin/env python3 -I
"""A2: parse OrCAD/Allegro pstxnet/pstxprt/pstchip + BOM files -> data/design.json.
Run: python3 -I tools/a2_parse.py   (stdlib only; xlsx read via zipfile)."""
import json, re, sys, zipfile
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent          # MIMXRT1180-EVK/
SRC = ROOT.parent / "MIMXRT1180-EVK-DESIGNFILE-RevC4"
ALL = SRC / "Schematic" / "allegro"
PROP = re.compile(r"(\w+)='((?:[^']|'')*)'")

def rd(p):
    return Path(p).read_text(encoding="latin-1")

# ---------- pstchip ----------
def parse_chips(txt):
    chips = {}
    for m in re.finditer(r"^primitive '((?:[^']|'')*)';\n(.*?)^end_primitive;", txt, re.S | re.M):
        name, body = m.group(1), m.group(2)
        pm = re.search(r"^  pin\n(.*?)^  end_pin;", body, re.S | re.M)
        bm = re.search(r"^  body\n(.*?)^  end_body;", body, re.S | re.M)
        pins, nsec = [], 1
        raw = []  # (name, props)
        cur = None
        for ln in (pm.group(1).splitlines() if pm else []):
            k = re.match(r"^    '((?:[^']|'')*)':\s*$", ln)
            if k:
                cur = (k.group(1), {}); raw.append(cur)
            else:
                for a, b in PROP.findall(ln):
                    cur[1][a] = b
        for pname, pr in raw:
            nums = pr["PIN_NUMBER"].strip("()").split(",")
            nsec = max(nsec, len(nums))
            if pr.get("BIDIRECTIONAL") == "TRUE": t = "BIDIRECTIONAL"
            elif "PINUSE" in pr: t = pr["PINUSE"]
            elif "INPUT_LOAD" in pr and "OUTPUT_LOAD" in pr: t = "INPUT_OUTPUT"
            elif "INPUT_LOAD" in pr: t = "INPUT"
            elif "OUTPUT_LOAD" in pr: t = "OUTPUT"
            else: t = "UNSPEC"
            for i, n in enumerate(nums):
                if n != "0":
                    pins.append({"number": n, "name": pname, "type": t, "section": i + 1})
        body_props = dict(PROP.findall(bm.group(1))) if bm else {}
        chips[name] = {"pins": pins, "pin_count": len({p["number"] for p in pins}),
                       "sections": nsec, "body": body_props}
    return chips

# ---------- pstxprt ----------
def parse_parts(txt, chips):
    parts, inst2sec = {}, {}
    cur = None
    pat = re.compile(r"^(PART_NAME)\s+(\S+) '((?:[^']|'')*)':(.*?);|^(SECTION_NUMBER) (\d+)\n\s*'([^']*)':(.*?);", re.S | re.M)
    for m in pat.finditer(txt):
        if m.group(1):
            ref, prim = m.group(2), m.group(3)
            assert ref not in parts, "dup refdes " + ref
            cur = parts[ref] = {"part_name": prim, "props": dict(PROP.findall(m.group(4))), "sections": []}
            cur["_ref"] = ref
        else:
            pr = dict(PROP.findall(m.group(8)))
            pg = re.search(r":page(\d+)_", pr["P_PATH"])
            sec = {"n": int(m.group(6)), "label": pr.get("SECTION", ""), "instance": m.group(7),
                   "page": int(pg.group(1)) if pg else None}
            cur["sections"].append(sec)
            inst2sec[m.group(7)] = (cur["_ref"], sec["n"])
            for k, v in pr.items():
                if k not in ("C_PATH", "P_PATH", "PRIM_FILE", "SECTION"):
                    cur["props"].setdefault(k, v)
    return parts, inst2sec

# ---------- pstxnet ----------
def parse_nets(txt):
    nets, npins = {}, 0
    for m in re.finditer(r"^NET_NAME\n'((?:[^']|'')*)'\n(.*?)(?=^NET_NAME\n|\Z)", txt, re.S | re.M):
        name = m.group(1)
        assert name not in nets, "dup net " + name
        nodes = re.findall(r"^NODE_NAME\t(\S+) (\S+)\n\s*'([^']*)':\n\s*'((?:[^']|'')*)':", m.group(2), re.M)
        assert len(nodes) == m.group(2).count("NODE_NAME"), name
        nets[name] = nodes
        npins += len(nodes)
    return nets, npins

# ---------- BOM ----------
def num(t):
    """Numeric xlsx cell -> shortest round-trip text (5.0000000000000001E-3 -> 0.005, 75.0 -> 75)."""
    try: f = float(t)
    except ValueError: return t
    return str(int(f)) if f == int(f) and abs(f) < 1e15 else repr(f)

def xlsx_rows(p):
    M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    z = zipfile.ZipFile(p)
    ss = [''.join(t.text or '' for t in si.iter(M + 't')) for si in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    for row in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).iter(M + 'row'):
        d = {}
        for c in row:
            v = c.find(M + 'v')
            if v is not None:
                d[''.join(ch for ch in c.get('r') if ch.isalpha())] = ss[int(v.text)] if c.get('t') == 's' else num(v.text)
        yield d

def parse_bom():
    """BOM/SCH-50577_C4.xlsx -> {ref: {...}}; also qty/ref bookkeeping."""
    out, rows = {}, []
    for d in xlsx_rows(SRC / "BOM" / "SCH-50577_C4.xlsx"):
        if d.get("A", "").isdigit() and d.get("E"):
            refs = [r.strip() for r in d["E"].split(",") if r.strip()]
            rows.append((d, refs))
            for r in refs:
                out[r] = {"agile_pn": d.get("C", "").strip(), "assy_opt": d.get("D", "").strip(),
                          "value": d.get("F", ""), "description": d.get("G", ""), "assy_note": d.get("H", ""),
                          "mfg": d.get("I", ""), "mfg_pn": d.get("J", ""), "pcb_footprint": d.get("K", ""),
                          "item": d["A"]}
    return out, rows

def parse_bom_txt():
    """Schematic/SCH-50577_C4.BOM -> {ref: (agile_pn, assy_opt)}"""
    out = {}
    for ln in rd(SRC / "Schematic" / "SCH-50577_C4.BOM").splitlines():
        f = ln.split("\t")
        if len(f) >= 7 and f[0].isdigit():
            for r in f[6].split(","):
                if r.strip(): out[r.strip()] = (f[2].strip(), f[3].strip())
    return out

def page_titles():
    b = (SRC / "Schematic" / "SCH-50577_C4.DSN").read_bytes()
    u16 = {m.group(0) for m in re.finditer(rb"(?:[0-9A-Za-z .&/_\-]\x00){5,}", b)}
    u16 = {s.decode("utf-16le") for s in u16}
    asc = {m.group(0).decode() for m in re.finditer(rb"[0-9A-Za-z .&/_\-]{5,}", b)}
    short = {}
    for s in u16:
        m = re.match(r"^(\d\d) \S", s)
        if m and 1 <= int(m.group(1)) <= 31: short.setdefault(int(m.group(1)), set()).add(s)
    titles = {}
    for n, c in short.items():
        base = min(c, key=len)  # utf-16 titles are truncated at first '/'; extend from ascii hits
        ext = [a for a in asc if a.startswith(base) and len(a) > len(base) and not re.search(r"\d\d [A-Z]{2,}\b.*(OHM|MHZ)", a)]
        titles[n] = max(ext + [base], key=len) if ext else base
    return titles

# ---------- net name map ----------
BAD = re.compile(r"[\s{}/\\\"'%;]")
def kicad_safe(n):
    """URL-style escape: bad chars and a leading '~' -> %HH; '%' -> %25. Reversible via unescape()."""
    s = BAD.sub(lambda m: "%%%02X" % ord(m.group(0)), n)
    return "%7E" + s[1:] if s.startswith("~") else s
def unescape(s):
    return re.sub(r"%([0-9A-F]{2})", lambda m: chr(int(m.group(1), 16)), s)

def main():
    chips = parse_chips(rd(ALL / "pstchip.dat"))
    xprt = rd(ALL / "pstxprt.dat"); xnet = rd(ALL / "pstxnet.dat")
    parts_raw, inst2sec = parse_parts(xprt, chips)
    nets_raw, npins = parse_nets(xnet)
    bom, bom_rows = parse_bom(); bomtxt = parse_bom_txt()
    titles = page_titles()

    # self-check: record counts
    assert len(chips) == len(re.findall(r"^primitive ", rd(ALL / "pstchip.dat"), re.M))
    assert len(parts_raw) == xprt.count("\nPART_NAME\n"), "part count"
    assert sum(len(p["sections"]) for p in parts_raw.values()) == xprt.count("\nSECTION_NUMBER ")
    assert len(nets_raw) == xnet.count("\nNET_NAME\n") + xnet.startswith("NET_NAME\n")
    assert npins == xnet.count("NODE_NAME\t")

    parts = {}
    for ref, p in parts_raw.items():
        prim = p["part_name"]
        c = chips.get(prim)
        b = c["body"] if c else {}
        props = {k: v for k, v in p["props"].items() if k != "BOM_IGNORE"}
        props.update({"CLASS": b.get("CLASS"), "HEIGHT": b.get("HEIGHT"), "JEDEC_TYPE": b.get("JEDEC_TYPE"),
                      "chip_part_name": b.get("PART_NAME")})
        if ref in bom: props["bom"] = bom[ref]
        pages = sorted({s["page"] for s in p["sections"] if s["page"]})
        parts[ref] = {
            "value": b.get("VALUE"), "part_name": prim, "package": prim, "jedec_type": b.get("JEDEC_TYPE"),
            "agile_pn": b.get("PART_NUMBER"),
            "assy_opt": p["props"].get("BOM_IGNORE", "").strip() or None,
            "sheet_path": "MIMXRT1180-EVK(SCH_1)",
            "page": pages[0] if pages else None, "pages": pages,
            "page_title": titles.get(pages[0]) if pages else None,
            "sections": [{k: s[k] for k in ("n", "label", "page", "instance")} for s in p["sections"]],
            "properties": props}
    # nets + resolution
    nets, unresolved, secmis, namemis, seen = {}, [], 0, 0, {}
    dup = []
    for nname, nodes in nets_raw.items():
        lst = []
        for ref, pin, inst, pname in nodes:
            if (ref, pin) in seen:  # same pin repeated across gates of one net is legal; keep once
                dup.append([ref, pin, seen[(ref, pin)], nname]); continue
            lst.append([ref, pin])
            seen[(ref, pin)] = nname
            if ref not in parts: unresolved.append([nname, ref, pin, "unknown part"]); continue
            c = chips.get(parts[ref]["part_name"])
            if not c: unresolved.append([nname, ref, pin, "no chip def"]); continue
            hit = [x for x in c["pins"] if x["number"] == pin]
            if not hit: unresolved.append([nname, ref, pin, "pin not in chip"]); continue
            sec = inst2sec.get(inst, (None, None))[1]
            if not any(x["section"] == sec for x in hit): secmis += 1
            if not any(x["name"] == pname for x in hit): namemis += 1
        nets[nname] = lst
    # NC export artifact: nets named NC / NC_n / NCn are really single no-connect pins (verified vs PCB)
    nc_names = sorted(n for n in nets if re.match(r"^NC_?\d*$", n))
    no_connect_pins = [pin for n in nc_names for pin in nets.pop(n)]
    assert all(d[2] == d[3] for d in dup), "pin on two different nets"
    nmap = {n: kicad_safe(n) for n in nets if kicad_safe(n) != n}
    assert all(unescape(v) == k for k, v in nmap.items())
    assert len(set(nmap.values()) | (set(nets) - set(nmap))) == len(nets), "safe-name collision"

    # pages
    pg = defaultdict(set)
    for ref, p in parts.items():
        for n in p["pages"]: pg[n].add(ref)
    pages = [{"id": n, "orcad_id": "page%d" % n, "title": titles.get(n), "part_count": len(r), "refdes": sorted(r)}
             for n, r in sorted(pg.items())]
    # BOM cross-check (xlsx vs parts; .BOM vs xlsx)
    bom_only = sorted(set(bom) - set(parts)); part_only = sorted(set(parts) - set(bom))
    txt_diff = sorted(r for r in set(bomtxt) | set(bom) if (r in bomtxt) != (r in bom))
    pn_diff = sorted(r for r in set(bom) & set(parts) if (bom[r]["agile_pn"] or None) != (parts[r]["agile_pn"] or None))
    dnp_diff = sorted(r for r in set(bom) & set(parts) if bool(bom[r]["assy_opt"]) != bool(parts[r]["assy_opt"]))
    qty_bad = [d["A"] for d, refs in bom_rows if int(d["B"]) != len(refs)]
    assert not unresolved or all(len(u) == 4 for u in unresolved)
    stats = {"parts": len(parts), "sections": sum(len(p["sections"]) for p in parts.values()), "chips": len(chips),
             "nets": len(nets), "nc_net_names": nc_names, "no_connect_pins": len(no_connect_pins), "net_pins": npins, "pages": len(pages), "net_name_map": len(nmap),
             "unresolved": unresolved, "duplicate_pin_in_nets": dup, "net_pins_unique": sum(len(v) for v in nets.values()), "section_mismatch": secmis, "pinname_mismatch": namemis,
             "parts_without_net": sorted(r for r in parts if not any((r, x["number"]) in seen for x in chips[parts[r]["part_name"]]["pins"])),
             "dnp_parts": sorted(r for r, p in parts.items() if p["assy_opt"]),
             "bom_xlsx_refs": len(bom), "bom_refs_not_in_parts": bom_only, "parts_not_in_bom": part_only,
             "bom_txt_vs_xlsx_refdes_diff": txt_diff, "agile_pn_mismatch_bom_vs_netlist": pn_diff,
             "assy_opt_mismatch_bom_vs_netlist": dnp_diff, "bom_rows_qty_ne_refcount": qty_bad}
    assert stats["parts"] == 1739 and stats["nets"] + len(nc_names) == 1248 and nc_names == ["NC"] and len(no_connect_pins) == 123 and stats["chips"] == 219, stats["parts"]
    assert num("5.0000000000000001E-3") == "0.005" and num("75.0") == "75" and num("x") == "x"
    assert not [r for r, b in bom.items() for k, v in b.items() if re.search(r"\d[eE]-?\d", v) and re.fullmatch(r"[-\d.eE+]+", v)], "float-text left in BOM"
    assert stats["net_pins_unique"] + len(no_connect_pins) + len(dup) == npins
    assert not unresolved, "unresolved net pins: %d" % len(unresolved)  # relax by listing in stats if ever expected
    design = {"parts": parts, "chips": chips, "nets": nets, "no_connect_pins": no_connect_pins, "net_name_map": nmap,
              "net_name_map_rule": "reversible URL-style escape: chars in [whitespace {} / \\ \" ' % ;] and a leading '~' become %HH (hex of ASCII code); unescape = replace %HH. Applied only to names that need it.",
              "pages": pages, "page_titles": {str(k): v for k, v in sorted(titles.items())}, "stats": stats}
    out = ROOT / "data" / "design.json"
    out.write_text(json.dumps(design, indent=1, sort_keys=False))
    print(json.dumps({k: v for k, v in stats.items() if not isinstance(v, list)}, indent=1))
    for k, v in stats.items():
        if isinstance(v, list): print(k, len(v), v[:12])

if __name__ == "__main__":
    main()
