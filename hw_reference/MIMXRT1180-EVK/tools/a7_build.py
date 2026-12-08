"""A7 driver: build+verify+render all A7 sheets. Run from MIMXRT1180-EVK/: python3 -I tools/a7_build.py [scratch_dir]"""
import json, os, subprocess, sys
SCR = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-1000/s/174760661927/scratchpad/a7'
plan = json.load(open('data/sheet_plan.json'))['sheets']
mine = [s for s in plan if s['builder'] == 'A7']
assert len(mine) == 11, len(mine)
rows = []
for s in mine:
    n = s['name']
    wd = f'{SCR}/v{n[:2]}'
    env = dict(os.environ, SCH_VERIFY_DIR=wd)
    b = subprocess.run(['python3', '-I', 'tools/sch_gen.py', 'build', n], capture_output=True, text=True, env=env)
    v = subprocess.run(['python3', '-I', 'tools/sch_gen.py', 'verify', n], capture_output=True, text=True, env=env)
    out = v.stdout + v.stderr
    erc = next((l for l in out.splitlines() if l.startswith('ERC')), '')
    mm = next((l for l in out.splitlines() if l.startswith('connectivity')), out[-300:])
    pdf = f'{SCR}/{n}.pdf'
    subprocess.run(['kicad-cli', 'sch', 'export', 'pdf', '-o', pdf, s['file']], capture_output=True)
    rows.append((n, s['part_count'], b.returncode == 0 and v.returncode == 0, mm, erc))
    print(n, s['part_count'], 'OK' if rows[-1][2] else 'FAIL', mm, erc, flush=True)
assert all(r[2] for r in rows), 'failures'
