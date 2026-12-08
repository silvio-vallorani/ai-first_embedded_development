#!/usr/bin/env python3
"""Shared KiCad 10 schematic generator for the MIMXRT1180-EVK clone (A5/A6/A7).

Usage (from MIMXRT1180-EVK/):
  python3 -I tools/sch_gen.py build <sheet>...     write sheets/<file>
  python3 -I tools/sch_gen.py root <out.kicad_sch> write root with all 31 sheet symbols
  python3 -I tools/sch_gen.py verify <sheet>...    scratch project + netlist/ERC compare
  python3 -I tools/sch_gen.py selftest
See reports/sch_gen.md.
"""
import json, math, os, re, shutil, subprocess, sys, uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data')
LIB_PATH = os.path.join(ROOT, 'MIMXRT1180-EVK.kicad_sym')
PROJECT = 'MIMXRT1180-EVK'
LIBNAME = 'MIMXRT1180-EVK'
G = 1.27
PAPERS = {'A4': (297, 210), 'A3': (420, 297), 'A2': (594, 420)}
POWER_LIBS = ['/usr/share/kicad/symbols/power.kicad_sym',
              '/mnt/c/Program Files/KiCad/10.0/share/kicad/symbols/power.kicad_sym']
SCH_VERSION = '20250610'

# ---------------------------------------------------------------- uuids
ROOT_UUID = str(uuid.uuid5(uuid.NAMESPACE_URL, 'mimxrt1180-evk/root'))


def uid(sheet, key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'mimxrt1180-evk/%s/%s' % (sheet, key)))


def sheetsym_uuid(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'mimxrt1180-evk/sheetsym/%s' % name))


# ---------------------------------------------------------------- s-expr
class Q(str):
    """quoted string"""


def tokenize(txt):
    i, n = 0, len(txt)
    while i < n:
        c = txt[i]
        if c in ' \t\r\n':
            i += 1
        elif c in '()':
            yield c
            i += 1
        elif c == '"':
            j = i + 1
            buf = []
            while txt[j] != '"':
                if txt[j] == '\\':
                    j += 1
                    buf.append({'n': '\n'}.get(txt[j], txt[j]))
                else:
                    buf.append(txt[j])
                j += 1
            yield Q(''.join(buf))
            i = j + 1
        else:
            j = i
            while j < n and txt[j] not in ' \t\r\n()':
                j += 1
            yield txt[i:j]
            i = j


def parse(txt):
    stack, cur = [], []
    for t in tokenize(txt):
        if t == '(' and not isinstance(t, Q):
            stack.append(cur)
            cur = []
        elif t == ')' and not isinstance(t, Q):
            done = cur
            cur = stack.pop()
            cur.append(done)
        else:
            cur.append(t)
    assert not stack
    return cur[0]


def fmt(v):
    if isinstance(v, (float, int)) and not isinstance(v, bool):
        s = ('%.4f' % v).rstrip('0').rstrip('.')
        return '0' if s in ('-0', '') else s
    return str(v)


def esc(s):
    return '"%s"' % s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def _tok(x):
    return esc(x) if isinstance(x, Q) else fmt(x)


def dump(node, ind=0):
    t = '\t' * ind
    if not isinstance(node, list):
        return t + _tok(node)
    k = 0
    while k < len(node) and not isinstance(node[k], list):
        k += 1
    head = ' '.join(_tok(x) for x in node[:k])
    if k == len(node):
        return t + '(' + head + ')'
    return '\n'.join([t + '(' + head] + [dump(ch, ind + 1) for ch in node[k:]] + [t + ')'])


def sub(node, name):
    return [c for c in node if isinstance(c, list) and c and c[0] == name]


def prop(node, name):
    for c in sub(node, 'property'):
        if c[1] == name:
            return c
    return None


def effects(justify=None):
    e = ['effects', ['font', ['size', 1.27, 1.27]]]
    if justify:
        e.append(['justify'] + justify.split())
    return e


# ---------------------------------------------------------------- library
_LIB = {}
_POWER = {}


def lib_symbols():
    if not _LIB:
        t = parse(open(LIB_PATH, encoding='utf-8').read())
        for s in sub(t, 'symbol'):
            _LIB[str(s[1])] = s
    return _LIB


def power_symbol(name):
    if not _POWER:
        for p in POWER_LIBS:
            if os.path.exists(p):
                for s in sub(parse(open(p, encoding='utf-8').read()), 'symbol'):
                    _POWER[str(s[1])] = s
                break
        assert _POWER, 'power.kicad_sym not found'
    return _POWER[name]


_PINS = {}


