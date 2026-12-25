---
name: stiker-qr-qris
description: Template for QRIS payment stickers on self-service laundry machines (LaundryTown red/white design). Use it when the user wants QR payment stickers for washers/dryers made, redesigned or rebranded, gives a sticker PDF with QRIS codes (e.g. "Stiker QR Harga ..."), or asks for price labels (WASH / DRY / EXTRA DRY) or a sticker preview JPG for a manager. Rebuilds an A3 kiss-cut print PDF from the source file's real QR codes, checks that every machine keeps its own QR, and renders a JPG preview.
---

# Stiker QR QRIS: laundry machine template

Builds a ready-to-print A3 sheet (vinyl glossy, kiss cut) of **QRIS payment stickers for each machine** plus **price labels**, in the approved LaundryTown red/white design. The user works in Indonesian, so reply in Indonesian.

## Hard rule: 1 machine = 1 QR
Never generate, guess or reuse QR content. Every QR comes **from the source file the user sends**. It is decoded, checked (QRIS CRC), redrawn as a vector with the same payload, then **verified again by scanning the output** (`verify_qr.py` must print `matched 20 of 20`). If it fails, do not send the file.

Machine order (from the QRIS payload, field 59 merchant name) for outlet Dasana 1:
- `LAUNDRYTOWN DASANA 1` = WASH-1, `…1-01`…`…1-09` = WASH-2…10
- `…1-10`…`…1-19` = DRY-1…10

Check this convention against the source file's own labels (WASH-n/DRY-n printed next to each QR) for every new outlet. If it differs, fix the mapping in `layout.py` (the `PAY` block) before building.

## Quick run
```bash
SK=.claude/skills/stiker-qr-qris/scripts
$SK/run.sh SOURCE.pdf WORKDIR "LAUNDRYTOWN COIN DASANA 1" [logo.png] ["LaundryTown Coin Dasana 1"]
```
- Output: `WORKDIR/stiker_qr.pdf` (A3, 3 pages, with red cut lines) and `WORKDIR/preview.jpg` (for the manager: no cut lines, with a title and sizes).
- Put WORKDIR in the scratchpad. Send the results with SendUserFile.
- Default logo: `assets/logo-laundrytown.png` (the official logo from the user). A new logo is made transparent and cropped automatically (`prep_logo.py`).
- Dependencies are installed automatically: pymupdf, zxing-cpp, segno, fonttools, reportlab. Inter fonts (OTF) are converted to TTF in `WORKDIR/fonts`.

When the user only wants **to see an example first**, send `preview.jpg` only, and hold the PDF until they approve.

## Approved design (Dec 2026)
- **Colors:** red and white only, taken from the LaundryTown partition sticker.
  - Main red `#E01F27`, CMYK ≈ C0 M95 Y90 K0.
  - Dark red `#8E0B14` for waves and shadows.
  - Accent red `#D7141F` for red text.
  - White.
  - No blue, aqua or yellow.
- **Logo:** the official LaundryTown Coin logo (city skyline + "Coin"), placed on the **white header** at the top. Do not put it on red, because the logo is black and dark red.
- **Header to body:** separated by a dark-red wave, like the partition. The body is red.
- **Machine label:** red pill + white disc with the number ("WASH ①", "DRY ⑩"), top right.
- **QR:** black on a white card, with a dark-red shadow.
  - The QRIS logo (15 pt tall, enlarged at user request) and "Scan • Bayar • Mesin Jalan" go in white above the card.
  - **Keep about 5 mm between that text and the white card.** The user asked that they not touch.
- **QR size (after revision):**
  - WASH: card 128 pt (≈4.5 cm), QR ≈4 cm.
  - DRY: card 154 pt (≈5.4 cm), QR ≈4.9 cm.
  - The user asked for the QR to be "agak diperkecil" (a bit smaller) than the first version. Don't make it bigger again.
- **Price slots:** white boxes with a pink dashed line and a dark-red shadow. 1 box on WASH, 4 boxes in the red right column on DRY.
- **Price labels:**
  - WASH: red band, Rp 10.000.
  - DRY 45 Min: dark-red band, Rp 10.000.
  - EXTRA DRY 15 Min: white band with red text, Rp 5.000.
  - Format "Rp 10.000" (no dot after Rp).
- **The design must not go past the cut line.** `BLEED = 0`, and everything is clipped to the cut shape (user request). If the printer asks for bleed, make a separate version by setting `BLEED` in `theme_red.py`, and explain the risk of a white edge.
- "Powered by Saku Laundry" from the old file has been removed.

## Imposition (same as the source file, so the printer's kiss-cut setup still fits)
- **Page 1:**
  - WASH-1…9 in a 3×3 grid (258×286 pt ≈ 9.1×10.1 cm).
  - WASH-10 rotated −90°.
  - DRY-10 landscape (343×250 pt ≈ 12.1×8.8 cm).
- **Page 2:**
  - DRY-1…9 rotated −90°, in the order [7,4,1] / [8,5,2] / [9,6,3].
  - 6 price labels at the bottom.
- **Page 3:**
  - 10 WASH labels (130.8×54.6 pt).
  - 10 DRY + 10 EXTRA DRY labels (124.1×52 pt).
  - Printer notes: vinyl glossy, cutting along the red line, 1 sheet A3, kisscut.
- Cut lines are red CMYK 0/100/100/0, 0.75 pt. Coordinates are in `layout.py:build()`.
- The template assumes **10 WASH + 10 DRY**. For a different machine count, change `build()` (grid positions) and the 20-QR assert. Get positions from the source file (red cut lines) with pymupdf.

## Files
- `scripts/run.sh`: the full pipeline.
- `scripts/decode_qr.py`: decode all QRs + CRC check + merchant names (also useful just to inspect a file).
- `scripts/verify_qr.py`: compares source vs output by position (exit 1 if it fails).
- `scripts/layout.py`: A3 imposition, vector QR helper (segno, EC level Q), QRIS mark, text helpers.
- `scripts/theme_red.py`: the red/white sticker designs (WASH, DRY, price labels). Change the look here.
- `scripts/preview_jpg.py`: the preview page for the manager.
- `scripts/prep_logo.py`, `scripts/otf2ttf.py`: logo and font preparation.
- `assets/qris.json`: the vector QRIS mark (from the original file).
- `assets/logo-laundrytown.png`: the official logo.

## Workflow when the user asks for revisions
1. Change `theme_red.py` (or the layout).
2. Run `run.sh` again.
3. Look at the render yourself (pdftoppm a small crop, then Read).
4. Make sure the verify step passes.
5. Send the JPG/PDF.
6. Briefly report what changed, in sizes (cm/mm), plus the QR status.
