# A3 schematic architecture

Output: `data/sheet_plan.json`, made by `tools/a3_sheet_plan.py`. Run it with the KiCad MCP venv python, which has pymupdf:
`/home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python -I tools/a3_sheet_plan.py`.
Inputs: `data/design.json` (A2) and the PDF. The script checks its output with asserts.

Status: **done**.

## Page mapping

PDF page N is OrCAD `pageN` (the `P_PATH` in `pstxprt.dat`). This is checked, not assumed. Every refdes text was found on the PDF page that its `P_PATH` names. R2138 and R2139 print merged with their value (`R21380`), and the script handles that.

All 31 pages are A4 landscape (OrCAD size C) with a 90° /Rotate. The script maps coordinates through the page rotation matrix.

## Sheets

There are 31 sheets, one per PDF page. Pages 1, 2 and 31 hold no parts. They become text-only sheets, so KiCad sheet numbers stay equal to PDF page numbers. This keeps the PDF cross-references such as "(5)" meaningful.

| pdf | sheet | PDF title | builder | paper | parts | global nets | main functions |
|---|---|---|---|---|---|---|---|
| 1 | 01_Cover | Cover | A5 | A3 | 0 | 0 | text only (page index, notes, revision history) |
| 2 | 02_Block_Diagram | Block Diagram | A5 | A3 | 0 | 0 | text only |
| 3 | 03_Main_Power | Main Power | A5 | A3 | 68 | 5 | Input protection (barrel jack, reverse/over-voltage, 5V switch), 5V to 3.3V DCDC, mounting holes, ground TPs |
| 4 | 04_Power_Domain | Power Domain | A5 | A3 | 63 | 10 | 3V3 LDO for BBSM, 1V8 LDO + Flash VCC option, NVCC_SD LDO, SD power switch, buttons, user LED1/2 |
| 5 | 05_RT1180_Part1 | MIMXRT1180 Part1 | A5 | A2 | 93 | 4 | U6A-E: BBSM/SNVS, RTC crystal, AON/ADC/VREF, DCDC, GND, 24MHz crystal |
| 6 | 06_RT1180_Part2 | MIMXRT1180 Part2 | A5 | A2 | 130 | 190 | U6F-I: GPIO_AON, GPIO_SD_B1/FlexSPI, GPIO_AD, GPIO_B1/B2 banks, level shifters |
| 7 | 07_RT1180_Part3 | MIMXRT1180 Part3 | A5 | A2 | 131 | 135 | U6J-K: SEMC bank, USB PHY; ENET0/2/3/4 multiplex resistors |
| 8 | 08_SD_Card | SD Card | A5 | A3 | 19 | 13 | SD signal switches, SD socket |
| 9 | 09_FlexSPI_Flash | FLEXSPI Flash | A5 | A3 | 64 | 25 | FlexSPI1_A octal flash + muxes, FlexSPI1_B, flash daughter card |
| 10 | 10_LPSPI_Flash | LPSPI Flash | A5 | A3 | 10 | 4 | LPSPI flash |
| 11 | 11_SDRAM_HyperRAM | SDRAM_opt/HyperRAM | A6 | A3 | 58 | 83 | SDRAM, signal multiplex, HyperRAM |
| 12 | 12_DMIC | DMIC | A6 | A3 | 28 | 5 | Board DMICs, 8CH-DMIC extension |
| 13 | 13_SAI | SAI | A6 | A3 | 65 | 11 | Audio codec, headphone, speaker |
| 14 | 14_SPDIF | SPDIF | A6 | A3 | 25 | 5 | SPDIF coax in/out |
| 15 | 15_PHY0_RMII_MII_ECAT0 | PHY0_RMII/MII_ECAT0 | A6 | A3 | 86 | 35 | 10/100 PHY0 + RJ45, ESD, RMII/MII option resistors, EEPROM |
| 16 | 16_PHY1_RGMII | PHY1_RGMII | A6 | A3 | 89 | 21 | RTL8211FDI PHY, RJ45, ESD, 25MHz crystal, straps, level shift |
| 17 | 17_PHY2_RGMII | PHY2_RGMII | A6 | A3 | 75 | 20 | same as 16 (PHY2), TMUX136 switches |
| 18 | 18_PHY3_RGMII | PHY3_RGMII | A6 | A3 | 83 | 28 | same as 16 (PHY3), TMUX136 switches |
| 19 | 19_PHY4_RMII_MII_ECAT1 | PHY4_RMII/MII_ECAT1 | A6 | A3 | 79 | 33 | 10/100 PHY4 + RJ45, RMII/MII option resistors |
| 20 | 20_RGMII_MII_RMII_DC | RGMII/MII/RMII DC | A6 | A3 | 39 | 23 | ETH4 daughter-card connector |
| 21 | 21_USB | USB | A7 | A3 | 46 | 11 | USB OTG1/OTG2 connectors, ESD, VBUS power switches |
| 22 | 22_CAN | CAN | A7 | A3 | 36 | 5 | CAN1, CAN3 transceivers |
| 23 | 23_M2_Socket | M.2 SOCKET | A7 | A3 | 77 | 30 | M.2 Wi-Fi/BT socket, I2C shifter, UART/PCM level translators |
| 24 | 24_Boot | Boot | A7 | A3 | 50 | 14 | Boot switch, reset logic (U361A-F), ISP control |
| 25 | 25_MCU_Link | MCU-Link | A7 | A2 | 135 | 12 | LPC55S69 (U55A-C) debug probe: power, USB, debug buffers, HW straps |
| 26 | 26_Interface_JTAG | Interface/JTAG | A7 | A3 | 86 | 42 | JTAG/SWD, FlexIO header, Arduino & MC interface |
| 27 | 27_Audio_Extension | Audio Extension | A7 | A3 | 8 | 21 | Audio main/aux connectors |
| 28 | 28_SINC_I3C | SINC&I3C | A7 | A3 | 34 | 6 | SINC ADC (D28A/B), I3C gyro/accelerometer |
| 29 | 29_Serial_to_USB | Serial to USB | A7 | A3 | 19 | 3 | USB-UART bridge |
| 30 | 30_MISC | MISC | A7 | A3 | 45 | 22 | Accelerometer, I2C extension, user LED3-6, Mikroe Click |
| 31 | 31_Use_Case_Description | USE CASE DESCRIPTION | A7 | A3 | 0 | 0 | text only (PHY use-case option tables) |