def lib_pins(sym):
    """{unit: [(number, name, x, y, angle, etype)]}; unit 0 = common to all units."""
    base = str(sym[1])
    if base in _PINS:
        return _PINS[base]
    res = {}
    for s in sub(sym, 'symbol'):
        m = re.match(re.escape(base) + r'_(\d+)_(\d+)$', str(s[1]))
        assert m, s[1]
        u, style = int(m.group(1)), int(m.group(2))
        if style > 1:
            continue
        for p in sub(s, 'pin'):
            at = sub(p, 'at')[0]
            res.setdefault(u, []).append((str(sub(p, 'number')[0][1]), str(sub(p, 'name')[0][1]),
                                          float(at[1]), float(at[2]), float(at[3]), str(p[1])))
    _PINS[base] = res
    return res


def unit_pins(sym, u):
    p = lib_pins(sym)
    return p.get(0, []) + p.get(u, [])


def lib_extent(sym, u):
    """(x0,y0,x1,y1) in lib coords (y up) of graphics + pins of unit u."""
    xs, ys = [], []
    base = str(sym[1])
    for s in sub(sym, 'symbol'):
        m = re.match(re.escape(base) + r'_(\d+)_(\d+)$', str(s[1]))
        if int(m.group(1)) not in (0, u) or int(m.group(2)) > 1:
            continue
        for g in s:
            if not isinstance(g, list):
                continue
            if g[0] == 'rectangle':
                for k in ('start', 'end'):
                    c = sub(g, k)[0]
                    xs.append(float(c[1])); ys.append(float(c[2]))
            elif g[0] in ('polyline', 'arc', 'bezier'):
                pts = [c for pt in sub(g, 'pts') for c in sub(pt, 'xy')]
                pts += sub(g, 'start') + sub(g, 'mid') + sub(g, 'end')
                for c in pts:
                    xs.append(float(c[1])); ys.append(float(c[2]))
            elif g[0] == 'circle':
                c = sub(g, 'center')[0]
                r = float(sub(g, 'radius')[0][1])
                xs += [float(c[1]) - r, float(c[1]) + r]
                ys += [float(c[2]) - r, float(c[2]) + r]
    for p in unit_pins(sym, u):
        xs.append(p[2]); ys.append(p[3])
    if not xs:
        return (-1.27, -1.27, 1.27, 1.27)
    return (min(xs), min(ys), max(xs), max(ys))


def xform(ox, oy, rot, lx, ly):
    """lib point (y up) -> schematic (y down); rot = CCW degrees as in (at x y rot)."""
    a = math.radians(rot)
    x = lx * math.cos(a) - ly * math.sin(a)
    y = lx * math.sin(a) + ly * math.cos(a)
    return round(ox + x, 4), round(oy - y, 4)


def snap(v, g=G):
    return round(round(v / g) * g, 4)


# ---------------------------------------------------------------- data
_D = {}


def data():
    if not _D:
        d = json.load(open(os.path.join(DATA, 'design.json')))
        _D['design'] = d
        _D['smap'] = json.load(open(os.path.join(DATA, 'symbol_map.json')))
        _D['plan'] = json.load(open(os.path.join(DATA, 'sheet_plan.json')))
        pin2net = {}
        for n, pins in d['nets'].items():
            for r, p in pins:
                assert pin2net.get((r, p), n) == n
                pin2net[(r, p)] = n
        _D['pin2net'] = pin2net
        cr = _D['plan']['connection_rules']
        _D['power'] = set(cr['power_symbols']['power_nets'])
        _D['global'] = set(cr['global_labels']['list'])
    return _D


def sheet_info(name):
    for s in data()['plan']['sheets']:
        if s['name'] == name:
            return s
    raise KeyError(name)


_FLAGS = {}


