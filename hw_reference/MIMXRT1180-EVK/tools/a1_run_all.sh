#!/bin/bash
# Full reproducible A1 pipeline.
set -euo pipefail
T="$(cd "$(dirname "$0")" && pwd)"
PY=/home/svallorani/.local/share/kicad-mcp/KiCAD-MCP-Server/.venv/bin/python
python3 -I "$T/a1_fpmap.py"
"$T/a1_import.sh" > /dev/null
python3 "$T/a1_set_stackup.py"
$PY "$T/a1_extract_fp.py" 2>&1 | grep -v -e '^file:' -e '^line:' -e '^offset:' -e 'zero-sized pad'
# fix loop 1 (rules, board-only, clearances, DNP/values); then run tools/a1_dump_nets.py and tools/a1_drc.sh
python3 -I "$T/a1_fix_rules.py"
$PY "$T/a1_fix_loop1.py" 2>&1 | grep -v -e '^file:' -e '^line:' -e '^offset:' -e 'zero-sized pad'
