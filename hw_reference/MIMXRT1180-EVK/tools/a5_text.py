#!/usr/bin/env python3
"""Generates data/text_pages.json: text items {text,x,y,size} (mm, top-left anchored) per text-only sheet, read by
sch_gen.build_sheet. 01 and 02 are curated from PDF pages 1-2 (page 2 has unreadable fonts) plus sheet_plan.json;
31 is extracted from PDF page 31 with its original layout (needs pymupdf).
Run: /home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python -I tools/a5_text.py"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(R, 'data/sheet_plan.json')))
sheets = plan['sheets']
items = {}

# ---- cover
c = [dict(text='MIMXRT1180-EVK', x=30, y=28, size=4),
     dict(text='NXP Semiconductors  -  Microcontroller Product Group, 6501 William Cannon Drive West, Austin, TX 78735-8598\n'
               'Document: SCH-50577, PDF: SPF-50577    Rev C4    Date 2025-02-28    Designer/Drawn by/Approved: Shawn Shi', x=30, y=38, size=1.27)]
idx = '\n'.join('Page %-2d  %s' % (s['pdf_page'], s['title']) for s in sheets)
c.append(dict(text='PAGE INDEX\n\n' + idx, x=30, y=55, size=1.27))
c.append(dict(text='NOTES\n\n'
              '1. Unless otherwise specified:\n   All resistors are in ohms, 1/16 Watt, 0402\n   All capacitors are in uF, 0402\n'
              '   All voltages are DC\n   All polarized capacitors are aluminum electrolytic\n'
              '2. Interrupted lines coded with the same letter or letter combinations are electrically connected.\n'
              '3. Device type number is for reference only. The number varies with the manufacturer.\n'
              '4. Special signal usage:\n   _B denotes Active-Low signal\n   <> or [] denotes vectored signals\n'
              '5. Interpret diagram in accordance with American National Standards Institute specifications,\n'
              '   current revision, with the exception of logic block symbology.\n\n'
              'This document contains information proprietary to NXP and shall not be used for engineering design,\n'
              'procurement or manufacture in whole or in part without the express written permission of NXP Semiconductors.',
              x=100, y=55, size=1.27))
rev = [('X1', '2021-07-06', 'Draft version'),
       ('A', '2021-11-15', 'Initial Release'),
       ('B', '2022-03-18', '1. Add one more GPIO interrupt button.\n2. Re-assign CANx_TX/CANx_RX to IOMUX without Boot mode config function.\n'
        '3. Consolidate MDC/MDIO of all 5 ethernet PHY using the same pinout.\n4. Add dedicated buffer for all system reset logic control.\n'
        '5. Replace audio codec chip WM8960 (to be EOL) with WM8962.\n6. Replace OCT Flash from MX25UM51345GXDI00 to MT35XU512ABA2G12-0AAT.'),
       ('C', '2023-03-17', '1. Changed HyperRAM from S27KL0642DPBHB020 to W957A8MFYA5K.\n2. Changed ADC VREF external option to VDD_1V8.\n'
        '3. Remove route of MCULINK TRG_RST to MCU JTAG_nTRST.\n4. Change ENET2&ENET3 signals to be enabled, so 5 ENET are available as default.\n'
        '5. Change HyperRAM to be enabled and disable SDRAM by default.\n6. Change ENET1_INT_B, ENET1_RST_B to 1V8 pullup.\n'
        '7. Enable the ISP Automatic Control using jumper setting instead of 0ohm resistors.\n'
        '8. Add jumper J105 for WIFI_WAKE_B_3V3 signal, default open.\n9. Populate R782, R783 and R778.'),
       ('C1', '2023-05-05', '1. Reserve 1pc RGMII/RMII connector for PHY daughter card extension.\n'
        '2. Reserve LPSPI option to enable new radio features/functionality.\n3. Replace EEprom with 24LC32A.'),
       ('C2', '2023-06-20', '1. Add level shifter for ENET1_INT_B/ENET3_INT_B, ENET1_RST_B/ENET3_RST_B.\n'
        '2. Correct PN from MIMXRT1189CVM8A to MIMXRT1189CVM8B.\n3. Assign SD1_VSELECT to GPIO_AD_34.\n'
        '4. Change DECAP over VDDA_1P8_IN to 1uF.'),
       ('C3', '2023-10-11', 'No layout change\n1. Replace HyperRAM with W956A8MBYA5K.\n2. Replace SINC ADC with AMC1106M05DWV.\n'
        '3. DNP R142 for ECAT_LINK.\n4. Change JP7 default setting to OPEN.'),
       ('C4', '2025-02-28', '1. Change RT1180 silicon from MIMXRT1189CVM8B to MIMXRT1189CVM8C.\n'
        '2. Add notes on Page15 & Page19, No POE function supported.')]
y = 140
c.append(dict(text='REVISION HISTORY  (Rev | Date | By Shawn Shi | Description; row order and C3/C2 split best-effort from the PDF)', x=30, y=y - 6, size=1.27))
for r, dt, desc in rev:
    c.append(dict(text='%s\n%s' % (r, dt), x=30, y=y, size=1.27))
    c.append(dict(text=desc, x=55, y=y, size=1.27))
    y += 2.5 + 2.1 * (desc.count('\n') + 1)  # KiCad multi-line pitch is ~2.0 mm at size 1.27
items['01_Cover'] = c

# ---- block diagram
b = [dict(text='BLOCK DIAGRAM (text version)\nMIMXRT1189CVM8C (U6) with its peripherals; PDF page 2 is a drawing, interfaces are listed here.', x=30, y=28, size=2)]
ifs = ('Interfaces shown on the PDF block diagram:\n  POWER\n  SEMC (SDRAM / HyperRAM)\n  FlexSPI (octal flash, flash daughter card)\n'
       '  SD0 / SDHC (SD card)\n  LPSPI / I2C\n  I2S, SPDIF, DMIC, SAI audio codec\n  I2C / INT / I3C, SINC\n'
       '  JTAG / MCU-Link\n  Arduino / FLEXIO\n  USB OTG1, USB OTG2\n  CANFD\n  MII / RMII, RGMII (5 Ethernet PHYs)\n'
       '  M.2 (SDIO / UART / I2S)\n  I/O, I2C / GPIO / I2S, CLK / DATA')
b.append(dict(text=ifs, x=30, y=45, size=1.27))
lines = []
for s in sheets:
    if s['text_only'] or not s['blocks']:
        continue
    lines.append('Page %d  %s' % (s['pdf_page'], s['title']))
    for bl in s['blocks']:
        lines.append('     - %s' % bl['name'])
half = (len(lines) + 1) // 2
b.append(dict(text='\n'.join(lines[:half]), x=130, y=45, size=1.27))
b.append(dict(text='\n'.join(lines[half:]), x=250, y=45, size=1.27))
items['02_Block_Diagram'] = b


def pdf_page_items(pno, W=420, H=297):
    """blocks of a PDF page, de-rotated, scaled onto the paper (frame letters/numbers and title block dropped)."""
    import pymupdf
    pdf = pymupdf.open(os.path.join(R, '..', plan['source_pdf']))
    pg = pdf[pno - 1]
    pw, ph = max(pg.rect.width, pg.rect.height), min(pg.rect.width, pg.rect.height)  # rotated page is landscape
    out = []
    for b in pg.get_text('blocks'):
        r = pymupdf.Rect(b[:4]) * pg.rotation_matrix
        r.normalize()
        t = b[4].rstrip()
        if len(t.replace('\n', '')) <= 2 or r.y0 < 40 or (r.y0 > 505 and r.x0 > 620):
            continue
        out.append(dict(text=t, x=round(15 + r.x0 / pw * (W - 30), 2), y=round(15 + r.y0 / ph * (H - 45), 2), size=1.27))
    return out


def pdf_page_lines(pno, W=420, H=297):
    """stroked lines/rectangles of a PDF page (table grid) as polylines {poly: [[x,y],...]} in mm, same mapping as text."""
    import pymupdf
    pdf = pymupdf.open(os.path.join(R, '..', plan['source_pdf']))
    pg = pdf[pno - 1]
    pw, ph = max(pg.rect.width, pg.rect.height), min(pg.rect.width, pg.rect.height)
    mp = lambda pt: [round(15 + pt.x / pw * (W - 30), 2), round(15 + pt.y / ph * (H - 45), 2)]
    out = []
    for dr in pg.get_drawings():
        if dr.get('fill') is not None or dr.get('width') is None:
            continue
        r = pymupdf.Rect(dr['rect']) * pg.rotation_matrix
        r.normalize()
        if r.x0 < 62 or r.x1 > 760 or r.y0 < 40 or r.y1 > 510 or (r.y1 > 505 and r.x1 > 620):
            continue  # frame, zone ticks, title block
        for it in dr['items']:
            if it[0] == 'l':
                out.append(dict(poly=[mp(it[1] * pg.rotation_matrix), mp(it[2] * pg.rotation_matrix)]))
            elif it[0] == 're':
                q = pymupdf.Rect(it[1]) * pg.rotation_matrix
                q.normalize()
                out.append(dict(poly=[mp(pymupdf.Point(a, b)) for a, b in
                                      ((q.x0, q.y0), (q.x1, q.y0), (q.x1, q.y1), (q.x0, q.y1), (q.x0, q.y0))]))
    return out


try:
    items['31_Use_Case_Description'] = [dict(text='USE CASE DESCRIPTION  (PDF page 31)', x=30, y=22, size=2.5)] + pdf_page_lines(31) + pdf_page_items(31)
except ImportError:
    assert os.path.exists(os.path.join(R, 'data/text_pages.json')), 'need pymupdf (KiCad MCP venv python) for sheet 31'
    items['31_Use_Case_Description'] = json.load(open(os.path.join(R, 'data/text_pages.json')))['31_Use_Case_Description']
json.dump(items, open(os.path.join(R, 'data/text_pages.json'), 'w'), indent=1)
for k, its in items.items():  # everything inside the frame (paper 420 x 297 mm)
    for t in its:
        if 'text' in t:
            n = t['text'].count('\n') + 1
            assert t['y'] + 2.1 * n < 297 - 15, (k, t['text'][:30], t['y'])
assert set(items) == {'01_Cover', '02_Block_Diagram', '31_Use_Case_Description'}
print('ok')