def flag_pins():
    """{(ref, unit, pin): net}: one PWR_FLAG per net that needs one. A net needs one when it has no power_out pin and is in power_nets
    (its power symbols are power_in pins) or has a power_in pin (types read from the
    symbol library at build time). Sheet: first in plan order with a pin of the net (power nets) / with a
    power_in pin of the net (others). Pin: 2-pin parts preferred, then lowest ref/unit/pin."""
    if _FLAGS:
        return _FLAGS
    d = data()
    et = {}
    for ref, sm in d['smap'].items():
        for ps in lib_pins(lib_symbols()[sm['lib_id'].split(':', 1)[1]]).values():
            for p in ps:
                et.setdefault((ref, p[0]), set()).add(p[5])
    need = {}
    for net, pins in d['design']['nets'].items():
        ts = [et.get((r, p), set()) for r, p in pins]
        hin = any('power_in' in t for t in ts)
        if not any('power_out' in t for t in ts) and (net in d['power'] or hin):
            need[net] = net in d['power']
    done = set()
    for si in d['plan']['sheets']:
        if si['text_only']:
            continue
        cands = {}
        for ref in si['refdes']:
            sm = d['smap'][ref]
            sym = lib_symbols()[sm['lib_id'].split(':', 1)[1]]
            for un in sm['units']:
                if un['page'] != si['pdf_page']:
                    continue
                ps = unit_pins(sym, un['unit_number'])
                for p in ps:
                    net = d['pin2net'].get((ref, p[0]))
                    if net in need and net not in done and (need[net] or 'power_in' in et[(ref, p[0])]):
                        cands.setdefault(net, []).append((len(ps) > 2, ref, un['unit_number'], p[0]))
        for net, cl in cands.items():
            c = min(cl)
            _FLAGS[(c[1], c[2], c[3])] = net
            done.add(net)
    return _FLAGS


def pin_kind(ref, num):
    """('nc'|'power'|'global'|'local', netname|None). nc = in no net (incl. design no_connect_pins)."""
    net = data()['pin2net'].get((ref, num))
    if net is None:
        return 'nc', None
    if net in data()['power']:
        return 'power', net
    if net in data()['global']:
        return 'global', net
    return 'local', net


# ---------------------------------------------------------------- placement
def label_len(text, kind):
    return len(text) * 1.15 + (3.5 if kind == 'global' else 0.6 + STUB)


STUB = G  # local labels sit at the end of a 1.27 mm wire stub so they clear the pin number text
def stub_len(ref, pins, p):
    """Local-label stub length: 1.27 mm, longer when a pin 2.54 mm away (same side) carries a global label,
    so the local text starts beyond the neighbour's label."""
    num, _n, px, py, ang, _t = p
    step = (0, 2 * G) if int(ang) % 180 == 0 else (2 * G, 0)
    need = STUB
    nmap = data()['design']['net_name_map']
    for q in pins:
        if q is p or q[4] != ang:
            continue
        if (abs(abs(q[2] - px) - step[0]) < 1e-3 and abs(q[3] - py) < 1e-3) or \
                (abs(abs(q[3] - py) - step[1]) < 1e-3 and abs(q[2] - px) < 1e-3):
            kind, net = pin_kind(ref, q[0])
            if kind == 'global':
                need = max(need, math.ceil((label_len(nmap.get(net, net), 'global') + 0.6) / G) * G)
    return need


OUT = {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}  # label angle -> screen direction


def field_pos(ref, u, bb):
    """{'Reference'|'Value': (x, y, angle)} relative to origin, sch coords. ICs with >2 pins: ref above and value
    below the body+label bbox (bb), so they never sit on power symbols; passives keep the library positions."""
    sym = lib_symbols()[data()['smap'][ref]['lib_id'].split(':', 1)[1]]
    if len(unit_pins(sym, u)) > 2:
        xc = snap((bb[0] + bb[2]) / 2)
        return {'Reference': (xc, round(bb[1] - 1.27, 4), 0), 'Value': (xc, round(bb[3] + 1.27, 4), 0)}
    res = {}
    for fn in ('Reference', 'Value'):
        at = sub(prop(sym, fn), 'at')[0]
        res[fn] = (float(at[1]), -float(at[2]), float(at[3]))
    return res


def unit_geometry(ref, u):
    """bbox relative to origin in sch coords incl. labels/field text."""
    sm = data()['smap'][ref]
    sym = lib_symbols()[sm['lib_id'].split(':', 1)[1]]
    pins = unit_pins(sym, u)
    x0, y0, x1, y1 = lib_extent(sym, u)
    bx0, by0, bx1, by1 = x0, -y1, x1, -y0
    nmap = data()['design']['net_name_map']
    for num, _n, px, py, ang, _t in pins:
        kind, net = pin_kind(ref, num)
        if kind == 'power':
            ext = 4.5 if int((ang + 180) % 360) in (0, 180) else 3.4 + 1.15 * len(nmap.get(net, net))
        else:
            ext = 1.5 if kind == 'nc' else label_len(nmap.get(net, net), kind)
            if kind == 'local':
                ext += stub_len(ref, pins, (num, _n, px, py, ang, _t)) - STUB
        dx, dy = OUT[int((ang + 180) % 360)]
        sx, sy = px, -py
        ex, ey = sx + dx * ext, sy + dy * ext
        if (ref, u, num) in flag_pins():
            if dy:
                bx0 = min(bx0, sx - 3.2); bx1 = max(bx1, sx + 3.2)
            else:
                by0 = min(by0, sy - 3.2); by1 = max(by1, sy + 3.2)
        if kind in ('global', 'local') and dy:
            bx0 = min(bx0, sx - 1.3); bx1 = max(bx1, sx + 1.3)
        bx0 = min(bx0, ex); bx1 = max(bx1, ex); by0 = min(by0, ey); by1 = max(by1, ey)
    fields = field_pos(ref, u, (bx0, by0, bx1, by1))
    for fn, txt in (('Reference', ref), ('Value', str(sm['value']))):
        fx, fy, fa = fields[fn]
        ln = len(txt) * 1.15
        if int(fa) % 180 == 90:
            bx0 = min(bx0, fx - 0.7); bx1 = max(bx1, fx + 0.7)
            by0 = min(by0, fy - ln / 2); by1 = max(by1, fy + ln / 2)
        else:
            bx0 = min(bx0, fx - ln / 2); bx1 = max(bx1, fx + ln / 2)
            by0 = min(by0, fy - 0.7); by1 = max(by1, fy + 0.7)
    return (bx0, by0, bx1, by1), fields


