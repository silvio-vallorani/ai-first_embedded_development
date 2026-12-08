#!/usr/bin/env python3
"""A4: build MIMXRT1180-EVK.kicad_sym + data/symbol_map.json + reports/symbols_report.md.
Run: python3 -I tools/a4_build_symbols.py  (from anywhere)."""
import json, re, math, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(f'{ROOT}/data/design.json'))
FP = json.load(open(f'{ROOT}/data/pcb_nets.json'))['footprints']
chips, parts = D['chips'], D['parts']
G = 2.54
FONT = '(effects (font (size 1.27 1.27)))'
FONTH = '(effects (font (size 1.27 1.27)) (hide yes))'

def q(s): return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'
def nat(s): return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]
def f(x): return ('%.4f' % x).rstrip('0').rstrip('.') if x else '0'

# A4-1/A4-2: pin type overrides, (primitive prefix, pin number) -> pstchip-style type.
# POWER_OUT -> power_out (regulator/LDO/charge-pump outputs feeding supply nets).
# U4 (LM1117) pin 4 TAB_VOUT stays power_in: it is on the same net as pin 2, two power_out pins on one net would be an ERC error.
OVERRIDES = {
    ('LM1117_FXD', '2'): ('POWER_OUT', 'LM1117 VOUT (U4)'),
    ('RTL8211FD-40P', '30'): ('POWER_OUT', 'RTL8211FDI REG_OUT/LDO_OUT (U27,U29,U34)'),
    ('WM8962_BGA_49P', 'A6'): ('POWER_OUT', 'WM8962 CPVOUTP charge-pump output (U369)'),
    ('WM8962_BGA_49P', 'A7'): ('POWER_OUT', 'WM8962 CPVOUTN charge-pump output (U369)'),
    ('WM8962_BGA_49P', 'C5'): ('POWER_OUT', 'WM8962 VMIDC mid-rail reference output (U369)'),
    ('UM1750S-00', '5'): ('POWER_OUT', 'UM1750S OUT LDO output (U3 VLDO_3V3, U5 NVCC_SD)'),
    ('S0T89_3P', '3'): ('POWER_OUT', 'SOT89 regulator VOUT (U62, P3V3_SDA)'),
    ('FT232RQ', '1'): ('POWER', 'FT232RQ VCCIO is a supply input (U72)'),
}
applied = []

def conv(name):
    """A4-3: OrCAD `X\\` overbar runs -> KiCad ~{X...}"""
    out, i, run = '', 0, ''
    while i < len(name):
        if i + 1 < len(name) and name[i + 1] == '\\':
            run += name[i]; i += 2; continue
        if run: out += '~{' + run + '}'; run = ''
        out += name[i]; i += 1
    if run: out += '~{' + run + '}'
    assert '\\' not in out, name
    return out

ETYPE = {'POWER_OUT': 'power_out', 'INPUT': 'input', 'OUTPUT': 'output', 'BIDIRECTIONAL': 'bidirectional',
         'INPUT_OUTPUT': 'bidirectional', 'POWER': 'power_in', 'UNSPEC': 'passive'}

def symname(prim):
    return re.sub(r'[^A-Za-z0-9_.+-]', '_', prim)

# ---- users of each chip
users = collections.defaultdict(list)
for r, p in parts.items(): users[p['part_name']].append(r)
def prefix(r): return re.match(r'[A-Za-z]+', r).group()

def pin_s(ptype, x, y, ang, length, name, num, hide_name=False):
    return (f'\t\t\t(pin {ETYPE[ptype]} line (at {f(x)} {f(y)} {ang}) (length {f(length)})\n'
            f'\t\t\t\t(name {q(name)} {FONT})\n\t\t\t\t(number {q(num)} {FONT})\n\t\t\t)')

