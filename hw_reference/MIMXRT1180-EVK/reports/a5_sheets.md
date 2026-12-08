# A5 sheets (pages 1-10)

Driver: `tools/a5_build.py` (`python3 -I tools/a5_build.py all` = build + verify; verify groups 05+06+07 together, others alone, then all A5 sheets together; scratch in `/tmp/a5_verify`). Text content: `tools/a5_text.py` -> `data/text_pages.json`.

| sheet | paper | parts | pins checked | connectivity mismatches | ERC (alone) |
|---|---|---|---|---|---|
| 01_Cover | A3 | 0 | 0 | 0 | none (text) |
| 02_Block_Diagram | A3 | 0 | 0 | 0 | none (text) |
| 03_Main_Power | A3 | 68 | 159 | 0 | power_pin_not_driven 1 (error), isolated_pin_label 3 |
| 04_Power_Domain | A3 | 63 | 147 | 0 | pin_not_driven 1, power_pin_not_driven 6, isolated_pin_label 5 |
| 05+06+07 RT1180 | A2 | 93+130+131 | 1000 | 0 | pin_not_driven 2, power_pin_not_driven 12, isolated_pin_label 260 (U6 units A-K all placed, no missing_unit) |
| 08_SD_Card | A3 | 19 | 75 | 0 | power_pin_not_driven 3, isolated_pin_label 13 |
| 09_FlexSPI_Flash | A3 | 64 | 230 | 0 | power_pin_not_driven 3, isolated_pin_label 13 |
| 10_LPSPI_Flash | A3 | 10 | 26 | 0 | power_pin_not_driven 2, isolated_pin_label 4 |
| all A5 together | | 448 parts | 1637 | 0 | pin_not_driven 1 (U418 A, waiver), isolated_pin_label 232 (cross-sheet); no power_pin_not_driven |

ERC categories:
- `isolated_pin_label` (warning): the other end of a global net is on an A6/A7 sheet; disappears with the full project.
- `power_pin_not_driven` / `pin_not_driven` (error): input/power_in pins on nets that have no output-type pin (regulator pins are passive in the symbols, drivers on other sheets). Examples: U1 VIN, U4 IN/VOUT, U6 J14 and C13, U418 A. Not a connectivity problem; A8 may waive.
- Renders of every non-text sheet were inspected (A3 and A2): symbols do not overlap, labels sit on pin ends. Known cosmetic: dense label rows next to each other (U1 PG/SW, SW1) touch; parts the PDF placed far apart can end up in free space away from their block.

Fix loop 1 rebuild (after A4 symbol changes): per-sheet single runs still show power_pin_not_driven where the PWR_FLAG for that net sits on another sheet; the combined all-A5 run has none left.