def layout(sheet):
    """Deterministic placements [{ref, unit, x, y}] at PDF position, overlaps resolved by ring search."""
    d = data()
    si = sheet_info(sheet)
    W, H = PAPERS[si['paper']]
    items = []
    for ref in si['refdes']:
        sm = d['smap'][ref]
        for un in sm['units']:
            if un['page'] != si['pdf_page']:
                continue
            u = un['unit_number']
            key = ref + un['section_label'] if len(sm['units']) > 1 else ref
            pos = si['refdes_pos'].get(key)
            if pos is None:
                blk = [b for b in si['blocks'] if ref in b['refdes']]
                r = blk[0]['approx_region'] if blk else [0.4, 0.4, 0.6, 0.6]
                pos = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
            items.append(dict(ref=ref, unit=u, bb=unit_geometry(ref, u)[0],
                              dx=15 + pos[0] * (W - 30), dy=15 + pos[1] * (H - 45)))
    items.sort(key=lambda i: (-(i['bb'][2] - i['bb'][0]) * (i['bb'][3] - i['bb'][1]), i['ref'], i['unit']))
    M = G
    placed = [(W - 15 - 112, H - 15 - 36, W, H)]  # title block keep-out
    cx0, cy0, cx1, cy1 = 15, 15, W - 15, H - 30

    def box(it, x, y):
        b = it['bb']
        return (x + b[0] - M, y + b[1] - M, x + b[2] + M, y + b[3] + M)

    def free(b):
        if b[0] < cx0 or b[1] < cy0 or b[2] > cx1 or b[3] > cy1:
            return False
        return not any(b[0] < p[2] and b[2] > p[0] and b[1] < p[3] and b[3] > p[1] for p in placed)

    step = 2 * G
    for it in items:
        bb = it['bb']
        x = snap(min(max(it['dx'], cx0 + M - bb[0]), cx1 - M - bb[2]))
        y = snap(min(max(it['dy'], cy0 + M - bb[1]), cy1 - M - bb[3]))
        found = (x, y) if free(box(it, x, y)) else None
        r = 0
        while not found and r < int(max(W, H) / step):
            r += 1
            cand = []
            for a in range(-r, r + 1):
                cand += [(a, -r), (a, r)]
                if abs(a) != r:
                    cand += [(-r, a), (r, a)]
            cand.sort(key=lambda c: (c[0] ** 2 + c[1] ** 2, c[1], c[0]))
            for a, b in cand:
                px, py = snap(x + a * step), snap(y + b * step)
                if free(box(it, px, py)):
                    found = (px, py)
                    break
        assert found, 'no free spot for %s/%s on %s' % (it['ref'], it['unit'], sheet)
        it['x'], it['y'] = found
        placed.append(box(it, *found))
    items.sort(key=lambda i: (i['ref'], i['unit']))
    return items


# ---------------------------------------------------------------- sheet writer
def title_block(si):
    return ['title_block', ['title', Q(si['title'])], ['date', Q('2025-02-28')], ['rev', Q('C4')],
            ['company', Q('NXP')], ['comment', 1, Q('MIMXRT1180-EVK')],
            ['comment', 2, Q('SCH-50577, PDF: SPF-50577')],
            ['comment', 3, Q('PDF page %d of 31' % si['pdf_page'])]]


def prop_node(name, val, x, y, ang=0, hide=False, justify=None):
    n = ['property', Q(name), Q(val), ['at', x, y, ang], ['show_name', 'no'], ['do_not_autoplace', 'no']]
    if hide:
        n.append(['hide', 'yes'])
    n.append(effects(justify))
    return n