def two_pin(prim, pins, pre):
    """compact body for 2-pin R/C/L/FB/D: returns (graphics, pin strings, hide_names)"""
    p1, p2 = sorted(pins, key=lambda p: nat(p['number']))
    kind = 'R'
    if pre == 'C': kind = 'C'
    elif pre == 'D' or pre == 'LED':
        kind = 'D'
        # anode on top
        names = [p['name'].upper() for p in (p1, p2)]
        if names[1].startswith('A') and not names[0].startswith('A'): p1, p2 = p2, p1
        elif names[0].startswith('C') and names[1].startswith('A'): p1, p2 = p2, p1
    w = 'stroke (width 0.254) (type default)'
    if kind == 'R':
        g = f'(rectangle (start -1.016 -2.54) (end 1.016 2.54) ({w}) (fill (type none)))'; L = 1.27
    elif kind == 'C':
        g = (f'(polyline (pts (xy -2.032 0.635) (xy 2.032 0.635)) ({w}) (fill (type none)))\n\t\t\t'
             f'(polyline (pts (xy -2.032 -0.635) (xy 2.032 -0.635)) ({w}) (fill (type none)))'); L = 3.175
    else:
        g = (f'(polyline (pts (xy -1.27 1.27) (xy 1.27 1.27) (xy 0 -1.27) (xy -1.27 1.27)) ({w}) (fill (type outline)))\n\t\t\t'
             f'(polyline (pts (xy -1.27 -1.27) (xy 1.27 -1.27)) ({w}) (fill (type none)))'); L = 2.54
    ps = [pin_s(p1['type'], 0, 3.81, 270, L, p1['name'], p1['number']),
          pin_s(p2['type'], 0, -3.81, 90, L, p2['name'], p2['number'])]
    return g, ps

def box_unit(pins):
    """generic IC body for one unit. returns (rect_graphics, pin strings)"""
    fixedL = [p for p in pins if p['type'] == 'INPUT']
    fixedR = [p for p in pins if p['type'] in ('OUTPUT', 'POWER_OUT')]
    flex = [p for p in pins if p['type'] in ('BIDIRECTIONAL', 'INPUT_OUTPUT', 'UNSPEC')]
    pw = [p for p in pins if p['type'] == 'POWER']
    isg = lambda p: bool(re.search(r'GND|VSS|AGND|DGND', p['name'].upper()))
    gnd = sorted([p for p in pw if isg(p)], key=lambda p: (nat(p['name']), nat(p['number'])))
    sup = sorted([p for p in pw if not isg(p)], key=lambda p: (nat(p['name']), nat(p['number'])))
    top, bot = [], []
    L, R = sorted(fixedL, key=lambda p: (nat(p['name']), nat(p['number']))), \
           sorted(fixedR, key=lambda p: (nat(p['name']), nat(p['number'])))
    flex.sort(key=lambda p: (nat(p['name']), nat(p['number'])) if len(chips_cur['pins']) > 40 else nat(p['number']))
    Lp, Rp = [], []  # overflow power appended after
    if len(sup) <= 12: top = sup
    else: Lp = sup
    if len(gnd) <= 12: bot = gnd
    else: Rp = gnd
    # balance flex
    nl, nr = len(L) + len(Lp), len(R) + len(Rp)
    tgt = (nl + nr + len(flex) + 1) // 2
    k = max(0, min(len(flex), tgt - nl))
    left = L + flex[:k] + Lp
    right = R + flex[k:] + Rp
    CH = 1.27
    nlen = lambda ps: max([len(re.sub(r'~\{|\}', '', p['name'])) for p in ps] or [0]) * CH
    xt = math.ceil(nlen(top) / G) if top else 0
    xb = math.ceil(nlen(bot) / G) if bot else 0
    rows = max(len(left), len(right), 1)
    H = G * (rows + 1 + xt + xb)
    wmin = nlen(left) + nlen(right) + 2 * 1.016 + G if left and right else nlen(left) + nlen(right) + 2.0
    cols = max(len(top), len(bot))
    W = G * max(math.ceil(wmin / G), cols + 1, 2)
    hh, hw = H / 2, W / 2
    ps = []
    y0 = hh - G * (1 + xt)
    for i, p in enumerate(left): ps.append(pin_s(p['type'], -hw - G, y0 - G * i, 0, G, p['name'], p['number']))
    for i, p in enumerate(right): ps.append(pin_s(p['type'], hw + G, y0 - G * i, 180, G, p['name'], p['number']))
    for i, p in enumerate(top): ps.append(pin_s(p['type'], -hw + G * (1 + i), hh + G, 270, G, p['name'], p['number']))
    for i, p in enumerate(bot): ps.append(pin_s(p['type'], -hw + G * (1 + i), -hh - G, 90, G, p['name'], p['number']))
    g = f'(rectangle (start {f(-hw)} {f(hh)}) (end {f(hw)} {f(-hh)}) (stroke (width 0.254) (type default)) (fill (type background)))'
    assert len(ps) == len(pins)
    return g, ps, (H, W)

