#!/usr/bin/env python3
"""A5 driver: build + verify sheets 1-10. Usage: python3 -I tools/a5_build.py [build|verify|all]
verify groups: 05+06+07 together (U6 units A-K), every other sheet alone, plus a combined run of all A5 sheets."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sch_gen as g

A5 = [s['name'] for s in g.data()['plan']['sheets'] if s['builder'] == 'A5']
GROUPS = [[n] for n in A5 if not n[:2] in ('05', '06', '07')] + [[n for n in A5 if n[:2] in ('05', '06', '07')]]
GROUPS = [x for x in GROUPS if x]


def main(mode):
    if mode in ('build', 'all'):
        for n in A5:
            print('built', g.build_sheet(n))
    if mode in ('verify', 'all'):
        res = {}
        for grp in GROUPS + [A5]:
            key = '+'.join(x[:2] for x in grp) if len(grp) > 1 else grp[0]
            if len(grp) == len(A5):
                key = 'ALL_A5'
            t = time.time()
            r = g.verify(grp, '/tmp/a5_verify/' + key)
            res[key] = dict(mismatches=r['problems'], erc={'%s/%s' % k: v for k, v in sorted(r['erc'].items())}, pins=r['placed_pins'])
            print(key, 'pins', r['placed_pins'], 'mismatches', len(r['problems']), res[key]['erc'], '%.0fs' % (time.time() - t), flush=True)
            for p in r['problems'][:10]:
                print('   ', p)
        json.dump(res, open('/tmp/a5_verify/summary.json', 'w'), indent=1)
        assert all(not v['mismatches'] for v in res.values()), 'connectivity mismatch'


if __name__ == '__main__':
    os.makedirs('/tmp/a5_verify', exist_ok=True)
    main(sys.argv[1] if len(sys.argv) > 1 else 'all')