def inst_block(sheet_name, ref, unit):
    return ['instances', ['project', Q(PROJECT),
                          ['path', Q('/%s/%s' % (ROOT_UUID, sheetsym_uuid(sheet_name))),
                           ['reference', Q(ref)], ['unit', unit]]]]


def flag_node(sheet_name, si, k, out, ex, ey, pk):
    """PWR_FLAG on the same point as the power symbol, graphic turned sideways (rot: 0 up,90 left,180 down,270 right)."""
    rot = 270 if out in (90, 270) else 0
    rp = '#FLG%02d%04d' % (si['index'], k)
    return ['symbol', ['lib_id', Q('power:PWR_FLAG')], ['at', ex, ey, rot], ['unit', 1],
            ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'], ['in_pos_files', 'yes'],
            ['dnp', 'no'], ['uuid', Q(uid(sheet_name, 'flag/' + pk))],
            prop_node('Reference', rp, ex, ey, 0, hide=True),
            prop_node('Value', 'PWR_FLAG', ex, ey, 0, hide=True),
            prop_node('Footprint', '', ex, ey, 0, hide=True),
            prop_node('Datasheet', '', ex, ey, 0, hide=True),
            prop_node('Description', 'Special symbol for telling ERC where power comes from', ex, ey, 0, hide=True),
            ['pin', Q('1'), ['uuid', Q(uid(sheet_name, 'flagpin/' + pk))]],
            inst_block(sheet_name, rp, 1)]


def power_node(sheet_name, si, n, net, safe, out, ex, ey, pk):
    pn = 'GND' if 'GND' in net else 'VCC'
    # GND graphic points down, VCC up at rot 0; rotate CCW so graphic points outward (out = label angle)
    rot = {270: 0, 0: 90, 90: 180, 180: 270}[out] if pn == 'GND' else {90: 0, 180: 90, 270: 180, 0: 270}[out]
    rp = '#PWR%02d%04d' % (si['index'], n)
    vertical = out in (90, 270)
    # vertical pin: value text rotated 90 deg beyond the symbol so neighbours 2.54 mm apart do not overprint
    off = 3.4 + 0.575 * len(safe)
    vy = ey + (off if out == 270 else -off)
    return pn, ['symbol', ['lib_id', Q('power:' + pn)], ['at', ex, ey, rot], ['unit', 1],
                ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'], ['in_pos_files', 'yes'],
                ['dnp', 'no'], ['uuid', Q(uid(sheet_name, 'pwr/' + pk))],
                prop_node('Reference', rp, ex, ey, 0, hide=True),
                prop_node('Value', safe, ex, round(vy, 4), 90 if vertical else 0, hide=not vertical),
                prop_node('Footprint', '', ex, ey, 0, hide=True),
                prop_node('Datasheet', '', ex, ey, 0, hide=True),
                prop_node('Description', 'Power symbol', ex, ey, 0, hide=True),
                ['pin', Q('1'), ['uuid', Q(uid(sheet_name, 'pwrpin/' + pk))]],
                inst_block(sheet_name, rp, 1)]