PASSIVE = {'R', 'C', 'L', 'FB', 'D', 'LED'}
def common(prim, key):
    vals = {json.dumps(parts[r]['properties']['bom'].get(key, '')) for r in users[prim]}
    return json.loads(vals.pop()) if len(vals) == 1 else ''

def prop(name, val, y, hide=True):
    return (f'\t\t(property {q(name)} {q(val)} (at 0 {f(y)} 0) (show_name no) (do_not_autoplace no)'
            f'{" (hide yes)" if hide else ""} {FONT})')

# section labels per chip
seclabel = {}
for r, p in parts.items():
    for s in p['sections']: seclabel.setdefault((p['part_name'], s['n']), s['label'])

out = ['(kicad_symbol_lib', '\t(version 20251024)', '\t(generator "kicad_symbol_editor")', '\t(generator_version "10.0")']
names, size = {}, {}
renamed = []
for prim, ch in chips.items():
    sn = symname(prim); assert sn not in names.values(); names[prim] = sn
    chips_cur = ch
    for p_ in ch['pins']:
        for (pp, pn), (nt, why) in OVERRIDES.items():
            if prim.startswith(pp) and p_['number'] == pn:
                applied.append((prim, p_['number'], p_['name'], p_['type'], nt, why)); p_['type'] = nt
        nn = conv(p_['name'])
        if nn != p_['name']: renamed.append((prim, p_['number'], p_['name'], nn))
        p_['name'] = nn
    pre = collections.Counter(prefix(r) for r in users[prim]).most_common(1)[0][0]
    val = ch['body'].get('VALUE', '')
    nsec = ch['sections']
    two = ch['pin_count'] == 2 and nsec == 1 and pre in PASSIVE
    hdr = [f'\t(symbol {q(sn)}']
    if two: hdr += ['\t\t(pin_numbers (hide no))', '\t\t(pin_names (offset 0) (hide yes))']
    else: hdr += ['\t\t(pin_names (offset 1.016))']
    hdr += ['\t\t(exclude_from_sim no)', '\t\t(in_bom yes)', '\t\t(on_board yes)', '\t\t(in_pos_files yes)',
            '\t\t(duplicate_pin_numbers_are_jumpers no)']
    body = []
    if two:
        g, ps = two_pin(prim, ch['pins'], pre)
        body += [f'\t\t(symbol {q(sn + "_0_1")}\n\t\t\t{g}\n\t\t)', f'\t\t(symbol {q(sn + "_1_1")}\n' + '\n'.join(ps) + '\n\t\t)']
        ref_at, val_at = (2.54, 0, 90), (-2.54, 0, 90)
        size[prim] = 'two-pin'
    else:
        hmax = 0; units = []
        for u in range(1, nsec + 1):
            up = [p for p in ch['pins'] if p['section'] == u]
            g, ps, (H, W) = box_unit(up)
            hmax = max(hmax, H)
            lab = seclabel.get((prim, u), '')
            un = f' (unit_name {q(lab)})' if nsec > 1 and lab else ''
            units.append(f'\t\t(symbol {q(f"{sn}_{u}_1")}{un}\n\t\t\t{g}\n' + '\n'.join(ps) + '\n\t\t)')
            size[(prim, u)] = (H, W)
        body += units
        ref_at, val_at = None, None
    # properties
    desc = common(prim, 'description')
    props = []
    if two:
        props += [f'\t\t(property "Reference" {q(pre)} (at 2.54 0 90) (show_name no) (do_not_autoplace no) {FONT})',
                  f'\t\t(property "Value" {q(val)} (at -2.54 0 90) (show_name no) (do_not_autoplace no) {FONT})']
    else:
        # place above first unit's body
        props += [f'\t\t(property "Reference" {q(pre)} (at 0 {f(hmax/2+G+1.27)} 0) (show_name no) (do_not_autoplace no) {FONT})',
                  f'\t\t(property "Value" {q(val)} (at 0 {f(-hmax/2-G-1.27)} 0) (show_name no) (do_not_autoplace no) {FONT})']
    props += [prop('Footprint', '', 0), prop('Datasheet', '', 0), prop('Description', desc, 0)]
    for k, key in (('MPN', 'mfg_pn'), ('Manufacturer', 'mfg')):
        props.append(prop(k, common(prim, key), 0))
    ap = {parts[r]['agile_pn'] for r in users[prim]}
    props.append(prop('AgilePN', ap.pop() if len(ap) == 1 else '', 0))
    out += hdr + props + body + ['\t)']
