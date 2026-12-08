"""A3: build data/sheet_plan.json from design.json + the schematic PDF.

Run: /home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python -I tools/a3_sheet_plan.py
(needs pymupdf, only available in that venv). Paths are relative to the project dir MIMXRT1180-EVK/.
"""
import json, math, os, re, sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
SRC = os.path.join(os.path.dirname(PROJ), 'MIMXRT1180-EVK-DESIGNFILE-RevC4')
PDF = os.path.join(SRC, 'Schematic', 'SPF-50577_c4.pdf')
DESIGN = os.path.join(PROJ, 'data', 'design.json')
OUT = os.path.join(PROJ, 'data', 'sheet_plan.json')

# pdf_page: (sheet name, builder). Title comes from the PDF title block.
SHEETS = {
    1: ('01_Cover', 'A5'), 2: ('02_Block_Diagram', 'A5'), 3: ('03_Main_Power', 'A5'),
    4: ('04_Power_Domain', 'A5'), 5: ('05_RT1180_Part1', 'A5'), 6: ('06_RT1180_Part2', 'A5'),
    7: ('07_RT1180_Part3', 'A5'), 8: ('08_SD_Card', 'A5'), 9: ('09_FlexSPI_Flash', 'A5'),
    10: ('10_LPSPI_Flash', 'A5'),
    11: ('11_SDRAM_HyperRAM', 'A6'), 12: ('12_DMIC', 'A6'), 13: ('13_SAI', 'A6'), 14: ('14_SPDIF', 'A6'),
    15: ('15_PHY0_RMII_MII_ECAT0', 'A6'), 16: ('16_PHY1_RGMII', 'A6'), 17: ('17_PHY2_RGMII', 'A6'),
    18: ('18_PHY3_RGMII', 'A6'), 19: ('19_PHY4_RMII_MII_ECAT1', 'A6'), 20: ('20_RGMII_MII_RMII_DC', 'A6'),
    21: ('21_USB', 'A7'), 22: ('22_CAN', 'A7'), 23: ('23_M2_Socket', 'A7'), 24: ('24_Boot', 'A7'),
    25: ('25_MCU_Link', 'A7'), 26: ('26_Interface_JTAG', 'A7'), 27: ('27_Audio_Extension', 'A7'),
    28: ('28_SINC_I3C', 'A7'), 29: ('29_Serial_to_USB', 'A7'), 30: ('30_MISC', 'A7'),
    31: ('31_Use_Case_Description', 'A7'),
}
TEXT_ONLY = {
    1: 'Cover page: page index, general notes (resistor/capacitor units, _B = active low, etc.) and revision history. '
       'Reproduce as text only (no parts).',
    2: 'Block diagram. Reproduce as a text note listing the blocks/interfaces (no parts, no nets).',
    31: 'Use case description: tables of resistor/switch options for PHY use cases 1 and 2. '
        'Reproduce the table as text (no parts).',
}

