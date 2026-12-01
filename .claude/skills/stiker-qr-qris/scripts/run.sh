#!/usr/bin/env bash
# Usage: run.sh SOURCE_PDF WORKDIR "OUTLET NAME" [LOGO_PNG] ["Display Name"]
# Builds WORKDIR/stiker_qr.pdf (A3 print file) + WORKDIR/preview.jpg (manager preview), verifies QRs.
set -euo pipefail
SRC=$(realpath "$1"); WORK=$(mkdir -p "$2" && realpath "$2"); OUTLET="$3"
DIR=$(cd "$(dirname "$0")" && pwd)
LOGO="${4:-$DIR/../assets/logo-laundrytown.png}"; DISPLAY_NAME="${5:-}"
python3 -c "import pymupdf, zxingcpp, segno, fontTools, reportlab" 2>/dev/null || \
  pip install -q pymupdf zxing-cpp segno fonttools reportlab
if [ ! -f "$WORK/fonts/Inter-Black.ttf" ]; then
  mkdir -p "$WORK/fonts"
  python3 "$DIR/otf2ttf.py" "$WORK/fonts" Inter-Black Inter-BlackItalic Inter-ExtraBold Inter-ExtraBoldItalic Inter-Bold Inter-SemiBold Inter-Medium
fi
python3 "$DIR/decode_qr.py" "$SRC" "$WORK/qrs.json"
python3 "$DIR/prep_logo.py" "$LOGO" "$WORK/logo.png"
cd "$DIR"
export WORK OUTLET; [ -n "$DISPLAY_NAME" ] && export OUTLET_DISPLAY="$DISPLAY_NAME"
python3 theme_red.py "$WORK/stiker_qr.pdf"
python3 verify_qr.py "$SRC" "$WORK/stiker_qr.pdf"
python3 preview_jpg.py "$WORK/preview.pdf"
pdftoppm -r 300 -jpeg -jpegopt quality=92 -singlefile "$WORK/preview.pdf" "$WORK/preview"
echo "OK -> $WORK/stiker_qr.pdf  $WORK/preview.jpg"
