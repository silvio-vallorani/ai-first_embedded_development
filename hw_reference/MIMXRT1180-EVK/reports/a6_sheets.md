# A6 sheets (pages 11-20)

Driver: `tools/a6_build.py` (build + verify each sheet alone + PDF render, run from `MIMXRT1180-EVK/`, `python3 -I`, ~4 min). Sheets built with sch_gen.py as of 2026-12-08. Each verified alone, so cross-sheet globals show as isolated labels.

| Sheet | pins | exp. nets | mismatches | ERC (severity/type: count) | readable |
|---|---|---|---|---|---|
| 11_SDRAM_HyperRAM | 237 | 107 | 0 | isolated 49, power_pin_not_driven 2, pin_not_driven 16 | yes |
| 12_DMIC | 78 | 18 | 0 | power_pin_not_driven 2, pin_to_pin 2 | yes |
| 13_SAI | 169 | 59 | 0 | isolated 10, power_pin_not_driven 4, pin_not_driven 1 | yes |
| 14_SPDIF | 58 | 23 | 0 | isolated 5, power_pin_not_driven 2 | yes |
| 15_PHY0_RMII_MII_ECAT0 | 227 | 77 | 0 | isolated 29, power_pin_not_driven 2 | yes |
| 16_PHY1_RGMII | 256 | 65 | 0 | isolated 9, power_pin_not_driven 3, pin_not_driven 2 | yes |
| 17_PHY2_RGMII | 238 | 63 | 0 | isolated 17, power_pin_not_driven 2, pin_not_driven 2 | yes |
| 18_PHY3_RGMII | 286 | 79 | 0 | isolated 26, power_pin_not_driven 2 | yes |
| 19_PHY4_RMII_MII_ECAT1 | 207 | 73 | 0 | isolated 29, power_pin_not_driven 2 | yes |
| 20_RGMII_MII_RMII_DC | 128 | 62 | 0 | isolated 17, power_pin_not_driven 3 | yes |

Fix loop 1 rerun (A4 symbol lib: power_out pins, overbar names; A5 sch_gen: project-wide PWR_FLAG rule, title-block keep-out, label stubs). Driver: `tools/a6_build.py`. 627 parts, all units placed. Each sheet verified alone.

## ERC notes
- `isolated_pin_label`: expected (cross-sheet globals).
- `power_pin_not_driven` (2-4 per sheet): the project-wide PWR_FLAG rule places flags only in the full project, so a single-sheet verify still reports power nets whose driver/flag lives elsewhere. Expect it to vanish in the full-project ERC (A8 to confirm).
- `pin_not_driven` (11 U14 inputs, 16/17 TXD2/3, 13 U369 SCLK): drivers are on RT1180 sheets.
- `pin_to_pin` 12_DMIC: U116/U117 and U118/U119 DATA outputs share a net (L/R-select pairs, as in the original). Needs ERC exclusion or pin-type change (A4/A8).

## Readability (all 10 PDFs rendered and inspected)
- 16_PHY1: C908 is now clear of the title block. Overbar names render with overlines (U27 INT/PME, U14/U16 CAS/RAS/WE/CS, U369 CS/GPIO, U15 RESET/CK/CS).
- Supply labels on IC top edges are rotated and legible. No stacked symbols, nothing off-sheet, DNP crossed, labels on pins with stubs.
- Layout is spread out, not PDF-like (documented limit).

## Tickets for sch_gen.py
None open.