# Functional blocks, by visual reading of each PDF page. bbox = normalized [x0,y0,x1,y1],
# origin top-left of the rendered (landscape) page. First match wins; parts outside all boxes go to
# the nearest box. Pages not listed are clustered around their ICs/connectors (anchors).
BLOCKS = {
    3: [('Input protection: barrel jack, reverse/over-voltage, 5V switch', [0.10, 0.07, 0.88, 0.43]),
        ('5V to 3.3V DCDC for whole system', [0.10, 0.44, 0.88, 0.75]),
        ('Board mounting holes', [0.10, 0.76, 0.50, 0.93]),
        ('Ground TPs', [0.50, 0.76, 0.75, 0.93])],
    4: [('3V3 LDO for BBSM', [0.10, 0.08, 0.42, 0.27]),
        ('1V8 LDO and Flash VCC option', [0.42, 0.06, 0.95, 0.27]),
        ('NVCC_SD (SD3.0) LDO', [0.10, 0.29, 0.55, 0.51]),
        ('SD card power switch', [0.55, 0.29, 0.95, 0.51]),
        ('Buttons', [0.10, 0.52, 0.45, 0.95]),
        ('User LED1', [0.45, 0.55, 0.66, 0.80]),
        ('User LED2', [0.66, 0.55, 0.90, 0.80])],
    5: [('RT1180 BBSM/SNVS supply, RTC crystal, 1.8V I/O ESD', [0.0, 0.0, 1.0, 0.34]),
        ('RT1180 AON/ADC/VREF analog supplies', [0.0, 0.34, 1.0, 0.58]),
        ('RT1180 DCDC / SoC supply', [0.0, 0.58, 1.0, 0.77]),
        ('RT1180 ground pins and 24MHz crystal', [0.0, 0.77, 1.0, 1.0])],
    6: [('U6F GPIO_AON bank', [0.0, 0.0, 0.47, 0.44]),
        ('U6G GPIO_SD_B1 / FlexSPI bank', [0.47, 0.0, 1.0, 0.45]),
        ('U6H GPIO_AD bank', [0.0, 0.44, 0.47, 1.0]),
        ('U6I GPIO_B1/B2 banks', [0.47, 0.45, 1.0, 0.70]),
        ('Level shifters and option resistors', [0.47, 0.70, 1.0, 1.0])],
    7: [('ENET0&ENET4 RMII multiplex', [0.14, 0.60, 0.32, 0.76]),
        ('ENET4 RGMII DC multiplex', [0.14, 0.76, 0.32, 0.88]),
        ('ENET2&ENET3 multiplex', [0.51, 0.48, 0.70, 0.69]),
        ('OCRAM multiplex', [0.51, 0.70, 0.70, 0.83]),
        ('U6J GPIO_EMC (SEMC) bank', [0.0, 0.0, 0.50, 0.60]),
        ('U6K USB PHY and supplies', [0.50, 0.10, 1.0, 0.45])],
    8: [('SD signal switches (SEL: COM to A/B port)', [0.11, 0.19, 0.84, 0.44]),
        ('SD card socket', [0.11, 0.46, 0.84, 0.71])],
    9: [('Flash daughter card', [0.20, 0.60, 0.55, 0.93]),
        ('FlexSPI1_A (octal flash, muxes, TPs)', [0.08, 0.06, 0.89, 0.43]),
        ('FlexSPI1_B (muxes, QSPI flash)', [0.08, 0.44, 0.89, 0.93])],
    10: [('LPSPI flash', [0.15, 0.25, 0.83, 0.60])],
    11: [('SDRAM', [0.08, 0.07, 0.89, 0.42]),
         ('Signal multiplex', [0.08, 0.44, 0.60, 0.75]),
         ('HyperRAM (64Mb)', [0.61, 0.44, 0.89, 0.75])],
    12: [('Board DMIC', [0.08, 0.24, 0.59, 0.67]),
         ('8CH-DMIC extension', [0.60, 0.24, 0.89, 0.67])],
    13: [('Speaker', [0.70, 0.47, 0.88, 0.79]),
         ('Audio codec and headphone', [0.09, 0.09, 0.88, 0.79])],
    14: [('SPDIF', [0.14, 0.18, 0.84, 0.72])],
    15: [('ESD protection', [0.68, 0.12, 0.88, 0.28]),
         ('10/100Mbps Ethernet circuit (PHY0, RJ45)', [0.10, 0.06, 0.88, 0.66]),
         ('RMII interface (default)', [0.10, 0.67, 0.28, 0.86]),
         ('MII interface', [0.29, 0.67, 0.49, 0.86]),
         ('EEPROM', [0.50, 0.67, 0.73, 0.86])],
    19: [('RMII interface (default)', [0.18, 0.66, 0.37, 0.85]),
         ('MII interface', [0.39, 0.66, 0.58, 0.85]),
         ('10/100Mbps Ethernet circuit (PHY4, RJ45)', [0.0, 0.0, 1.0, 0.66])],
    20: [('ETH4 RGMII/MII/RMII daughter card connector', [0.0, 0.0, 1.0, 1.0])],
    21: [('USB1 power', [0.60, 0.15, 0.88, 0.46]),
         ('USB OTG1', [0.09, 0.12, 0.88, 0.46]),
         ('USB2 power', [0.60, 0.50, 0.88, 0.82]),
         ('USB OTG2', [0.09, 0.48, 0.88, 0.82])],
    22: [('CAN1 bus', [0.18, 0.10, 0.80, 0.42]),
         ('CAN3 bus', [0.18, 0.45, 0.80, 0.78])],
    23: [('M.2 socket (Wi-Fi/BT module)', [0.0, 0.0, 1.0, 0.47]),
         ('I2C level shifter and M.2 option headers', [0.0, 0.47, 1.0, 0.63]),
         ('UART/PCM 1.8V-3.3V level translators', [0.0, 0.63, 1.0, 1.0])],
    24: [('External boot switch', [0.12, 0.05, 0.85, 0.34]),
         ('System reset logic', [0.12, 0.34, 0.85, 0.69]),
         ('ISP control for factory automation', [0.12, 0.69, 0.85, 0.93])],
    25: [('MCU-Link power and USB', [0.0, 0.0, 0.42, 0.33]),
         ('MCU-Link micro USB', [0.0, 0.33, 0.42, 0.55]),
         ('MCU-Link supplies and status LEDs', [0.0, 0.55, 0.42, 1.0]),
         ('MCU-Link MCU and ISP enable', [0.42, 0.0, 0.75, 0.33]),
         ('Debug interface (buffers/switches)', [0.42, 0.33, 0.75, 1.0]),
         ('HW version straps', [0.75, 0.0, 1.0, 0.45]),
         ('Target UART/SWD level shift and misc', [0.75, 0.45, 1.0, 1.0])],
    26: [('JTAG (SWD)', [0.09, 0.05, 0.48, 0.35]),
         ('FlexIO header', [0.49, 0.05, 0.88, 0.35]),
         ('Arduino & MC interface', [0.09, 0.39, 0.88, 0.80])],
    27: [('Audio main connector', [0.25, 0.21, 0.71, 0.43]),
         ('Audio aux connector', [0.25, 0.46, 0.71, 0.68])],
    28: [('SINC ADC', [0.16, 0.08, 0.81, 0.39]),
         ('I3C gyro & accelerometer', [0.16, 0.43, 0.81, 0.79])],
    29: [('Serial to USB', [0.11, 0.22, 0.86, 0.61])],
    30: [('Accelerometer', [0.11, 0.09, 0.54, 0.40]),
         ('I2C connector extension', [0.55, 0.09, 0.87, 0.40]),
         ('User LED3-6', [0.11, 0.42, 0.87, 0.66]),
         ('Mikroe Click connectors', [0.11, 0.68, 0.64, 0.87])],
}

