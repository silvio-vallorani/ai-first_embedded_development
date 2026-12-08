#!/bin/bash
# DRC on the imported board -> reports/drc.json (+ drc_summary.txt via a1_drc_summary.py)
set -euo pipefail
R="$(cd "$(dirname "$0")/.." && pwd)"
kicad-cli pcb drc --format json --severity-all --units mm --all-track-errors -o "$R/reports/drc.json" "$R/MIMXRT1180-EVK.kicad_pcb"
python3 -I "$R/tools/a1_drc_summary.py"
