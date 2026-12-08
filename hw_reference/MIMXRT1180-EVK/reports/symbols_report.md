# A4 symbols report

Script: `tools/a4_build_symbols.py` (`python3 -I`). Outputs: `MIMXRT1180-EVK.kicad_sym`, `data/symbol_map.json`. Asserts run on every execution.

## Counts
- symbols: 219 (one per pstchip primitive); refdes mapped: 1739; DNP: 357
- pins written: 1681; two-pin compact bodies (R/C/L/FB/D/LED): 115
- footprints: all 1739 `fpid` exist in `MIMXRT1180-EVK.pretty`; per-refdes footprint is in `symbol_map.json` (library Footprint field empty).

## Multi-unit
- `BAV99DW_SC70-6_IC_1.1_MM_480-78`: 2 units, unit N = pstchip section N = OrCAD section letter A,B (refdes: D28). Units also carry `unit_name`.
- `74LVC07APW_TSSOP14_IC_1.1MM_312`: 6 units, unit N = pstchip section N = OrCAD section letter A,B,C,D,E,F (refdes: U361). Units also carry `unit_name`.
- `NIOBE4_MINI_FBGA98_BGA98_0P5_7X`: 3 units, unit N = pstchip section N = OrCAD section letter A,B,C (refdes: U55). Units also carry `unit_name`.
- `RT1180-BGA289_BGA289_0P8_14X14_`: 11 units, unit N = pstchip section N = OrCAD section letter A,B,C,D,E,F,G,H,I,J,K (refdes: U6). Units also carry `unit_name`.

## Shared-pin decision
74LVC07 pins 14 (3V3) and 7 (GND) are listed by every section in pstchip. They are written in every unit at the same relative position (top / bottom). KiCad treats equal pin numbers across units as the same pin, so the netlist has one pin 14 / 7. Sheet builders: place the label/power symbol on that pin in any unit (all six is fine). No other chip has a pin number in more than one section; no duplicate number inside one unit.

## Pin electrical types / layout
INPUT->input, OUTPUT->output, BIDIRECTIONAL/INPUT_OUTPUT->bidirectional, POWER->power_in, UNSPEC->passive. Inputs left, outputs right; bidirectional/unspec pins balance between sides (natural sort by name for chips >40 pins, by number otherwise); power supply pins on top, GND/VSS pins on bottom (if >12 they move to the left / right side). 2.54 mm pitch, 2.54 mm pin length, 1.27 mm grid. Passives: stock-style bodies, pin names hidden, numbers shown; diodes put anode on top (pin 1 or 2 decided by name ANODE/A).

## Pin type overrides (A4-1, A4-2)
- `RTL8211FD-40P_QFN40_0P4_5X5MM_I` pin 30 `REG_OUT/LDO_OUT`: POWER -> POWER_OUT (RTL8211FDI REG_OUT/LDO_OUT (U27,U29,U34))
- `UM1750S-00_5P_SOT23-5_A_IC_1.25` pin 5 `OUT`: POWER -> POWER_OUT (UM1750S OUT LDO output (U3 VLDO_3V3, U5 NVCC_SD))
- `WM8962_BGA_49P_CUST_BGA49_0P5_3` pin A7 `CPVOUTN`: POWER -> POWER_OUT (WM8962 CPVOUTN charge-pump output (U369))
- `WM8962_BGA_49P_CUST_BGA49_0P5_3` pin A6 `CPVOUTP`: POWER -> POWER_OUT (WM8962 CPVOUTP charge-pump output (U369))
- `WM8962_BGA_49P_CUST_BGA49_0P5_3` pin C5 `VMIDC`: POWER -> POWER_OUT (WM8962 VMIDC mid-rail reference output (U369))
- `LM1117_FXD_SOT223_IC_1.8MM_315-` pin 2 `VOUT`: POWER -> POWER_OUT (LM1117 VOUT (U4))
- `S0T89_3P_SOT89_123_A_IC_1.6MM_3` pin 3 `VOUT`: POWER -> POWER_OUT (SOT89 regulator VOUT (U62, P3V3_SDA))
- `FT232RQ_QFN32_MC1320X_IC_1.05MM` pin 1 `VCCIO`: BIDIRECTIONAL -> POWER (FT232RQ VCCIO is a supply input (U72))
- U4 pin 4 TAB_VOUT deliberately left power_in (same net as pin 2; two power_out on one net = ERC error).