# Explicit power-rail list (KiCad power symbols). Everything else named is a label.
POWER_NETS = sorted("""
GND GND_RJ45_SHELL0 GND_RJ45_SHELL1 GND_RJ45_SHELL2 GND_RJ45_SHELL3 GND_RJ45_SHELL4 SINC_AGND SPDIF_GND_PRI
5V_SDA_PSW 5V_SYS 5V_USB_OTG1 5V_USB_OTG2 DBUG_5V DC_5V_IN P5V_SDA SINC_VDDA_5V
SENSOR_3V3 DCDC_3V3 P3V3_SDA SDRAM_3V3 VSD_3V3 VLDO_3V3 WL_3V3 VCC_I3C FLASH_VCC V_TGTMCU SPDIF_VCC
VDD_1V8 ADC_1V8_IN CODEC_1V8 DCDC_1V8_OUT MICVDD MCU_DCDC_IN NVCC_BBSM NVCC_SD
PHY0_3V3 PHY0_AVDD33 PHY0_VDD33 PHY4_3V3 PHY4_AVDD33 PHY4_VDD33 P_ENET4_VDDIO
PHY1_AVDD10 PHY1_AVDD33 PHY1_DVDD10 PHY1_DVDD33 PHY1_DVDDRG
PHY2_AVDD10 PHY2_AVDD33 PHY2_DVDD10 PHY2_DVDD33 PHY2_DVDDRG
PHY3_AVDD10 PHY3_AVDD33 PHY3_DVDD10 PHY3_DVDD33 PHY3_DVDDRG
VDDA_1P0 VDDA_ADC_3P3 VDD_AON_3V3 VDD_AON_ANA VDD_AON_DIG VDD_AON_IN VDD_BBSM_3V3 VDD_BBSM_ANA VDD_BBSM_IN
VDD_COIN_3V VDD_SOC_IN VDD_USB_1P8 VDD_USB_3P3 VDD_VREFH VREF
""".split())

ANCHOR_RX = re.compile(r'^(U|J|Q|SW|Y|X|T|P|FL|LS|MK|M)\d')
AUTO_NET_RX = re.compile(r'^N\d+$')


def norm_rect(page, r):
    r = pymupdf.Rect(r) * page.rotation_matrix
    W, H = page.rect.width, page.rect.height
    return [r.x0 / W, r.y0 / H, r.x1 / W, r.y1 / H]


def page_title(page):
    lines = page.get_text().splitlines()
    k = [j for j, x in enumerate(lines) if re.match(r'\w+day, \w+ \d+, 20\d\d$', x)]
    return lines[k[0] + 1] if k else None


