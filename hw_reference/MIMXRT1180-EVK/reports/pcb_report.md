# A1 PCB import report

Status: done. Reproduce with `tools/a1_run_all.sh` (import, stackup, footprint extraction), then `tools/a1_dump_nets.py`, `tools/a1_ipc_compare.py`, `tools/a1_drc.sh`.

## Import
- `tools/a1_import.sh`: `kicad-cli pcb import --report-format text` on `LAY-50577_C4.brd` (format auto-detected, "Allegro"), about 3 s. Log: `reports/a1_import_log.txt`.
- Result: 2206 footprints, 28305 tracks, 2622 vias, 172 zones. 6 copper layers: TOP (F.Cu), L2_GND_1 (In1), L3_INT_1 (In2), L4_PWR_1 (In3), L5_GND_2 (In4), BOTTOM (B.Cu). Layer names are the Allegro names, kept as user names.
- The import warns about zero-sized pads (pinned to 1 um on load) and padstack antipads; harmless.

## Stackup (source: STK-50577_C4.pdf, fab note by HaoBang, TU768)
The import produced NO stackup (only board thickness 1.6). `tools/a1_set_stackup.py` inserts it as text into the `.kicad_pcb` (pcbnew Python has no stackup API in this build). Set:

| Item | Thickness | Material / Er |
|---|---|---|
| F.Mask | 0.01 mm (assumed) | Solder Mask, 3.3 (assumed) |
| TOP Cu | 0.035 mm (0.5 oz + plating) | |
| prepreg | 3.48 mil | TU768 PP 3313, Er 4.15 |
| L2 Cu | 0.035 mm (1 oz) | |
| core | 3.94 mil | TU768 core 0.1 mm, Er 4.3 |
| L3 Cu | 0.035 mm | |
| dielectric | 5.19 + 43.3 + 5.19 mil | PP 1080x2 / core (no Cu) / PP 1080x2, Er 4.3 |
| L4 Cu | 0.035 mm | |
| core | 3.94 mil | Er 4.3 |
| L5 Cu | 0.035 mm | |
| prepreg | 3.48 mil | Er 4.15 |
| BOTTOM Cu | 0.035 mm | |
| B.Mask | 0.01 mm (assumed) | |

- Finish ENIG (from ODB fab layer note "BOTH SIDES ENIG"; not in the PDF).
- Board thickness set to 1.95 mm (sum). PDF finished 1.96 mm (77.15 mil), designed 2.0 mm; IPCD356 header says 78.32 mil (1.99 mm). Differences are fab tolerance; copper thicknesses (0.035 mm) and mask are assumptions.
- The "5.19 mil" for 1080*2 is read as the total for the two plies (consistent with finished thickness).
- Controlled impedance (not modeled): 50 ohm SE, 90/100 ohm diff on L1/L3/L6 per PDF.

## Footprints
- 2206 board footprints: 1739 have refdes (identical set to `design.json` parts), 467 have an empty refdes (Allegro non-component symbols: mechanical/graphic items) and map to `BOARDONLY_<hash>` footprints.
- The importer does NOT keep footprint names (all lib_ids were empty) and board Values were empty. Names were recovered from the source netlist: `pstxprt.dat` refdes -> primitive -> `pstchip.dat` `JEDEC_TYPE` (`tools/a1_fpmap.py`, `tools/a1_fpmap.json`). Board Values were filled from `pstchip.dat` `VALUE`.
- Unique footprints: **628** (one `.kicad_mod` each in `MIMXRT1180-EVK.pretty/`), 170 named by JEDEC_TYPE, 458 board-only (`BOARDONLY_<sha1[:8]>`, includes mechanical items).
- Uniqueness = identical pads and graphics after reset to origin, rotation 0, front side, ignoring uuids, ref/value text, nets, `fp_text` documentation labels, footprint keepout zones and User.N layer numbering (top/bottom import quirks).
- Renames/notes (`tools/a1_fp_assign.json`, key `notes`): 50 cases of same JEDEC_TYPE with different pad geometry get suffix `_2`, `_3`, ... (e.g. `0402_CC_2`); 4 cases with case-only differences in JEDEC_TYPE (e.g. `RC0402_25` vs `rc0402_25`) were merged to the majority spelling. Illegal filename characters would be mapped to `_` (none occurred). Names are case-sensitive but unique case-insensitively.
- Footprints are saved with Reference `REF**`, Value = footprint name. Representative is a front-side instance when one exists.
- All 2206 board footprints now have lib_id `MIMXRT1180-EVK:<name>` (refdes -> name map in `tools/a1_fp_assign.json`; use `data/pcb_nets.json` `footprints[ref].fpid`).
- Zero-sized pads are pinned to 1 um before saving (FootprintSave otherwise aborts).
- `fp-lib-table` created with nickname `MIMXRT1180-EVK` -> `${KIPRJMOD}/MIMXRT1180-EVK.pretty`.

## Nets (`data/pcb_nets.json`)
- `nets`: 1370 nets, 5193 pad connections; `footprints`: 1739 entries {fpid, value, side, x, y, rot} (mm, KiCad board coordinates; rot in degrees).
- 415 nets are Allegro auto names `N<digits>`; 123 are KiCad-generated `Net_<n>` single-pin nets (unconnected pins).

## IPC-D-356 comparison (`tools/a1_ipc_compare.py`, `reports/ipc356_compare.json`)
- Pin sets: 5193 pins in both, no pin missing either way.
- 1247 of 1248 IPC nets have an identical pin set in the board. The one difference is `N/C`: IPC lumps 123 unconnected pins into one net; the KiCad import gives each its own single-pin `Net_n`. No unexplained differences (asserted).
- Net names: IPC truncates names to 14 chars; 1080 board names match after truncation, the rest are the unnamed/N/C cases and long names.
- Bonus: board pin sets equal `data/design.json` nets: 1247 identical, the 123 single-pin nets only in the board; refdes sets are equal (1739).

