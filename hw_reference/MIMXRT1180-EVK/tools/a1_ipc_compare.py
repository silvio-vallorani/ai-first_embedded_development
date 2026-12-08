#!/usr/bin/env python3 -I
"""Compare IPCD356.txt pin-sets per net with data/pcb_nets.json. Writes reports/ipc356_compare.json."""
import json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(HERE, "..")
IPC = os.path.join(R, "..", "MIMXRT1180-EVK-DESIGNFILE-RevC4", "Gerber", "GRB-50577", "IPCD356.txt")
ipc = collections.defaultdict(set); skipped = collections.Counter()
for ln in open(IPC, errors="replace"):
    if ln[:3] not in ("317", "327", "017"): continue
    net, ref, pin = ln[3:17].strip(), ln[20:26].strip(), ln[26:31].strip().lstrip("-").strip()
    if not ref or ref == "VIA" or not pin: skipped[ln[:3] + ("-via/blank")] += 1; continue
    ipc[net].add((ref, pin))
pcb = {n: {tuple(p) for p in v} for n, v in json.load(open(os.path.join(R, "data", "pcb_nets.json")))["nets"].items()}
ipc_pins = {p for s in ipc.values() for p in s}; pcb_pins = {p for s in pcb.values() for p in s}
# pin -> net maps
ipc_of = {p: n for n, s in ipc.items() for p in s}; pcb_of = {p: n for n, s in pcb.items() for p in s}
# partition comparison: group by pcb net; each pcb net's pins should map to a single ipc net with same pin set
ipc_sets = {frozenset(s) for s in ipc.values()}; pcb_sets = {frozenset(s) for s in pcb.values()}
same = ipc_sets & pcb_sets
only_ipc = ipc_sets - pcb_sets; only_pcb = pcb_sets - ipc_sets
name_trunc_ok = sum(1 for n, s in pcb.items() if frozenset(s) in ipc_sets and ipc_of[next(iter(s))] == n[:14])
res = {"ipc_nets": len(ipc), "pcb_nets": len(pcb), "ipc_pins": len(ipc_pins), "pcb_pins": len(pcb_pins),
       "identical_pinsets": len(same), "pinsets_only_in_ipc": len(only_ipc), "pinsets_only_in_pcb": len(only_pcb),
       "pins_only_in_ipc": sorted(map(list, ipc_pins - pcb_pins))[:200], "n_pins_only_in_ipc": len(ipc_pins - pcb_pins),
       "pins_only_in_pcb": sorted(map(list, pcb_pins - ipc_pins))[:200], "n_pins_only_in_pcb": len(pcb_pins - ipc_pins),
       "pins_in_different_net": [[list(p), ipc_of[p], pcb_of[p]] for p in sorted(ipc_pins & pcb_pins) if frozenset(ipc[ipc_of[p]]) != frozenset(pcb[pcb_of[p]])][:200],
       "names_match_after_14char_truncation": name_trunc_ok, "skipped_records": dict(skipped),
       "sample_only_ipc": [[ipc_of[next(iter(s))], sorted(s)[:6]] for s in list(only_ipc)[:10]],
       "sample_only_pcb": [[pcb_of[next(iter(s))], sorted(s)[:6]] for s in list(only_pcb)[:10]]}
json.dump(res, open(os.path.join(R, "reports", "ipc356_compare.json"), "w"), indent=1, default=list)
assert res["identical_pinsets"] + res["pinsets_only_in_pcb"] == len(pcb_sets)
print(json.dumps({k: v for k, v in res.items() if not k.startswith(("pins_", "sample"))}, indent=1))
# the only expected difference: IPC lumps unconnected pins into "N/C"; KiCad import gives each its own single-pin net
assert len(only_ipc) == 1 and next(iter(ipc["N/C"])) in ipc_pins
assert all(len(s) == 1 for s in only_pcb) and set().union(*only_pcb) == ipc["N/C"], "unexplained net differences"
print("only difference: N/C (%d pins) split into %d single-pin nets" % (len(ipc["N/C"]), len(only_pcb)))
