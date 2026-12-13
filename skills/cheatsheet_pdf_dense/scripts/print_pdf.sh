#!/usr/bin/env bash
set -euo pipefail
HTML="${1:?usage: print_pdf.sh sheet.html out.pdf}"
PDF="${2:?usage: print_pdf.sh sheet.html out.pdf}"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
HTML="$(cd "$(dirname "$HTML")" && pwd)/$(basename "$HTML")"
PDF="$(cd "$(dirname "$PDF")" 2>/dev/null && pwd || (mkdir -p "$(dirname "$PDF")" && cd "$(dirname "$PDF")" && pwd))/$(basename "$PDF")"
"$CHROME" --headless --disable-gpu --no-sandbox --no-pdf-header-footer \
  --virtual-time-budget=60000 \
  --user-data-dir="$(dirname "$PDF")/.chrome-profile" \
  --print-to-pdf="$PDF" "file://$HTML"
echo "pdf: $PDF"
