# A7 sheets (PDF pages 21-31)

Driver: `tools/a7_build.py` (build + verify + PDF render for all 11 A7 sheets; scratch `/tmp/claude-1000/s/174760661927/scratchpad/a7/`). Date 2026-12-08, fix loop 1 rerun (new symbol lib: power_out pins, overbar names; sch_gen: project-wide PWR_FLAG, page numbers, keep-out, label stubs, sheet 31 grid).

| Sheet | Parts | Units | Mismatches | ERC categories (single-sheet) | Readable (all 11 viewed) |
|---|---|---|---|---|---|
| 21_USB | 46 | - | 0 | power_pin_not_driven 5, isolated_pin_label 4 | yes |
| 22_CAN | 36 | - | 0 | pin_not_driven 2, power_pin_not_driven 3, isolated_pin_label 4 | yes |
| 23_M2_Socket | 77 | - | 0 | power_pin_not_driven 3, isolated_pin_label 27 | yes |
| 24_Boot | 50 | U361 A-F | 0 | power_pin_not_driven 6, isolated_pin_label 3 | yes |
| 25_MCU_Link | 135 | U55 A-C | 0 | power_pin_not_driven 4, isolated_pin_label 8, pin_to_pin 1 | yes |
| 26_Interface_JTAG | 86 | - | 0 | power_pin_not_driven 3, isolated_pin_label 23 | yes |
| 27_Audio_Extension | 8 | - | 0 | power_pin_not_driven 4, isolated_pin_label 23 | yes |
| 28_SINC_I3C | 34 | D28 A-B | 0 | pin_not_driven 1, power_pin_not_driven 3, isolated_pin_label 3 | yes |
| 29_Serial_to_USB | 19 | - | 0 | power_pin_not_driven 2 | yes |
| 30_MISC | 45 | - | 0 | power_pin_not_driven 3, isolated_pin_label 16 | yes |
| 31_Use_Case_Description | 0 | - | 0 | none | yes |

Checks: 22 D21/D22 pin names (CATHODE1, ANODES, CATHODE2) legible; 31 shows bordered table grid with text, but some text lines straddle grid lines (cosmetic).

## Notes / remaining tickets
1. power_pin_not_driven remains when a sheet is verified alone (PWR_FLAG is project-wide, one per net, on another sheet). Expect it to vanish in the whole-design ERC; A8 to confirm.
2. Sheet 31: text not centred in grid cells, some lines cross cell borders. Cosmetic.
3. pin_not_driven (22: 2, 28: 1) and pin_to_pin (25: 1) come from source netlist or cross-sheet effects; not traced, for A8.
