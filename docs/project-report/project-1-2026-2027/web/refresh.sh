#!/usr/bin/env bash
# Redraw all figures from the raw results and rebuild the web report.   refresh.sh [site folder]
set -euo pipefail
export SOURCE_DATE_EPOCH=1797688800   # fixed date inside the PDF figures, so that unchanged figures stay identical
HERE=$(cd "$(dirname "$0")" && pwd); DATA="${VLA_ROOT:-$HOME/robotarm-vla}"; OUT="${1:-$DATA/report_web}"
"$DATA/plot-venv/bin/python" "$HERE/../../../../control/VlaRunner/report_figures.py" --data "$DATA" --out "$DATA/report_study/plots" | grep -v "^figure" || true
python3 "$HERE/build.py" --plots "$DATA/report_study/plots" --photos "$DATA/report_study/photos" --data "$DATA" --out "$OUT"
python3 "$HERE/layers_page.py" --data "$DATA" --out "$OUT"
python3 "$HERE/trace_page.py" --data "$DATA" --out "$OUT"
python3 "$HERE/activity_page.py" --data "$DATA" --out "$OUT"
