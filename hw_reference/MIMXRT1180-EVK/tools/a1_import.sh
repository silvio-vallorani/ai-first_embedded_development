#!/bin/bash
# Reproducible import of Allegro .brd into KiCad PCB (A1).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$ROOT/../MIMXRT1180-EVK-DESIGNFILE-RevC4/Layout/LAY-50577_C4/LAY-50577_C4.brd"
OUT="$ROOT/MIMXRT1180-EVK.kicad_pcb"
kicad-cli pcb import --report-format text -o "$OUT" "$SRC" 2>&1 | tee "$ROOT/reports/a1_import_log.txt"
test -s "$OUT"