def build_sheet(sheet_name, outdir=None):
    d = data()
    si = sheet_info(sheet_name)
    nmap = d['design']['net_name_map']
    out_path = os.path.join(outdir or ROOT, si['file'])
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    body, libsyms, used_pwr, emitted, pwr_n, nflag = [], {}, set(), set(), 0, 0
    for it in ([] if si['text_only'] else layout(si['name'])):
        ref, u, ox, oy = it['ref'], it['unit'], it['x'], it['y']
        sm = d['smap'][ref]
        name = sm['lib_id'].split(':', 1)[1]
        sym = lib_symbols()[name]
        libsyms[name] = sym
        val = (d['design']['parts'][ref]['properties'].get('bom') or {}).get('value') or sm['value']
        key = '%s/%d' % (ref, u)
        pins = unit_pins(sym, u)
        fields = unit_geometry(ref, u)[1]
        s = ['symbol', ['lib_id', Q(sm['lib_id'])], ['at', ox, oy, 0], ['unit', u],
             ['exclude_from_sim', 'no'], ['in_bom', 'yes'], ['on_board', 'yes'], ['in_pos_files', 'yes'],
             ['dnp', 'yes' if sm['dnp'] else 'no'], ['fields_autoplaced', 'yes'],
             ['uuid', Q(uid(sheet_name, 'sym/' + key))]]
        for fn, txt in (('Reference', ref), ('Value', str(val))):
            fx, fy, fa = fields[fn]
            s.append(prop_node(fn, txt, round(ox + fx, 4), round(oy + fy, 4), fa))
        s.append(prop_node('Footprint', sm['footprint'], ox, oy, 0, hide=True))
        s.append(prop_node('Datasheet', '', ox, oy, 0, hide=True))
        for fn in ('Description', 'MPN', 'Manufacturer', 'AgilePN'):
            s.append(prop_node(fn, sm['fields'].get(fn, ''), ox, oy, 0, hide=True))
        for num in dict.fromkeys(p[0] for p in pins):
            s.append(['pin', Q(num), ['uuid', Q(uid(sheet_name, 'pin/%s/%s' % (key, num)))]])
        s.append(inst_block(sheet_name, ref, u))
        body.append(s)
        for num, _pn, px, py, ang, _t in pins:
            ex, ey = xform(ox, oy, 0, px, py)
            kind, net = pin_kind(ref, num)
            out = int((ang + 180) % 360)  # label angle: 0 right, 90 up, 180 left, 270 down
            pk = '%s/%d/%s' % (ref, u, num)
            if kind == 'nc':
                body.append(['no_connect', ['at', ex, ey], ['uuid', Q(uid(sheet_name, 'nc/' + pk))]])
                continue
            emitted.add((ref, num, net))
            safe = nmap.get(net, net)
            if kind == 'power':
                pwr_n += 1
                pn, node = power_node(sheet_name, si, pwr_n, net, safe, out, ex, ey, pk)
                used_pwr.add(pn)
                body.append(node)
            elif kind == 'global':
                j = {0: 'left', 180: 'right', 90: 'left', 270: 'right'}[out]
                body.append(['global_label', Q(safe), ['shape', 'bidirectional'], ['at', ex, ey, out],
                             ['fields_autoplaced', 'yes'], effects(j), ['uuid', Q(uid(sheet_name, 'gl/' + pk))],
                             ['property', Q('Intersheetrefs'), Q('${INTERSHEET_REFS}'), ['at', ex, ey, 0],
                              ['show_name', 'no'], ['do_not_autoplace', 'no'], ['hide', 'yes'], effects('left')]])
            else:
                j = {0: 'left bottom', 180: 'right bottom', 90: 'left bottom', 270: 'right bottom'}[out]
                dx, dy = OUT[out]
                sl = stub_len(ref, pins, (num, _pn, px, py, ang, _t))
                lx, ly = round(ex + dx * sl, 4), round(ey + dy * sl, 4)
                body.append(['wire', ['pts', ['xy', ex, ey], ['xy', lx, ly]], ['stroke', ['width', 0], ['type', 'default']],
                             ['uuid', Q(uid(sheet_name, 'stub/' + pk))]])
                body.append(['label', Q(safe), ['at', lx, ly, out], effects(j),
                             ['uuid', Q(uid(sheet_name, 'lb/' + pk))]])
            if (ref, u, num) in flag_pins():
                nflag += 1
                used_pwr.add('PWR_FLAG')
                body.append(flag_node(sheet_name, si, nflag, out, ex, ey, pk))
    if si['text_only']:
        tj = os.path.join(DATA, 'text_pages.json')  # {sheet: [{text,x,y,size}]}; generated by tools/a5_text.py
        its = json.load(open(tj)).get(sheet_name) if os.path.exists(tj) else None
        its = its or [dict(text='PAGE %d: %s\n\n%s' % (si['pdf_page'], si['title'], si['notes']), x=30.48, y=30.48, size=1.27)]
        for k, t in enumerate(its):
            sz = t.get('size', 1.27)
            if 'poly' in t:
                body.append(['polyline', ['pts'] + [['xy', x, y] for x, y in t['poly']],
                             ['stroke', ['width', 0.15], ['type', 'default']], ['fill', ['type', 'none']],
                             ['uuid', Q(uid(sheet_name, 'text/%d' % k))]])
                continue
            body.append(['text', Q(t['text']), ['exclude_from_sim', 'yes'], ['at', t['x'], t['y'], 0],
                         ['effects', ['font', ['size', sz, sz]], ['justify', 'left', 'top']],
                         ['uuid', Q(uid(sheet_name, 'text/%d' % k))]])
    # self check: emitted (ref,pin,net) == design nodes of the placed pins
    exp = {(r, p, n) for n, ps in d['design']['nets'].items() for r, p in ps
           if r in si['refdes']} if not si['text_only'] else set()
    exp = {e for e in exp if (e[0], e[1]) in placed_pins([sheet_name])}
    assert emitted == exp, 'emitted != design: %s / %s' % (sorted(emitted - exp)[:5], sorted(exp - emitted)[:5])
    for pn in sorted(used_pwr):
        libsyms['power:' + pn] = power_symbol(pn)
    ls = ['lib_symbols']
    for name in sorted(libsyms):
        c = list(libsyms[name])
        c[1] = Q(name if name.startswith('power:') else '%s:%s' % (LIBNAME, name))
        ls.append(c)
    top = ['kicad_sch', ['version', SCH_VERSION], ['generator', Q('eeschema')], ['generator_version', Q('10.0')],
           ['uuid', Q(uid(sheet_name, 'sheet'))], ['paper', Q(si['paper'])], title_block(si), ls] + body
    top.append(['embedded_fonts', 'no'])
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(dump(top) + '\n')
    return out_path


