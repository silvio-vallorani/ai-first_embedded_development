# MIMXRT1180-EVK Rev C4 → KiCad 10 clone — FROZEN PLAN

Status: **frozen 2026-12-08**, approved by owner. Changes only by owner approval; coordinator records them in "Change log" at the bottom.

## Goal

Create a KiCad 10 project that clones the official NXP MIMXRT1180-EVK Rev C4 design:

- PCB: imported from the Allegro `.brd` (KiCad 10 imports it natively).
- Schematic: rebuilt from the OrCAD netlist exports, BOM and PDF, because KiCad has no OrCAD `.DSN` importer.

Schematic fidelity: **Option A** (approved). Symbols are placed in roughly the PDF arrangement, one KiCad sheet per PDF page. Connectivity uses net labels, not drawn wires. Connectivity must match the original exactly; visual likeness is best-effort.

## Paths

| What | Path |
|---|---|
| Source (read-only, never write) | `MIMXRT1180-EVK-DESIGNFILE-RevC4/` |
| Source board | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Layout/LAY-50577_C4/LAY-50577_C4.brd` |
| Source netlist exports | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Schematic/allegro/pst{xnet,xprt,chip}.dat` |
| Source BOM | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Schematic/SCH-50577_C4.BOM`, `.../Schematic/SCH-50577_C4.xlsx`, `.../BOM/SCH-50577_C4.xlsx` |
| Source schematic PDF (31 pages) | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Schematic/SPF-50577_c4.pdf` |
| Source stackup | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Gerber/GRB-50577/STK-50577_C4.pdf` |
| Source board netlist (cross-check) | `MIMXRT1180-EVK-DESIGNFILE-RevC4/Gerber/GRB-50577/IPCD356.txt` |
| Output project | `MIMXRT1180-EVK/` |
| Project files | `MIMXRT1180-EVK/MIMXRT1180-EVK.{kicad_pro,kicad_pcb,kicad_sch}` |
| Footprint library | `MIMXRT1180-EVK/MIMXRT1180-EVK.pretty/` |
| Symbol library | `MIMXRT1180-EVK/MIMXRT1180-EVK.kicad_sym` |
| Sub-sheets | `MIMXRT1180-EVK/sheets/*.kicad_sch` |
| Shared data | `MIMXRT1180-EVK/data/` |
| Generator scripts | `MIMXRT1180-EVK/tools/` |
| Reports | `MIMXRT1180-EVK/reports/` |

Library nicknames in project lib tables: `MIMXRT1180-EVK` for both symbols and footprints.

## Agents

All agents run at **medium** effort. Reasoning roles use Opus 5.5, executors use Sonnet 5.5.

| # | Agent | Model | Starts | Job | Owns (only writes these) |
|---|---|---|---|---|---|
| 0 | Coordinator (main session) | Opus 5.5 | now | Skeleton, this plan, phase gates, merges, single owner of shared-data corrections | `PLAN.md`, top-level `.kicad_pro`, root `.kicad_sch`, lib tables |
| A1 | PCB importer | Sonnet 5.5 | Phase 1 | Import `.brd` with `kicad-cli pcb import`; set 6-layer stackup from `STK-50577_C4.pdf`; extract every board footprint into `.pretty`; run DRC; compare board nets vs `IPCD356.txt` | `MIMXRT1180-EVK.kicad_pcb`, `MIMXRT1180-EVK.pretty/`, `tools/a1_*`, `reports/pcb_report.md`, `data/pcb_nets.json` |
| A2 | Netlist/BOM parser | Sonnet 5.5 | Phase 1 | Parse `pstxnet/pstxprt/pstchip` + BOM files into canonical `design.json`; include a self-test | `tools/a2_*`, `data/design.json`, `reports/parse_report.md` |
| A3 | Schematic architect | Opus 5.5 | Phase 1 | Read all 31 PDF pages; map page → sheet name, refdes list, functional blocks, approximate placement order; define inter-sheet connection rules (global vs hierarchical labels, power symbols) | `data/sheet_plan.json`, `reports/ARCH.md` |
| A4 | Symbol builder | Sonnet 5.5 | Phase 2 | Build KiCad symbol library from `pstchip.dat` pin data; multi-unit split for large devices (RT1180 etc.); link `Footprint` field to A1's `.pretty` names | `MIMXRT1180-EVK.kicad_sym`, `tools/a4_*`, `data/symbol_map.json`, `reports/symbols_report.md` |
| A5 | Sheet builder 1 | Sonnet 5.5 | Phase 3 | Generate sheets assigned by `sheet_plan.json` (`builder: A5`) | `sheets/` files tagged A5, `tools/a5_*` |
| A6 | Sheet builder 2 | Sonnet 5.5 | Phase 3 | Same, `builder: A6` | `sheets/` files tagged A6, `tools/a6_*` |
| A7 | Sheet builder 3 | Sonnet 5.5 | Phase 3 | Same, `builder: A7` | `sheets/` files tagged A7, `tools/a7_*` |
| A8 | Verifier | Opus 5.5 | Phase 4 | ERC; schematic netlist vs `design.json` vs `pcb_nets.json`; dry-run Update-PCB-from-Schematic (refdes + footprint + net match); file fix tickets per sheet owner | `tools/a8_*`, `reports/verify_report.md`, `reports/tickets/*.md` |

A3 assigns each page to A5/A6/A7 in `sheet_plan.json`, balancing by part count (~10 pages each).

## Phases and gates

1. **Phase 1** — A1, A2, A3 in parallel.
2. **Phase 2** — A4 starts when A1 and A2 are done.
3. **Phase 3** — A5, A6, A7 start in parallel when A3 and A4 are done. A shared generator library, if useful, is written by A5 first in `tools/sch_gen.py` before A6/A7 start; otherwise each builder uses its own script.
4. **Phase 4** — A8 starts when A5, A6, A7 are done.
5. **Fix loop** — A8 tickets go to the owning sheet builder (or A4 for symbols, A1 for PCB). After fixes, A8 re-verifies. Maximum 2 loops; leftovers are reported to the owner.

The coordinator checks each gate: required output files exist and the agent's report states done.

## Rules

1. Never write inside `MIMXRT1180-EVK-DESIGNFILE-RevC4/`.
2. Each agent writes only the files it owns (table above). Shared data (`design.json`, `sheet_plan.json`, `symbol_map.json`, `pcb_nets.json`) is read-only for everyone but its owner. Errors found in it are reported to the coordinator, who routes the fix to the owner.
3. Refdes, net names and part values come from the source exports exactly. No renaming. Net names that are illegal in KiCad get a documented, reversible mapping in `design.json`.
4. Generated files must be produced by a script in `tools/`, so they can be regenerated. No hand edits of generated output.
5. Scripts that parse source files run with `python3 -I`.
6. Every parser or generator leaves one small assert-based self-check.
7. KiCad tools: `kicad-cli` (10.0.8) and pcbnew Python via `/home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python`. MCP servers `kicad` and `kicad-mcp-pro` may be used. `kicad-mcp-pro` is read-only.
8. Version control: GitButler (`but`) only. Each agent commits only its own files on its own branch named `a<N>-<role>` (e.g. `a1-pcb-import`). No push. No amending other agents' commits.
9. Each agent ends with a short report in `reports/` and a summary message: done / partial, what is left, known limits.

## Acceptance

- `MIMXRT1180-EVK.kicad_pcb` opens in KiCad 10 with all 2206 footprints, 6 copper layers, DRC report saved.
- Schematic: all parts from `design.json` placed exactly once (multi-unit parts: all units), ERC report saved.
- Netlist match: schematic nets equal `design.json` nets (0 unexplained differences).
- Update-PCB-from-Schematic dry run: every refdes matches a board footprint; differences listed and explained.

## Change log

- 2026-12-08: plan frozen. Option A fidelity chosen by owner.
- 2026-12-08: A1 delegated creation of `fp-lib-table` (single entry for its own `.pretty`).
- 2026-12-08: A3 also owns `tools/a3_*` (generator for `sheet_plan.json`, per rule 4).
- 2026-12-08: OrCAD net `NC` (123 pins) is an export artifact: on the PCB every pin is its own single-pad net. Those pins become no-connects (`design.json` `no_connect_pins`, owner A2); A3 regenerates `sheet_plan.json` without global label `NC`.
- 2026-12-08: Net names stay as exported even where the PDF shows a different alias (e.g. `SENSOR_3V3` drawn as `VDD_3V3`). Connectivity over look.
- 2026-12-08: Page numbers: root sheet = 1, cover sheet = "C", other sheets = their PDF page number.
- 2026-12-08: Superseded after A8 review (cover plotted last): root = "0", every sheet incl. cover = its PDF page number. Implemented in `sch_gen.build_root` (A5).
- 2026-12-08: Fix loop 1: A1 also edits the design-rules section of `.kicad_pro` and owns `MIMXRT1180-EVK.kicad_dru`. Ticket order: A1, A2 in parallel with A5 generator work; A4 after A2; A5/A6/A7 rebuild after A4+A5; then A8 re-verify.
- 2026-12-08: A8 owns the ERC-exclusions part of `.kicad_pro` (by-design waivers, generated by `tools/a8_erc_exclusions.py`).
