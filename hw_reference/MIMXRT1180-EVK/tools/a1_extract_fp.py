#!/usr/bin/env python3
"""Extract unique footprints from the imported board into MIMXRT1180-EVK.pretty, name them (JEDEC_TYPE from the
source netlist via tools/a1_fpmap.json), set lib_id MIMXRT1180-EVK:<name> on every board footprint, save board.
Run with the kicad venv python. Unique = identical geometry (pads/graphics, ignoring uuids, ref/value, nets)."""
import pcbnew, os, re, json, hashlib, shutil, tempfile, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
PCB = os.path.join(ROOT, "MIMXRT1180-EVK.kicad_pcb"); LIB = os.path.join(ROOT, "MIMXRT1180-EVK.pretty")
NICK = "MIMXRT1180-EVK"
fpmap = json.load(open(os.path.join(HERE, "a1_fpmap.json")))
board = pcbnew.LoadBoard(PCB)
io = pcbnew.PCB_IO_KICAD_SEXPR()
tmp = tempfile.mkdtemp(suffix=".pretty")

def children(s):
    """top-level child s-exprs of the outermost list"""
    out, depth, start, instr = [], 0, None, False
    for i, ch in enumerate(s):
        if instr:
            if ch == '"' and s[i-1] != "\\": instr = False
            continue
        if ch == '"': instr = True
        elif ch == "(":
            depth += 1
            if depth == 2: start = i
        elif ch == ")":
            if depth == 2: out.append(s[start:i+1])
            depth -= 1
    return out

def normalized(fp):
    c = pcbnew.FOOTPRINT(fp)               # copy
    if c.IsFlipped(): c.Flip(c.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    c.SetOrientationDegrees(0); c.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p in c.Pads():
        p.SetNetCode(0)
        sz = p.GetSize()   # zero-size pads make FootprintSave throw (uncatchable); pin to 1um like the loader does
        if sz.x <= 0 or sz.y <= 0: p.SetSize(pcbnew.VECTOR2I(max(sz.x, 1000), max(sz.y, 1000)))
    c.SetReference("REF**"); c.SetValue("")
    c.SetFPID(pcbnew.LIB_ID("", "tmp"))
    return c

def save_text(c, d, name):
    c.SetFPID(pcbnew.LIB_ID("", name)); c.SetValue(name)
    io.FootprintSave(d, c)
    return open(os.path.join(d, name + ".kicad_mod")).read()

def signature(text):
    keep = [k for k in children(text) if not re.match(r"\((property|uuid|at|layer|tstamp|generator|version|embedded|attr|descr|tags|footprint)", k) or k.startswith("(attr")]
    # footprint keepout zones and User.N layers differ between top/bottom instances only through import quirks
    keep = [k for k in keep if not k.startswith(("(zone", "(fp_text"))]
    keep = [re.sub(r'\(uuid "[^"]*"\)', "", k) for k in keep]
    keep = [re.sub(r'"User\.\d+"', '"User.x"', k) for k in keep]
    return hashlib.sha1("\n".join(keep).encode()).hexdigest()

groups = collections.OrderedDict()   # sig -> {"fp": clone, "refs": []}
fps = list(board.GetFootprints())
for i in sorted(range(len(fps)), key=lambda i: fps[i].IsFlipped()):   # front-side instances become the representative
    fp = fps[i]; c = normalized(fp)
    sig = signature(save_text(c, tmp, "tmp"))
    g = groups.setdefault(sig, {"fp": c, "refs": []})
    g["refs"].append(fp.GetReference()); g.setdefault("idx", []).append(i)

def safe(n): return re.sub(r"[^A-Za-z0-9._+\-]", "_", n)
used, names, renames = {}, {}, []
for sig, g in sorted(groups.items(), key=lambda kv: -len(kv[1]["refs"])):
    cnt = collections.Counter(fpmap[r]["jedec"] for r in g["refs"] if r in fpmap and fpmap[r]["jedec"])
    if cnt:
        base = safe(cnt.most_common(1)[0][0])
        if len(cnt) > 1: renames.append({"sig": sig[:8], "note": "mixed jedec", "jedec": dict(cnt)})
    else:
        base = "BOARDONLY_" + sig[:8]
    n, k = base, 1
    while n.lower() in used:
        k += 1; n = f"{base}_{k}"
    if n != base and cnt: renames.append({"name": n, "note": "geometry differs from same-JEDEC footprint", "base": base})
    used[n.lower()] = sig; names[sig] = n

shutil.rmtree(LIB, ignore_errors=True); os.makedirs(LIB)
for sig, g in groups.items():
    save_text(g["fp"], LIB, names[sig])
by_idx = {i: names[sig] for sig, g in groups.items() for i in g["idx"]}
assign = {}   # refdes -> name (refdes are not unique on board: logos/fiducials; those map to a list)
for i, fp in enumerate(board.GetFootprints()):
    r = fp.GetReference(); assign.setdefault(r, []).append(by_idx[i])
for i, fp in enumerate(board.GetFootprints()):
    n = by_idx[i]
    fp.SetFPID(pcbnew.LIB_ID(NICK, n))
    v = fpmap.get(fp.GetReference(), {}).get("value")
    if v: fp.SetValue(v)
pcbnew.SaveBoard(PCB, board)
json.dump({"assign": assign, "unique": len(groups), "notes": renames}, open(os.path.join(HERE, "a1_fp_assign.json"), "w"), indent=0, sort_keys=True)
shutil.rmtree(tmp)
# self-check
nfiles = len([f for f in os.listdir(LIB) if f.endswith(".kicad_mod")])
assert nfiles == len(groups) == len(set(names.values())), (nfiles, len(groups))
assert len(by_idx) == len(board.GetFootprints()) == sum(len(v) for v in assign.values())
print('duplicate refdes:', {k: len(v) for k, v in assign.items() if len(v) > 1})
print("footprints", len(assign), "unique", len(groups), "notes", len(renames))