# ---------------------------------------------------------------- root
def build_root(out_path, sheet_names=None):
    plan = data()['plan']
    top = ['kicad_sch', ['version', SCH_VERSION], ['generator', Q('eeschema')], ['generator_version', Q('10.0')],
           ['uuid', Q(ROOT_UUID)], ['paper', Q('A3')],
           ['title_block', ['title', Q('MIMXRT1180-EVK')], ['date', Q('2025-02-28')], ['rev', Q('C4')],
            ['company', Q('NXP')], ['comment', 1, Q('MIMXRT1180-EVK')],
            ['comment', 2, Q('SCH-50577, PDF: SPF-50577')]],
           ['lib_symbols']]
    for s in plan['sheets']:
        if sheet_names is not None and s['name'] not in sheet_names:
            continue
        i = s['pdf_page'] - 1
        x, y = 25.4 + (i % 6) * 50, 38.1 + (i // 6) * 30
        page = str(s['pdf_page'])
        top.append(['sheet', ['at', x, y], ['size', 40, 20], ['exclude_from_sim', 'no'], ['in_bom', 'yes'],
                    ['on_board', 'yes'], ['dnp', 'no'], ['fields_autoplaced', 'yes'],
                    ['stroke', ['width', 0.1524], ['type', 'solid']], ['fill', ['color', 0, 0, 0, 0]],
                    ['uuid', Q(sheetsym_uuid(s['name']))],
                    ['property', Q('Sheetname'), Q(s['name']), ['at', x, round(y - 0.7, 4), 0],
                     ['show_name', 'no'], ['do_not_autoplace', 'no'], effects('left bottom')],
                    ['property', Q('Sheetfile'), Q(s['file']), ['at', x, round(y + 20.7, 4), 0],
                     ['show_name', 'no'], ['do_not_autoplace', 'no'], ['hide', 'yes'], effects('left top')],
                    ['instances', ['project', Q(PROJECT), ['path', Q('/' + ROOT_UUID), ['page', Q(page)]]]]])
    top.append(['sheet_instances', ['path', Q('/'), ['page', Q('0')]]])
    top.append(['embedded_fonts', 'no'])
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as fh:
        fh.write(dump(top) + '\n')
    return out_path


# ---------------------------------------------------------------- verify
def placed_pins(sheet_names):
    d = data()
    res = set()
    for sn in sheet_names:
        si = sheet_info(sn)
        if si['text_only']:
            continue
        for ref in si['refdes']:
            sm = d['smap'][ref]
            sym = lib_symbols()[sm['lib_id'].split(':', 1)[1]]
            for un in sm['units']:
                if un['page'] == si['pdf_page']:
                    res.update((ref, p[0]) for p in unit_pins(sym, un['unit_number']))
    return res


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def verify(sheet_names, workdir):
    d = data()
    os.makedirs(workdir, exist_ok=True)
    for f in ('MIMXRT1180-EVK.kicad_pro', 'sym-lib-table', 'fp-lib-table', 'MIMXRT1180-EVK.kicad_sym'):
        shutil.copy(os.path.join(ROOT, f), workdir)
    pretty = os.path.join(ROOT, 'MIMXRT1180-EVK.pretty')
    link = os.path.join(workdir, 'MIMXRT1180-EVK.pretty')
    if os.path.isdir(pretty) and not os.path.lexists(link):
        os.symlink(pretty, link)
    for sn in sheet_names:
        build_sheet(sn, workdir)
    rootf = os.path.join(workdir, 'MIMXRT1180-EVK.kicad_sch')
    build_root(rootf, set(sheet_names))
    net_f = os.path.join(workdir, 'out.net')
    r = run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', net_f, rootf])
    assert r.returncode == 0 and os.path.exists(net_f), r.stdout + r.stderr
    erc_f = os.path.join(workdir, 'erc.json')
    r = run(['kicad-cli', 'sch', 'erc', '--format', 'json', '--severity-all', '-o', erc_f, rootf])
    assert os.path.exists(erc_f), r.stdout + r.stderr
    cats = {}
    for sh in json.load(open(erc_f)).get('sheets', []):
        for v in sh.get('violations', []):
            k = (v['severity'], v['type'])
            cats[k] = cats.get(k, 0) + 1
    nl = parse(open(net_f, encoding='utf-8').read())
    exp_nets = {}
    for nets in sub(nl, 'nets'):
        for n in sub(nets, 'net'):
            name = str(sub(n, 'name')[0][1])
            exp_nets.setdefault(name, set()).update(
                (str(sub(nd, 'ref')[0][1]), str(sub(nd, 'pin')[0][1])) for nd in sub(n, 'node'))
    pin2exp = {p: nm for nm, ps in exp_nets.items() for p in ps}
    pp = placed_pins(sheet_names)
    nmap = d['design']['net_name_map']
    problems, exp_to_design = [], {}
    for net, pins in d['design']['nets'].items():
        rp = {tuple(p) for p in pins if tuple(p) in pp}
        if not rp:
            continue
        safe = nmap.get(net, net)
        miss = sorted(p for p in rp if p not in pin2exp)
        if miss:
            problems.append('missing pins %s: %s' % (net, miss))
        names = {pin2exp[p] for p in rp if p in pin2exp}
        if len(names) > 1:
            problems.append('net split %s -> %s' % (net, sorted(names)))
        isg = net in d['power'] or net in d['global']
        for en in names:
            exp_to_design.setdefault(en, set()).add(net)
            if isg and en != safe:
                problems.append('name mismatch %s -> %s' % (safe, en))
            if not isg and not (en == safe or en.endswith('/' + safe)):
                problems.append('local name mismatch %s -> %s' % (safe, en))
    for en, ds in exp_to_design.items():
        if len(ds) > 1:
            problems.append('wrong merge %s <- %s' % (en, sorted(ds)))
    for en, ps in exp_nets.items():  # extra pins: unnetted/NC pins sharing a net with others
        q = ps & pp
        for p in q:
            if d['pin2net'].get(p) is None and len(q) > 1:
                problems.append('NC pin %s shares net %s' % (p, en))
    for p in sorted(pp - set(pin2exp)):
        if d['pin2net'].get(p) is not None:
            continue  # reported above
    return dict(problems=problems, erc=cats, placed_pins=len(pp), exp_nets=len(exp_nets), erc_file=erc_f)


# ---------------------------------------------------------------- self test
def selftest():
    sym = lib_symbols()['RES_0402_CC_DISCRETE_0.40_MM__1']
    p = {x[0]: x for x in unit_pins(sym, 1)}
    assert xform(100, 50, 0, p['1'][2], p['1'][3]) == (100, 46.19), p['1']
    assert xform(0, 0, 90, 1, 0) == (0, -1) and xform(0, 0, 180, 1, 0) == (-1, 0)
    assert uid('s', 'k') == uid('s', 'k') != uid('s', 'j')
    assert ROOT_UUID == str(uuid.uuid5(uuid.NAMESPACE_URL, 'mimxrt1180-evk/root'))
    t = parse('(a "b c" (d 1 2) "x\\"y")')
    assert parse(dump(t)) == t
    bad = sum(1 for sm in data()['smap'].values()
              for us in lib_pins(lib_symbols()[sm['lib_id'].split(':', 1)[1]]).values() for q in us
              if abs(q[2] / G - round(q[2] / G)) > 1e-3 or abs(q[3] / G - round(q[3] / G)) > 1e-3)
    assert bad == 0, '%d pins off 1.27 grid' % bad
    print('selftest ok')


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    c, a = argv[0], argv[1:]
    if c == 'selftest':
        selftest()
    elif c == 'build':
        for s in a:
            print(build_sheet(s))
    elif c == 'root':
        print(build_root(a[0]))
    elif c == 'verify':
        wd = os.environ.get('SCH_VERIFY_DIR', '/tmp/sch_verify_' + '_'.join(x[:2] for x in a))
        r = verify(a, wd)
        print('placed pins %d, exported nets %d' % (r['placed_pins'], r['exp_nets']))
        print('ERC categories:', json.dumps({'%s/%s' % k: v for k, v in sorted(r['erc'].items())}))
        print('connectivity mismatches: %d' % len(r['problems']))
        for p in r['problems'][:50]:
            print('  ', p)
        print('workdir', wd)
        return 1 if r['problems'] else 0
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
