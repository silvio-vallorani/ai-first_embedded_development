"""A8: write the by-design ERC waivers as ERC exclusions into MIMXRT1180-EVK.kicad_pro.

Run from MIMXRT1180-EVK/:  python3 -I tools/a8_erc_exclusions.py
Only `erc.erc_exclusions` of the .kicad_pro is written (delegated to A8 by the coordinator, fix loop 1).

KiCad 10 stores each exclusion as [serialized marker, comment]. Marker format (found empirically with
kicad-cli 10.0.8 against the format string "%s|%d|%d|%s|%s|%s|%s|%s" in _eeschema.kiface):
  <type>|<x IU>|<y IU>|<main item uuid>|<aux item uuid or nil uuid>|<sheet path>|<main path>|<aux path>
  IU = 100 nm (mm * 10000); position = main item position; paths = /<root uuid>/<sheet symbol uuid>.
  single-item violations (isolated_pin_label): main/aux paths empty.
  two-item violations (pin_to_pin): sheet, main and aux paths all set.
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a8_verify as V  # noqa: E402  (waiver table and triage live there)

ROOT = Path.cwd()
PRO = ROOT / f"{V.PRJ}.kicad_pro"
NIL = "00000000-0000-0000-0000-000000000000"


def erc(project_dir, out):
    subprocess.run(["kicad-cli", "sch", "erc", "--format", "json", "--severity-all", "--severity-exclusions",
                    "-o", str(out), f"{V.PRJ}.kicad_sch"], cwd=project_dir, capture_output=True, check=False)
    return json.load(open(out))


def uuid_paths():
    """item uuid -> /root/sheetsym path, by scanning the sheet files."""
    root = (ROOT / f"{V.PRJ}.kicad_sch").read_text()
    root_uuid = re.search(r'\(uuid "([^"]+)"\)', root).group(1)
    sheets = re.findall(r'\(sheet\b.*?\(uuid "([^"]+)"\).*?\(property "Sheetfile" "([^"]+)"', root, re.S)
    where = {}
    for su, f in sheets:
        for u in re.findall(r'\(uuid "([^"]+)"\)', (ROOT / f).read_text()):
            where[u] = f"/{root_uuid}/{su}"
    return where


def serialize(v, where):
    it = v["items"]
    x, y = (round(it[0]["pos"][k] * 10000) for k in ("x", "y"))
    p0 = where[it[0]["uuid"]]
    if len(it) == 1:
        return f"{v['type']}|{x}|{y}|{it[0]['uuid']}|{NIL}|{p0}||"
    return f"{v['type']}|{x}|{y}|{it[0]['uuid']}|{it[1]['uuid']}|{p0}|{p0}|{where[it[1]['uuid']]}"


def main():
    design = V.load("data/design.json")
    pro = json.loads(PRO.read_text())
    # fresh ERC without exclusions, in a scratch copy (symlinks + clean .kicad_pro)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for f in (f"{V.PRJ}.kicad_sch", f"{V.PRJ}.kicad_sym", f"{V.PRJ}.pretty", "sheets", "sym-lib-table", "fp-lib-table"):
            (td / f).symlink_to(ROOT / f)
        clean = json.loads(PRO.read_text())
        clean.setdefault("erc", {})["erc_exclusions"] = []
        (td / PRO.name).write_text(json.dumps(clean, indent=2) + "\n")
        raw = erc(td, td / "erc.json")
        net_xml = td / "net.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", str(net_xml), f"{V.PRJ}.kicad_sch"],
                       cwd=td, capture_output=True, check=True)
        _, nets = V.parse_netlist(net_xml)
    rows = V.triage_erc(raw, nets, design)
    viols = [v for s in raw["sheets"] for v in s["violations"]]
    assert len(rows) == len(viols)
    where = uuid_paths()
    excl = sorted([serialize(v, where), r["reason"]] for v, r in zip(viols, rows) if r["decision"] == "waive")
    pro.setdefault("erc", {})["erc_exclusions"] = excl
    PRO.write_text(json.dumps(pro, indent=2) + "\n")
    # verify on the real project: every waived violation is excluded, nothing else is
    out = erc(ROOT, Path(tempfile.gettempdir()) / "a8_erc_excl_check.json")
    got = [v for s in out["sheets"] for v in s["violations"]]
    n_ex = sum(bool(v.get("excluded")) for v in got)
    open_ = [v for v in got if not v.get("excluded")]
    print(f"exclusions written {len(excl)}; ERC now: {n_ex} excluded, {len(open_)} not excluded")
    assert n_ex == len(excl), "an exclusion did not match its violation"
    assert all(r["decision"] != "waive" for r in V.triage_erc({"sheets": [{"path": "", "violations": open_}]}, nets, design)), "waiver not applied"


if __name__ == "__main__":
    main()