out.append(')')
open(f'{ROOT}/MIMXRT1180-EVK.kicad_sym', 'w').write('\n'.join(out) + '\n')
txt0_pins = '\n'.join(out).count('(pin ')

# canonicalise with KiCad's own writer (also proves kicad-cli can read the file)
import subprocess
_r = subprocess.run(['kicad-cli', 'sym', 'upgrade', '--force', f'{ROOT}/MIMXRT1180-EVK.kicad_sym'], capture_output=True, text=True)
assert _r.returncode == 0, _r.stderr
_t = open(f'{ROOT}/MIMXRT1180-EVK.kicad_sym').read()
assert _t.count('(pin ') == txt0_pins, 'pin count changed after kicad-cli upgrade'

# ---- footprint pads
pads = {}
for fn in os.listdir(f'{ROOT}/MIMXRT1180-EVK.pretty'):
    if fn.endswith('.kicad_mod'):
        pads[fn[:-10]] = set(re.findall(r'\(pad "([^"]*)"', open(f'{ROOT}/MIMXRT1180-EVK.pretty/{fn}').read()))

# ---- symbol_map
smap = {}
pin_missing, pad_missing = [], collections.defaultdict(set)
chip_pins = {pr: {p['number'] for p in ch['pins']} for pr, ch in chips.items()}
for r, p in parts.items():
    prim = p['part_name']; fpid = FP[r]['fpid'].split(':')[-1]
    assert fpid in pads, (r, fpid)
    b = p['properties']['bom']
    smap[r] = {'lib_id': f'MIMXRT1180-EVK:{names[prim]}', 'primitive': prim, 'footprint': f'MIMXRT1180-EVK:{fpid}',
               'units': [{'unit_number': s['n'], 'section_label': s['label'], 'page': s['page']} for s in p['sections']],
               'value': p['value'], 'dnp': p['assy_opt'] is not None,
               'fields': {'MPN': b.get('mfg_pn', ''), 'Manufacturer': b.get('mfg', ''), 'AgilePN': p['agile_pn'],
                          'Description': b.get('description', '')}}
    miss = chip_pins[prim] - pads[fpid]
    if miss: pad_missing[(prim, fpid)].update(miss)
    assert [s['n'] for s in p['sections']] == list(range(1, chips[prim]['sections'] + 1)), r
json.dump(smap, open(f'{ROOT}/data/symbol_map.json', 'w'), indent=1)

# ---- self-check
assert set(smap) == set(parts) and len(smap) == 1739
for net, pl in D['nets'].items():
    for r, pn in pl: assert pn in chip_pins[parts[r]['part_name']], (net, r, pn)
for r, pn in D['no_connect_pins']: assert pn in chip_pins[parts[r]['part_name']], (r, pn)
ps_in_lib = set(re.findall(r'\n\t\(symbol "([^"]+)"', '\n'.join(out)))
assert ps_in_lib == set(names.values()) and len(names) == 219
# pin count per symbol in output equals chip pins
txt = '\n'.join(out)
assert txt.count('\t\t\t(pin ') == sum(len(c['pins']) for c in chips.values())

assert len(applied) == 8, applied
assert {a[2] for a in applied}, 'no overrides applied'
assert all('\\' not in n for ch in chips.values() for n in [x['name'] for x in ch['pins']])
# ---- report
multi = {pr: ch['sections'] for pr, ch in chips.items() if ch['sections'] > 1}
rep = ['# A4 symbols report', '',
       'Script: `tools/a4_build_symbols.py` (`python3 -I`). Outputs: `MIMXRT1180-EVK.kicad_sym`, `data/symbol_map.json`. Asserts run on every execution.', '',
       '## Counts', f'- symbols: {len(names)} (one per pstchip primitive); refdes mapped: {len(smap)}; DNP: {sum(v["dnp"] for v in smap.values())}',
       f'- pins written: {sum(len(c["pins"]) for c in chips.values())}; two-pin compact bodies (R/C/L/FB/D/LED): {sum(1 for v in size.values() if v=="two-pin")}',
       '- footprints: all 1739 `fpid` exist in `MIMXRT1180-EVK.pretty`; per-refdes footprint is in `symbol_map.json` (library Footprint field empty).', '',
       '## Multi-unit', ]