## DRC (`reports/drc.json`, `reports/drc_summary.txt`; `kicad-cli pcb drc`, 2195 violations, 0 unconnected, 0 parity)
Board setup rules were not imported (KiCad defaults: track 0.2, via 0.5, drill 0.3, annular 0.1, clearance 0.2, zone clearance 0.5, edge 0.5), while the board is fine-pitch (0.127 mm tracks, 0.457 mm vias, 0.206 mm drills). Several rule types show exactly 199 hits; KiCad may cap listings, treat counts as lower bounds.

Import artifacts (rules not imported / library compare): clearance 499 (mostly zone clearance 0.5 vs 0.127 actual, and 0.178 vs 0.2), via_diameter 199, track_width 199, drill_out_of_range 199, hole_clearance 199, annular_width 33, starved_thermal 88, text_height 199 and silk_overlap 199 (silk text 0.787 mm vs 0.8 min), lib_footprint_mismatch 199 (board copies vs the new lib, after text/zone differences), padstack/padstack_invalid 40 each (zero-size NPTH pads in e.g. J134), silk_over_copper 37, silk_edge_clearance 19, copper_edge_clearance 24 (0.4976 vs 0.5), nonmirrored_text_on_back_layer 4.

Possibly genuine/need review: courtyards_overlap 9 (connector placement, e.g. J47), items_not_allowed 4 (tracks in footprint keepouts), via_dangling 5, copper_edge_clearance (a few may be real), and the clearance hits below the Allegro rules. Not fixed, per task. Fix path if wanted: set board design rules (min track 0.127, via 0.4572/0.2057, clearance 0.1778) and re-run DRC.

## Known limits
- Zones were imported as filled polygons; not refilled (a refill may change DRC).
- Net classes/design rules, differential pairs, and Allegro constraint manager data are not imported.
- Solder mask/paste, copper weights beyond the PDF, and mask thickness are assumptions.
- `MIMXRT1180-EVK.kicad_prl`/`.kicad_pro` were not created by A1.
- Board was saved with pcbnew after extraction (also normalises the zero-size pads to 1 um).

## Fix loop 1 (tickets A1-1 .. A1-4)
Scripts: `tools/a1_fix_rules.py` (`.kicad_pro` design rules + Default netclass, `.kicad_dru`), `tools/a1_fix_loop1.py` (board edits, pcbnew), both called at the end of `tools/a1_run_all.sh`; then `a1_dump_nets.py`, `a1_drc.sh`.
- A1-2: the 467 footprints without refdes are `board_only` and excluded from BOM and position files. Update PCB will not delete them.
- A1-1: rules set to the source fab minimums (clearance 0.1, track 0.08, via 0.35, through hole 0.2, annular 0.07, hole clearance/hole-to-hole 0.2, edge 0.25, text 0.75, spokes 1). Default netclass 0.1016 clearance, 0.127 track, via 0.4572/0.2032, diff pair 0.127/0.127. `.kicad_dru` has the U369 (0.08 mm) and In2 via-to-track (0.09 mm) rules with mm units. 5223 pad-local clearances cleared; 163 zone clearances 0.5 -> 0.1016 mm; zones not refilled.
- A1-3: DNP set on 357 footprints; values are taken from `data/symbol_map.json` at run time. Today symbol_map still holds the pstchip values (R41/R52/R54/R58/R59 `0.005`, R377 `75.0`, R768/R769 `10.0`), so 0 values changed. If A2 changes them, rerun `tools/a1_fix_loop1.py` and it applies them. Board footprint ids equal symbol_map `footprint` for all 1739 parts.
- A1-4 (USB shell pads 7/8 of J33, J53, J60, J68): the hole is a correct oval slot, 1.4986 x 0.8382 mm (pad 2.21 x 1.905 mm). It is not a round hole made too large. The source `L2_GND_1.art` plane outline has a cutout around each shell slot with radius 0.737 mm (arcs of radius 2901 x 1e-5 in), which is slightly smaller than the slot half-length 0.749 mm. So the plane copper touches the slot ends in the source; the antipad was not lost by the import. Documented, not changed. 20 `hole_clearance` errors remain (0.000 mm to GND on L2/L5; 0.02/0.06 mm to 5V_SYS on L4 for J60/J33).

### DRC before -> after (`reports/drc.json`, `drc_summary.txt`; 2195 -> 576 violations, 0 unconnected, 0 parity)
| Category | Before | After |
|---|---|---|
| clearance | 499 | 0 |
| via_diameter, track_width, drill_out_of_range | 199 each | 0 |
| hole_clearance | 199 | 20 (A1-4, source) |
| starved_thermal | 88 | 0 |
| annular_width | 33 | 0 |
| copper_edge_clearance | 24 | 0 |
| text_height | 199 | 0 |
| silk_overlap | 199 | 199 (listing cap; source silkscreen, cosmetic) |
| lib_footprint_mismatch | 199 | 199 (listing cap; board copies differ from the library in text/keepouts; ignore) |
| padstack_invalid / padstack | 40 / 40 | 40 / 40 (zero-size NPTH pads, e.g. J134, from the source) |
| silk_over_copper / silk_edge_clearance | 37 / 19 | 37 / 19 (source artwork) |
| courtyards_overlap | 9 | 9 (placement-bound overlaps in the source, e.g. J47/J48) |
| via_dangling | 5 | 5 (source) |
| items_not_allowed | 4 | 4 (tracks in footprint keepouts, source) |
| nonmirrored_text_on_back_layer | 4 | 4 (source text) |