Builder balance, by part instances per sheet:

| Builder | Pages | Part instances |
|---|---|---|
| A5 | 1-10 | 578 |
| A6 | 11-20 | 627 |
| A7 | 21-31 | 536 |

Each builder gets one contiguous group of related pages: power + MCU + memory, then audio + Ethernet, then I/O + debug. A5 has the fewest parts because it also writes the shared `tools/sch_gen.py` first, and its pages hold the 11 large RT1180 units.

## Hierarchy

- The root `MIMXRT1180-EVK.kicad_sch` is owned by the coordinator. It is flat and holds 31 hierarchical sheet symbols with no sheet pins.
- The sheet symbols sit in a grid: 6 columns, in PDF page order (left to right, then top to bottom). Each is 40 x 20 mm at a 50 x 30 mm pitch on an A3 root.
- Sheet name is `sheets[].name`. Sheet file is `sheets[].file` (`sheets/NN_Name.kicad_sch`).

## Connection rules (literal; full text in `sheet_plan.json` `connection_rules`)

- **Power symbols** cover the 72 nets in `power_nets`: GND, the RJ45 shell grounds, SINC_AGND and every supply rail. Each power symbol's Value is the net name. Use a GND shape for names containing GND and a VCC shape for the rest. A pin with a power symbol gets no label.
- **Global labels** cover the 374 named nets that appear on more than one sheet and are not power. The list is `connection_rules.global_labels.list`, and each sheet also has its own subset in `global_nets`.
- **Local labels** cover every other net. That includes the single-sheet named nets and the 415 OrCAD auto names `N########`. Auto names stay as they are, so A8 can compare nets 1:1. All auto-named nets are single-sheet; the script asserts this.
- Net names that are illegal in KiCad use `design.json` `net_name_map` (4 nets with `/`).
- No-connect flags go on every pin in `design.json` `no_connect_pins` (the former `NC` net) and on every chip pin that is in no net.
- Hierarchical labels and sheet pins are not used.
- Each builder self-checks that the (ref, pin, net) set it emits equals `design.json` for its sheet.

## Layout rules (full text in `layout_rules`)

- Paper is A3 landscape. Sheets with 90 or more parts use A2: pages 5, 6, 7 and 25.
- All placement is on the 1.27 mm grid.
- Placement uses `refdes_pos`, the normalized centre of each refdes text in the PDF: `x_mm = 15 + x*(W-30)`, `y_mm = 15 + y*(H-45)`. Snap to the grid, then shift to remove overlaps inside the block region.
- Labels and power symbols are anchored on the pin end, oriented away from the body. Text size is 1.27 mm. No wires are needed.
- Title block: title = PDF page title, company NXP, rev C4, date 2025-02-28. The comments hold the board name, the document numbers and "PDF page N of 31".
- DNP parts are placed and get the KiCad DNP attribute. They stay in the BOM and the netlist.
- Multi-unit parts: each unit goes on the sheet of its PDF page:
  - U6 A-E on page 5, F-I on page 6, J-K on page 7
  - U361 A-F on page 24
  - U55 A-C on page 25
  - D28 A-B on page 28
- Blocks: each sheet has `blocks[]` with a name, refdes and approximate region.
  - Boxed sections are named from the visual reading of each page.
  - Pages 16, 17 and 18 have no drawn boxes, so their parts are clustered around the nearest IC or connector and the block is named after it.
  - Blocks only guide placement. They have no effect on connectivity.

## Coverage

Coverage was checked against `design.json` by asserts in the script. All 1739 refdes and all 1757 sections are assigned, each section to exactly one sheet. That sheet equals the page in `design.json`. Every part has a PDF position.

## Decisions

1. Pages 1, 2 and 31 become text-only sheets, not skipped, so sheet numbers equal PDF page numbers.
2. All inter-sheet connectivity uses global labels and power symbols. No hierarchical pins are used, which keeps the sheets independent for three parallel builders.
3. The power-net list is explicit and chosen by hand, not by regex. Signals with voltage suffixes, such as `*_1V8` UART lines, `DCDC_3V3_PG` and `JTAG_VREF`, are labels.
4. The paper is larger than the PDF (A3/A2 instead of A4), because KiCad symbols from `pstchip` will be bigger than the OrCAD drawing.

## Coordinator decisions (resolved questions)

1. **Net `NC`.** It was an OrCAD export artefact: on the PCB each of these pins is its own single-pad net. A2 removed the net from `design.json` and listed its 123 pins in `no_connect_pins`. Those pins get no-connect flags, and `NC` is not a global net.
2. **Net `SENSOR_3V3`.** Exported names are kept. The 3.3 V rail stays `SENSOR_3V3` on every sheet.
3. **Page numbers.** Root = "1", Cover = "C", every other sheet = its PDF page number. This is in `layout_rules.page_numbers`.
4. **Script ownership.** I added `tools/a3_sheet_plan.py` because rule 4 requires generated files to come from a script, although PLAN.md does not list `tools/a3_*` under A3.