for pr, n in multi.items():
    rep.append(f'- `{names[pr]}`: {n} units, unit N = pstchip section N = OrCAD section letter ' + ','.join(seclabel.get((pr, i), '?') for i in range(1, n+1)) + f' (refdes: {", ".join(users[pr])}). Units also carry `unit_name`.')
rep += ['', '## Shared-pin decision',
        '74LVC07 pins 14 (3V3) and 7 (GND) are listed by every section in pstchip. They are written in every unit at the same relative position (top / bottom). '
        'KiCad treats equal pin numbers across units as the same pin, so the netlist has one pin 14 / 7. Sheet builders: place the label/power symbol on that pin in any unit (all six is fine). '
        'No other chip has a pin number in more than one section; no duplicate number inside one unit.', '',
        '## Pin electrical types / layout',
        'INPUT->input, OUTPUT->output, BIDIRECTIONAL/INPUT_OUTPUT->bidirectional, POWER->power_in, UNSPEC->passive. Inputs left, outputs right; bidirectional/unspec pins balance between sides (natural sort by name for chips >40 pins, by number otherwise); '
        'power supply pins on top, GND/VSS pins on bottom (if >12 they move to the left / right side). 2.54 mm pitch, 2.54 mm pin length, 1.27 mm grid. Passives: stock-style bodies, pin names hidden, numbers shown; diodes put anode on top (pin 1 or 2 decided by name ANODE/A).', '',
        '## Pin type overrides (A4-1, A4-2)']
rep += [f'- `{a[0]}` pin {a[1]} `{a[2]}`: {a[3]} -> {a[4]} ({a[5]})' for a in applied]
rep += ['- U4 pin 4 TAB_VOUT deliberately left power_in (same net as pin 2; two power_out on one net = ERC error).',
        '', '## Overbar conversion (A4-3)', f'{len(renamed)} pin records converted (one per chip pin/section), e.g. `R\\E\\S\\E\\T\\` -> `~{{RESET}}`. Pin numbers untouched.']
rep += [f'- `{a[0][:25]}` pin {a[1]}: `{a[2]}` -> `{a[3]}`' for a in renamed]
rep += ['', '## Body width (A4-4)', 'Units with left and right pins: width >= (longest left name + longest right name) * 1.27 mm + 2*1.016 + 2.54, rounded up to 2.54 mm (overbar markup not counted).',
        '', '## Pin/pad mismatches (symbol pin number not a pad in the footprint)']
if pad_missing:
    for (pr, fpid), m in sorted(pad_missing.items()):
        rep.append(f'- `{names[pr]}` vs footprint `{fpid}`: missing pads {sorted(m, key=nat)} (refdes: {", ".join(r for r in users[pr] if FP[r]["fpid"].split(':')[-1]==fpid)})')
else: rep.append('- none')
rep += ['', '## Primitive -> symbol name mapping (only where the name changed)']
ch_ = [(a, b) for a, b in names.items() if a != b]
rep += [f'- `{a}` -> `{b}`' for a, b in ch_] or ['- none (names already file-safe)']
rep += ['', '## symbol_map.json notes for sheet builders',
        '- `units[]` lists the units this refdes uses, `unit_number` = KiCad unit number; place each unit on the sheet given by `page`.',
        '- Single-section parts: one unit, `unit_number` 1, `section_label` "".',
        '- `primitive` = original pstchip name; `value` = chip VALUE (8 differ from BOM xlsx value); `fields` copied from BOM xlsx.',
        '- `dnp` true when BOM_IGNORE=DNP.', '',
        '## Known limits',
        '- Library MPN/Manufacturer/AgilePN/Description are filled only when identical across all users; otherwise empty (instance level via symbol_map).',
        '- Unit layout is functional, not pretty: pin groups follow type/name order, not the PDF arrangement. No pin alternate functions.',
        '- Pin names containing `/` and spaces are kept verbatim.']
open(f'{ROOT}/reports/symbols_report.md', 'w').write('\n'.join(rep) + '\n')
print('symbols', len(names), 'multi', multi, 'padmiss', len(pad_missing))