## Overbar conversion (A4-3)
42 pin records converted (one per chip pin/section), e.g. `R\E\S\E\T\` -> `~{RESET}`. Pin numbers untouched.
- `CON_67_FEMALE_RA_CON_67_0` pin 62: `A\L\E\R\T\` -> `~{ALERT}`
- `CON_67_FEMALE_RA_CON_67_0` pin 52: `P\E\R\S\T\0\` -> `~{PERST0}`
- `CON_67_FEMALE_RA_CON_67_0` pin 53: `C\L\K\R\E\Q\0\` -> `~{CLKREQ0}`
- `CON_67_FEMALE_RA_CON_67_0` pin 55: `P\E\W\A\K\E\0\` -> `~{PEWAKE0}`
- `CON_67_FEMALE_RA_CON_67_0` pin 21: `S\D\I\O\_\W\A\K\E\` -> `~{SDIO_WAKE}`
- `CON_67_FEMALE_RA_CON_67_0` pin 23: `S\D\I\O\_\R\S\T\` -> `~{SDIO_RST}`
- `CON_67_FEMALE_RA_CON_67_0` pin 20: `U\A\R\T\_\W\A\K\E\` -> `~{UART_WAKE}`
- `CON_67_FEMALE_RA_CON_67_0` pin 16: `L\E\D\2\` -> `~{LED2}`
- `CON_67_FEMALE_RA_CON_67_0` pin 6: `L\E\D\1\` -> `~{LED1}`
- `CON_67_FEMALE_RA_CON_67_0` pin 54: `W\_\D\I\S\A\B\L\E\2\` -> `~{W_DISABLE2}`
- `CON_67_FEMALE_RA_CON_67_0` pin 56: `W\_\D\I\S\A\B\L\E\1\` -> `~{W_DISABLE1}`
- `CON_67_FEMALE_RA_CON_67_0` pin 66: `P\E\R\S\T\1\` -> `~{PERST1}`
- `CON_67_FEMALE_RA_CON_67_0` pin 68: `C\L\K\R\E\Q\1\` -> `~{CLKREQ1}`
- `CON_67_FEMALE_RA_CON_67_0` pin 70: `P\E\W\A\K\E\1\` -> `~{PEWAKE1}`
- `25WP_8P_SO8-25X75-200_IC_` pin 1: `C\E\` -> `~{CE}`
- `25WP_8P_SO8-25X75-200_IC_` pin 3: `W\P\_IO2` -> `~{WP}_IO2`
- `25WP_8P_SO8-25X75-200_IC_` pin 7: `H\O\L\D\/R\E\S\E\T\_IO3` -> `~{HOLD}/~{RESET}_IO3`
- `TMUX136_UQFN10_UQFN10_0P5` pin 6: `E\N\` -> `~{EN}`
- `MT35X_TBGA24_PBGA24_1_6X8` pin C4: `DQ2/W\` -> `DQ2/~{W}`
- `MT35X_TBGA24_PBGA24_1_6X8` pin A4: `R\E\S\E\T\` -> `~{RESET}`
- `MT35X_TBGA24_PBGA24_1_6X8` pin C2: `S\` -> `~{S}`
- `FXLS8962AF_DFN10_DFN_10_0` pin 7: `S\P\I\_\C\S\/WAKE_UP` -> `~{SPI_CS}/WAKE_UP`
- `MX25L6406EM2I_SOP8_SO8-25` pin 1: `C\S\` -> `~{CS}`
- `MX25L6406EM2I_SOP8_SO8-25` pin 3: `W\P\` -> `~{WP}`
- `MX25L6406EM2I_SOP8_SO8-25` pin 7: `H\O\L\D\` -> `~{HOLD}`
- `W9825G6KH_54P_TSOPII_54_I` pin 16: `W\E\` -> `~{WE}`
- `W9825G6KH_54P_TSOPII_54_I` pin 17: `C\A\S\` -> `~{CAS}`
- `W9825G6KH_54P_TSOPII_54_I` pin 19: `C\S\` -> `~{CS}`
- `W9825G6KH_54P_TSOPII_54_I` pin 18: `R\A\S\` -> `~{RAS}`
- `W959D8NFYA5_TFBGA24_PBGA2` pin A4: `R\E\S\E\T\` -> `~{RESET}`
- `W959D8NFYA5_TFBGA24_PBGA2` pin B1: `C\K\` -> `~{CK}`
- `W959D8NFYA5_TFBGA24_PBGA2` pin A3: `C\S\` -> `~{CS}`
- `UM805_4P_SOT_143_IC_1.22M` pin 2: `R\E\S\E\T\` -> `~{RESET}`
- `UM805_4P_SOT_143_IC_1.22M` pin 3: `M\R\` -> `~{MR}`
- `RTL8211FD-40P_QFN40_0P4_5` pin 12: `P\H\Y\R\S\T\` -> `~{PHYRST}`
- `RTL8211FD-40P_QFN40_0P4_5` pin 31: `I\N\T\/P\M\E\` -> `~{INT}/~{PME}`
- `UM1750S-00_5P_SOT23-5_A_I` pin 3: `S\H\D\N\` -> `~{SHDN}`
- `SGM803_SOT23-3P_SOT-23_IC` pin 2: `R\E\S\E\T\` -> `~{RESET}`
- `WM8962_BGA_49P_CUST_BGA49` pin E3: `C\S\/GPIO6` -> `~{CS}/GPIO6`
- `NX5P3090UK_WLCSP12_WLCSP1` pin A2: `F\A\U\L\T\` -> `~{FAULT}`
- `SN74AVC8T245_TSSOP24_65MM` pin 22: `O\E\` -> `~{OE}`
- `74AVC4TD245BQ_DHVQFN16_DH` pin 9: `O\E\` -> `~{OE}`

## Body width (A4-4)
Units with left and right pins: width >= (longest left name + longest right name) * 1.27 mm + 2*1.016 + 2.54, rounded up to 2.54 mm (overbar markup not counted).

## Pin/pad mismatches (symbol pin number not a pad in the footprint)
- none

## Primitive -> symbol name mapping (only where the name changed)
- `CAP_NP_0402_CC_DISCRETE_0.55 MM` -> `CAP_NP_0402_CC_DISCRETE_0.55_MM`
- `BAV99DW_SC70-6_IC_1.1 MM_480-78` -> `BAV99DW_SC70-6_IC_1.1_MM_480-78`
- `RJ45_2 DUAL_LED_10P_CON_RJ45_10` -> `RJ45_2_DUAL_LED_10P_CON_RJ45_10`
- `BEAD_IND_0805_DISCRETE_1.05 MM_` -> `BEAD_IND_0805_DISCRETE_1.05_MM_`
- `MIC_POM_MIC_WM-63PR_IC_2.7 MM_5` -> `MIC_POM_MIC_WM-63PR_IC_2.7_MM_5`
- `NPN_SOT23_IC_1.11 MM_480-75158_` -> `NPN_SOT23_IC_1.11_MM_480-75158_`
- `PNP_SC_75_IC_0.9 MM_480-78465_M` -> `PNP_SC_75_IC_0.9_MM_480-78465_M`
- `RES_0402_CC_DISCRETE_0.45 MM_47` -> `RES_0402_CC_DISCRETE_0.45_MM_47`
- `RES_0402_CC_DISCRETE_0.4 MM_470` -> `RES_0402_CC_DISCRETE_0.4_MM_470`
- `RES_0402_CC_DISCRETE_0.4 MM_4_1` -> `RES_0402_CC_DISCRETE_0.4_MM_4_1`
- `RES_0402_CC_DISCRETE_0.40 MM_47` -> `RES_0402_CC_DISCRETE_0.40_MM_47`
- `RES_0402_CC_DISCRETE_0.45 MM__1` -> `RES_0402_CC_DISCRETE_0.45_MM__1`
- `RES_0402_CC_DISCRETE_0.40 MM__1` -> `RES_0402_CC_DISCRETE_0.40_MM__1`
- `RES_RC0402_25_DISCRETE_0.4 MM_4` -> `RES_RC0402_25_DISCRETE_0.4_MM_4`
- `RES_0402_CC_DISCRETE_0.40 MM__2` -> `RES_0402_CC_DISCRETE_0.40_MM__2`
- `RES_RC0402_25_DISCRETE_0.4 MM_1` -> `RES_RC0402_25_DISCRETE_0.4_MM_1`
- `RES_RC0603_OV_DISCRETE_0.55 MM_` -> `RES_RC0603_OV_DISCRETE_0.55_MM_`
- `RES_0402_CC_DISCRETE_0.40 MM__3` -> `RES_0402_CC_DISCRETE_0.40_MM__3`
- `RES_0402_CC_DISCRETE_0.4 MM_4_2` -> `RES_0402_CC_DISCRETE_0.4_MM_4_2`
- `RES_0402_CC_DISCRETE_0.4 MM_4_3` -> `RES_0402_CC_DISCRETE_0.4_MM_4_3`
- `RES_RC0402_25_DISCRETE_0.4 MM_2` -> `RES_RC0402_25_DISCRETE_0.4_MM_2`
- `RES_0402_CC_DISCRETE_0.40 MM__4` -> `RES_0402_CC_DISCRETE_0.40_MM__4`
- `RES_0402_CC_DISCRETE_0.40 MM__5` -> `RES_0402_CC_DISCRETE_0.40_MM__5`
- `RES_0402_CC_DISCRETE_0.4 MM_4_4` -> `RES_0402_CC_DISCRETE_0.4_MM_4_4`
- `RES_0402_CC_DISCRETE_0.40 MM__6` -> `RES_0402_CC_DISCRETE_0.40_MM__6`
- `RES_RC0402_25_DISCRETE_0.4 MM_3` -> `RES_RC0402_25_DISCRETE_0.4_MM_3`
- `RES_RC0402_25_DISCRETE_0.4 MM_5` -> `RES_RC0402_25_DISCRETE_0.4_MM_5`
- `RES_RC0402_25_DISCRETE_0.40 MM_` -> `RES_RC0402_25_DISCRETE_0.40_MM_`
- `RES_0402_CC_DISCRETE_0.40 MM__7` -> `RES_0402_CC_DISCRETE_0.40_MM__7`
- `RES_0402_CC_DISCRETE_0.40 MM__8` -> `RES_0402_CC_DISCRETE_0.40_MM__8`
- `RES_RC0402_25_DISCRETE_0.4 MM_6` -> `RES_RC0402_25_DISCRETE_0.4_MM_6`
- `RES_RC0402_25_DISCRETE_0.4 MM_7` -> `RES_RC0402_25_DISCRETE_0.4_MM_7`
- `RES_0402_CC_DISCRETE_0.40 MM__9` -> `RES_0402_CC_DISCRETE_0.40_MM__9`
- `RES_0402_CC_DISCRETE_0.40 MM_10` -> `RES_0402_CC_DISCRETE_0.40_MM_10`
- `RES_RC0603_OV_DISCRETE_0.55 M_1` -> `RES_RC0603_OV_DISCRETE_0.55_M_1`
- `RES_RC0805_OV_DISCRETE_0.6 MM_4` -> `RES_RC0805_OV_DISCRETE_0.6_MM_4`
- `RES_0402_CC_DISCRETE_0.40 MM_11` -> `RES_0402_CC_DISCRETE_0.40_MM_11`
- `RES_0402_CC_DISCRETE_0.40 MM_12` -> `RES_0402_CC_DISCRETE_0.40_MM_12`
- `RES_RC0805_OV_DISCRETE_0.7 MM_4` -> `RES_RC0805_OV_DISCRETE_0.7_MM_4`
- `RES_0402_CC_DISCRETE_0.4 MM_4_5` -> `RES_0402_CC_DISCRETE_0.4_MM_4_5`
- `RES_0402_CC_DISCRETE_0.4 MM_4_6` -> `RES_0402_CC_DISCRETE_0.4_MM_4_6`
- `RES_0402_CC_DISCRETE_0.40 MM_13` -> `RES_0402_CC_DISCRETE_0.40_MM_13`
- `RES_RC0402_25_DISCRETE_0.4 MM_8` -> `RES_RC0402_25_DISCRETE_0.4_MM_8`
- `RES_0402_CC_DISCRETE_0.4 MM_4_7` -> `RES_0402_CC_DISCRETE_0.4_MM_4_7`
- `RES_0402_CC_DISCRETE_0.4 MM_4_8` -> `RES_0402_CC_DISCRETE_0.4_MM_4_8`
- `RES_0402_CC_DISCRETE_0.45 MM__2` -> `RES_0402_CC_DISCRETE_0.45_MM__2`
- `T POINT R_TESTPOINT_35MIL_IC_0.` -> `T_POINT_R_TESTPOINT_35MIL_IC_0.`
- `TEST POINT L_TPAD_050_IC_0.1MM_` -> `TEST_POINT_L_TPAD_050_IC_0.1MM_`
- `100201_SO-1_SC-70_IC_1.1 MM_312` -> `100201_SO-1_SC-70_IC_1.1_MM_312`

## symbol_map.json notes for sheet builders
- `units[]` lists the units this refdes uses, `unit_number` = KiCad unit number; place each unit on the sheet given by `page`.
- Single-section parts: one unit, `unit_number` 1, `section_label` "".
- `primitive` = original pstchip name; `value` = chip VALUE (8 differ from BOM xlsx value); `fields` copied from BOM xlsx.
- `dnp` true when BOM_IGNORE=DNP.

## Known limits
- Library MPN/Manufacturer/AgilePN/Description are filled only when identical across all users; otherwise empty (instance level via symbol_map).
- Unit layout is functional, not pretty: pin groups follow type/name order, not the PDF arrangement. No pin alternate functions.
- Pin names containing `/` and spaces are kept verbatim.