def instance_positions(page, wanted):
    """Map instance name (refdes, or refdes+unit letter) -> normalized centre of its refdes text."""
    words = page.get_text('words')
    pos = {}
    for w in words:
        if w[4] in wanted and w[4] not in pos:
            r = norm_rect(page, w[:4])
            pos[w[4]] = [round((r[0] + r[2]) / 2, 3), round((r[1] + r[3]) / 2, 3)]
    # refdes merged with the value text (e.g. 'R21380' = R2138 + '0')
    for name in wanted - set(pos):
        for w in words:
            if w[4].startswith(name) and w[4][len(name):].isdigit() and w[4] not in wanted:
                r = norm_rect(page, w[:4])
                pos[name] = [round((r[0] + r[2]) / 2, 3), round((r[1] + r[3]) / 2, 3)]
                break
    return pos


def box_dist(p, b):
    dx = max(b[0] - p[0], 0, p[0] - b[2])
    dy = max(b[1] - p[1], 0, p[1] - b[3])
    return math.hypot(dx, dy)


def make_blocks(pno, insts, pos, parts):
    if pno in BLOCKS:
        defs = BLOCKS[pno]
        members = {n: [] for n, _ in defs}
        for i in insts:
            p = pos.get(i)
            if p is None:
                members[defs[0][0]].append(i)
                continue
            inside = [n for n, b in defs if box_dist(p, b) == 0]
            members[inside[0] if inside else min(defs, key=lambda d: box_dist(p, d[1]))[0]].append(i)
        blocks = [{'name': n, 'refdes': sorted(members[n], key=natkey), 'approx_region': [round(v, 3) for v in b]}
                  for n, b in defs if members[n]]
    else:
        anchors = [i for i in insts if ANCHOR_RX.match(i) and i in pos] or [i for i in insts if i in pos][:1]
        members = {a: [] for a in anchors}
        for i in insts:
            if i in pos:
                a = min(anchors, key=lambda a: math.dist(pos[a], pos[i]))
            else:
                a = anchors[0]
            members[a].append(i)
        blocks = []
        for a in sorted(anchors, key=lambda a: (pos[a][1], pos[a][0])):
            m = members[a]
            xs = [pos[i][0] for i in m if i in pos]
            ys = [pos[i][1] for i in m if i in pos]
            base = re.sub(r'[A-Z]$', '', a) if a not in parts else a
            blocks.append({'name': f'{a} {parts[base]["value"]} group',
                           'refdes': sorted(m, key=natkey),
                           'approx_region': [round(min(xs) - 0.02, 3), round(min(ys) - 0.02, 3),
                                             round(max(xs) + 0.02, 3), round(max(ys) + 0.02, 3)]})
    return blocks


def natkey(s):
    return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', s)]


def net_pages(design):
    parts, chips = design['parts'], design['chips']
    sec_of = {}
    for ref, p in parts.items():
        if len(p['sections']) > 1:
            pin2sec = {}
            for pin in chips[p['package']]['pins']:
                pin2sec.setdefault(pin['number'], set()).add(pin['section'])
            sec_of[ref] = (pin2sec, {s['n']: s['page'] for s in p['sections']})
    out = {}
    for net, nodes in design['nets'].items():
        pg = set()
        for ref, pin in nodes:
            if ref in sec_of:
                pin2sec, s2p = sec_of[ref]
                pg |= {s2p[s] for s in pin2sec[pin]}
            else:
                pg.add(parts[ref]['sections'][0]['page'])
        out[net] = sorted(pg)
    return out


