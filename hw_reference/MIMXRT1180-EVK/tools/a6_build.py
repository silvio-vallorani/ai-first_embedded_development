"""A6 driver: build+verify all builder-A6 sheets, render PDFs, write scratch summary.
Run from MIMXRT1180-EVK/: python3 -I tools/a6_build.py [scratch_dir]"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sch_gen

SCR = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-1000/s/174760661927/scratchpad/a6'
plan = json.load(open(os.path.join(sch_gen.ROOT, 'data/sheet_plan.json')))
names = [s['name'] for s in plan['sheets'] if s.get('builder') == 'A6']
assert len(names) == 10, names
summary = {}
for n in names:
    f = sch_gen.build_sheet(n)
    r = sch_gen.verify([n], os.path.join(SCR, n))
    pdf = os.path.join(SCR, n + '.pdf')
    subprocess.run(['kicad-cli', 'sch', 'export', 'pdf', '-o', pdf, f], capture_output=True)
    summary[n] = dict(pins=r['placed_pins'], nets=r['exp_nets'], mismatches=len(r['problems']),
                      problems=r['problems'][:10], erc={'%s/%s' % k: v for k, v in r['erc'].items()}, pdf=pdf)
    print(n, summary[n]['pins'], 'mismatch', summary[n]['mismatches'], summary[n]['erc'], flush=True)
json.dump(summary, open(os.path.join(SCR, 'summary.json'), 'w'), indent=1)
assert all(v['mismatches'] == 0 for v in summary.values()), 'connectivity mismatches'
