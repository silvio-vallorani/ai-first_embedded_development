# A2 parse report

Script: `tools/a2_parse.py` (stdlib only, `python3 -I tools/a2_parse.py`). Output: `data/design.json`. Asserts run on every execution.

## Counts
parts 1739 (1757 sections), chips 219, nets 1247 (1248 in pstxnet minus `NC`), no_connect_pins 123, net pins 5203 (5193 unique), pages 28 (of 31 PDF pages; pages 1, 2, 31 hold no parts), net_name_map 4, DNP parts 357.

## File formats
- `pstchip.dat`: `primitive 'NAME'; pin ... end_pin; body ... end_body; end_primitive;`. Pin key = pin name. `PIN_NUMBER='(a,b,...)'` is a tuple with one entry per section (gate); `0` = pin absent in that section. Chip `pins` here is expanded to one record per (number, section): `{number, name, type, section}`. `type` = BIDIRECTIONAL flag, else PINUSE (POWER/UNSPEC), else INPUT/OUTPUT/INPUT_OUTPUT from `*_LOAD`, else UNSPEC. Body: PART_NAME, JEDEC_TYPE (footprint hint), CLASS, HEIGHT, PART_NUMBER (agile PN), VALUE, TOL. Multi-section chips: RT1180 (11), 74LVC07 (6), NIOBE4 (3), BAV99DW (2). Pin names are not unique per number: several pins can share a name (e.g. 3V3, GND) and numbers can repeat across sections (power pins).
- `pstxprt.dat`: `PART_NAME REF 'primitive':` + part props (BOM_IGNORE, SILK, JUMPER_DEFAULT, ROOM), then one `SECTION_NUMBER n` block per section with instance path, `C_PATH`, `P_PATH` (`..:pageN_ins...` gives the OrCAD page number), `SECTION` label (A, B...). The primitive name doubles as package/footprint key (`package`); `jedec_type` is the chip body JEDEC_TYPE.
- `pstxnet.dat`: `NET_NAME 'name'`, then `NODE_NAME REF PIN` + instance path + `'pinname':;`. Pin numbers are taken from the NODE_NAME line.
- BOM: `BOM/SCH-50577_C4.xlsx` (rich: value, description, mfg, mfg PN, footprint, ASSY_NOTE) is stored in `parts[ref].properties.bom`; `Schematic/SCH-50577_C4.BOM` and `Schematic/SCH-50577_C4.xlsx` are cross-checked (same refdes set; their quantities group differently, e.g. C1 row 25 vs 22). xlsx read with zipfile (no openpyxl needed).

## Fields
`parts[ref]`: value (chip VALUE), part_name = package = xprt primitive, jedec_type, agile_pn (chip PART_NUMBER), assy_opt (BOM_IGNORE, e.g. DNP, else null), sheet_path, page/pages/page_title, sections [{n,label,page,instance}], properties.
Page = first section page; multi-section parts can span pages (`pages`). `pages[]` = {id (OrCAD page number = PDF page number assumed), orcad_id, title, part_count, refdes}. Titles are read from the DSN strings; UTF-16 titles are truncated at `/`, so they were extended from ASCII strings. Titles 11, 15, 19, 20, 26 are best-effort (20 may be `RGMII/MII/RMII DC...` truncated).

## Net-name mapping
Only 4 nets need it (all contain `/`): `PHY0_RXER/FXEN`, `PHY4_RXER/FXEN`, `PHY0_LED0_AD0/PMEB`, `PHY4_LED0_AD0/PMEB`. Rule: whitespace, `{ } / \ " ' % ;` and a leading `~` become `%HH` (hex ASCII); decode by replacing `%HH`. `nets` keys stay original; `net_name_map` = {original: safe}. `[` `]` `<` `>` `#` are left as is (`NAME[1]` is not bus syntax in KiCad; bus needs `[a..b]`). OrCAD auto names (N1234567) kept.

## Exceptions / checks
- Every net pin resolves to a part, a chip pin number, the matching section and pin name: 0 unresolved, 0 section mismatch, 0 name mismatch.
- BOM refdes == netlist refdes (1739 each, no mechanical exceptions; BH* mount holes are in both). Agile PNs identical.
- 10 repeated (ref,pin) entries in pstxnet, all U361 (74LVC07 power pins 14 and 7 repeated per gate, same net). Deduplicated in `nets`.
- No-connect pins: pstxnet lists only connected pins; netlist.log notes some No_connect properties ignored (pins were connected). Chip pins absent from every net are not listed in nets (check `chips` vs `nets` for NC pins).
- Netlist `BOM_IGNORE=' '` on Y3 and Y4 (blank) normalized to null.

## NC net
pstxnet contains a net `NC` with 123 pins on 14 sheets. It is an OrCAD export artifact: in the imported PCB each of those 123 pads sits on its own single-pad net (Net_1339, Net_1347, ...), none shared. So they are no-connect pins. The parser removes every net matching `^NC_?\d*$` (matched: `NC` only) from `nets` and lists its pins in top-level `no_connect_pins` [[refdes, pin], ...]; builders place no-connect flags on them (like chip pins that are in no net). Stats: `nc_net_names`, `no_connect_pins`; `net_pins` still counts the raw 5203.

## xlsx numeric cells (ticket A2-1)
Numeric xlsx cells are converted to shortest round-trip text (`num()`): `5.0000000000000001E-3` -> `0.005`, `75.0` -> `75`; shared-string cells are kept verbatim. Only R41, R52, R54, R58, R59 `properties.bom.value` changed (to `0.005`); no other xlsx field (description, mfg_pn, ...) held float text. An assert guards against float-text values.

## Known limits
- Titles of pages with `/` may be truncated. PDF-page = OrCAD page assumed.
- Part value is the chip VALUE; 8 parts differ from the BOM-xlsx value (see `properties.bom.value`). Prefer chip VALUE unless the architect says otherwise.