def main():
    design = json.load(open(DESIGN))
    parts = design['parts']
    doc = pymupdf.open(PDF)
    assert len(doc) == 31, len(doc)

    # instance name per (ref, section): refdes for single-section parts, refdes+label otherwise
    by_page = {}
    for ref, p in parts.items():
        multi = len(p['sections']) > 1
        for s in p['sections']:
            by_page.setdefault(s['page'], []).append(
                {'inst': ref + s['label'] if multi else ref, 'ref': ref, 'unit': s['n'] if multi else None})

    npages = net_pages(design)
    power = [n for n in POWER_NETS if n in design['nets']]
    assert len(power) == len(POWER_NETS), set(POWER_NETS) - set(design['nets'])
    global_nets = sorted(n for n, pg in npages.items() if len(pg) > 1 and n not in POWER_NETS)
    assert not any(AUTO_NET_RX.match(n) for n in global_nets)
    assert 'NC' not in design['nets'] and 'NC' not in global_nets
    nc_refs = {r for r, _ in design['no_connect_pins']}
    assert nc_refs <= set(parts), nc_refs - set(parts)

    sheets = []
    for pno in range(1, 32):
        page = doc[pno - 1]
        name, builder = SHEETS[pno]
        insts = by_page.get(pno, [])
        names = {i['inst'] for i in insts}
        pos = instance_positions(page, names)
        title = page_title(page) or 'Cover'
        units = {}
        for i in insts:
            if i['unit'] is not None:
                units.setdefault(i['ref'], []).append(i['unit'])
        n_parts = len({i['ref'] for i in insts})
        sheets.append({
            'index': pno, 'pdf_page': pno, 'name': name, 'file': f'sheets/{name}.kicad_sch', 'title': title,
            'builder': builder,
            'paper': 'A2' if n_parts >= 90 else 'A3',
            'text_only': pno in TEXT_ONLY,
            'part_count': n_parts,
            'refdes': sorted({i['ref'] for i in insts}, key=natkey),
            'multi_unit': {r: sorted(u) for r, u in sorted(units.items())},
            'blocks': make_blocks(pno, sorted(names, key=natkey), pos, parts) if insts else [],
            'refdes_pos': {k: pos[k] for k in sorted(pos, key=natkey)},
            'no_pdf_position': sorted(names - set(pos), key=natkey),
            'local_net_count': sum(1 for n, pg in npages.items() if pg == [pno]),
            'global_nets': [n for n in global_nets if pno in npages[n]],
            'power_nets': [n for n in power if pno in npages[n]],
            'notes': TEXT_ONLY.get(pno, ''),
        })

    # self-check: every (ref, section) placed on exactly one sheet, matching design.json
    seen = {}
    for s in sheets:
        for b in s['blocks']:
            for i in b['refdes']:
                assert i not in seen, i
                seen[i] = s['pdf_page']
    want = {}
    for ref, p in parts.items():
        for sec in p['sections']:
            want[ref + sec['label'] if len(p['sections']) > 1 else ref] = sec['page']
    assert seen == want, (set(want) ^ set(seen))
    assert {r for s in sheets for r in s['refdes']} == set(parts)
    assert sum(s['part_count'] for s in sheets) == len(parts) + sum(len({x['page'] for x in p['sections']}) - 1
                                                                  for p in parts.values())

    plan = {
        'generated_by': 'tools/a3_sheet_plan.py',
        'source_pdf': 'MIMXRT1180-EVK-DESIGNFILE-RevC4/Schematic/SPF-50577_c4.pdf',
        'page_mapping': 'PDF page N == OrCAD pageN (P_PATH in pstxprt.dat); verified: every refdes text found on '
                        'the PDF page its P_PATH names.',
        'coordinates': 'blocks[].approx_region and refdes_pos are normalized [0..1] on the landscape PDF page, '
                       'origin top-left, x right, y down. refdes_pos = centre of the refdes text (near the symbol '
                       'body); multi-unit instances are keyed refdes+unit letter (U6A..U6K).',
        'hierarchy': {
            'root': 'MIMXRT1180-EVK.kicad_sch (coordinator-owned), flat: one hierarchical sheet symbol per entry '
                    'in sheets[], no sheet pins (all inter-sheet connectivity is global labels / power symbols).',
            'grid': '6 columns x 6 rows, in pdf_page order, left-to-right then top-to-bottom; symbol 40 x 20 mm, '
                    'pitch 50 x 30 mm, origin (25.4, 38.1) mm on an A3 root page.',
            'sheet_symbol_fields': 'Sheetname = sheets[].name, Sheetfile = sheets[].file',
            'page_numbers': 'root = "1", Cover (pdf_page 1) = "C", every other sub-sheet = str(pdf_page) '
                            '(coordinator decision).',
        },
        'builders': {b: {'pages': [s['pdf_page'] for s in sheets if s['builder'] == b],
                         'parts': sum(s['part_count'] for s in sheets if s['builder'] == b)}
                     for b in ('A5', 'A6', 'A7')},
        'connection_rules': {
            'source_of_truth': 'design.json nets. Connectivity is by net name only; no wires are required.',
            'net_name': 'Use the KiCad-safe name: design.json net_name_map[name] if present, else the name as is.',
            'power_symbols': {
                'rule': 'A pin on a net listed in power_nets gets a KiCad power symbol (global) whose Value '
                        '= net name, placed at the pin end. Never also put a label on that pin.',
                'symbol': 'Generic power-flag style symbol from the project library or power:VCC/power:GND '
                          'renamed via Value. In KiCad 10 the power symbol Value defines the net name. Use a GND '
                          '(down-pointing) shape for names containing GND, a VCC (up-pointing) shape otherwise.',
                'power_nets': power,
            },
            'global_labels': {
                'rule': 'Named nets (not in power_nets) present on more than one sheet: a global label with the '
                        'net name at every pin of that net. Shape: bidirectional (KiCad "bidirectional"); '
                        'enable intersheet references (default on).',
                'count': len(global_nets),
                'list': global_nets,
            },
            'local_labels': 'Every other net (single-sheet named nets and OrCAD auto names N########): a local '
                            'label with the exact net name at every pin. Auto-named nets keep their N######## '
                            'name so A8 can compare 1:1 (no auto-naming by KiCad).',
            'single_pin_nets': 'Still get their label (keeps the name; ERC warning accepted).',
            'unconnected_pins': 'No-connect flag at the pin end for (a) every (ref, pin) in design.json '
                                'no_connect_pins (the former OrCAD "NC" net, an export artefact: each is its own '
                                'single-pad net on the PCB) and (b) every chip pin that is in no design.json net.',
            'hierarchical_labels': 'Not used.',
            'self_check': 'A builder must assert per sheet: set of (ref,pin,net) it emitted == the design.json '
                          'nodes whose ref section lies on that sheet.',
        },
        'layout_rules': {
            'page_numbers': 'Root sheet = "1", Cover (pdf_page 1) = "C", every other sub-sheet = str(pdf_page).',
            'paper': 'Per sheet "paper" field: A3 landscape, A2 landscape for sheets with >= 90 parts. '
                     'PDF is A4 landscape (OrCAD size C); KiCad symbols need more room.',
            'grid': 'All symbol origins, pin ends, labels and no-connects on the 1.27 mm (50 mil) grid.',
            'placement': 'Map refdes_pos (fallback: centre of the block approx_region) to sheet coordinates: '
                         'x_mm = 15 + x * (W - 30), y_mm = 15 + y * (H - 45) (keeps clear of frame and title '
                         'block), snap to grid. Then resolve overlaps by shifting right/down inside the block '
                         'region, keeping at least 2.54 mm clearance between bodies including labels. Parts with '
                         'no_pdf_position: place in free space of their block.',
            'blocks': 'Optionally draw a graphic rectangle + text heading per block (best-effort likeness). '
                      'Blocks never affect connectivity.',
            'labels': 'Label/power-symbol anchor exactly on the pin end point, oriented away from the symbol '
                      'body (pin pointing left -> label justified to extend left, etc.). Text size 1.27 mm. '
                      'No wires needed.',
            'title_block': {'title': '<sheets[].title>', 'company': 'NXP', 'rev': 'C4', 'date': '2025-02-28',
                            'comment1': 'MIMXRT1180-EVK', 'comment2': 'SCH-50577, PDF: SPF-50577',
                            'comment3': 'PDF page <pdf_page> of 31'},
            'fields': 'Reference = refdes; Value = parts[ref].properties.bom.value if present else parts[ref].value; '
                      'Footprint from symbol_map.json (A4); hide all fields except Reference and Value.',
            'dnp': 'Parts with assy_opt == "DNP" are placed normally and get the KiCad DNP attribute '
                   '(symbol "(dnp yes)"); they stay in BOM and board netlist.',
            'multi_unit': 'Each unit (section n -> KiCad unit n, label A=1, B=2 ...) is placed on the sheet of '
                          'its pdf page (multi_unit field). Current cases: U6 A-E p5, F-I p6, J-K p7; U361 A-F '
                          'p24; U55 A-C p25; D28 A-B p28. Power pins that pstchip repeats in several sections '
                          '(U361 pins 7/14) follow A4 symbol: label every occurrence that exists in the symbol.',
            'text_only': 'text_only sheets carry only title block and text notes (notes field).',
        },
        'sheets': sheets,
    }
    json.dump(plan, open(OUT, 'w'), indent=1)
    print('sheets', len(sheets), 'builders', plan['builders'], 'global nets', len(global_nets), 'power', len(power))
    print('no position:', {s['pdf_page']: s['no_pdf_position'] for s in sheets if s['no_pdf_position']})


if __name__ == '__main__':
    sys.exit(main())
