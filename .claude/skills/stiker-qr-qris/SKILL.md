---
name: stiker-qr-qris
description: Template for QRIS payment stickers on self-service laundry machines (LaundryTown red/white design). Use it when the user wants QR payment stickers for washers/dryers made, redesigned or rebranded, gives a sticker PDF with QRIS codes (e.g. "Stiker QR Harga ..."), or asks for price labels (WASH / DRY / EXTRA DRY) or a sticker preview JPG for a manager. Rebuilds an A3 kiss-cut print PDF from the source file's real QR codes, checks that every machine keeps its own QR, and renders a JPG preview.
---

# Stiker QR QRIS: laundry machine template

Builds a ready-to-print A3 sheet (vinyl glossy, kiss cut) of **QRIS payment stickers for each machine** plus **price labels**, in the approved LaundryTown red/white design. The user works in Indonesian, so reply in Indonesian.

## Hard rule: 1 machine = 1 QR
Never generate, guess or reuse QR content. Every QR comes **from the source file the user sends**. It is decoded, checked (QRIS CRC), redrawn as a vector with the same payload, then **verified again by scanning the output** (`verify_qr.py` must print `matched N of N` for every QR in the source). If it fails, do not send the file.

Machine numbering (`build_any.py`): each sticker box gets the QR inside it. Machines are numbered within each kind (WASH / DRY) by the merchant-name suffix in the QRIS payload (field 59). No suffix comes first. If the box has text like "WASH-2", it must agree, or the build stops. Seen so far:

| Outlet | Machines | Merchant names in the QRIS payload |
|---|---|---|
| Dasana 1 | 10 WASH + 10 DRY | `LAUNDRYTOWN DASANA 1`, `…1-01`…`…1-19` |
| Daxen | 3 + 3 | `Laundry Town`, `… 01`…`… 05` |
| Binong Permai | 5 + 5 | `LAUNDRYTOWN BINONG P`, `… P 1`…`P 9` |
| Coin Binong Permai | 7 + 7 | `LAUNDRYTOWN COIN BINONG`, `… 1`…`13` |

The build prints the `WASH-n <- merchant` mapping. For a new outlet, still compare it with the WASH-n / DRY-n labels printed in the source render (outlined text may not be readable) before sending.

## Quick run
```bash
SK=.claude/skills/stiker-qr-qris/scripts
$SK/run.sh SOURCE.pdf WORKDIR "LAUNDRYTOWN COIN DASANA 1" [logo.png] ["LaundryTown Coin Dasana 1"]
```
- Output: `WORKDIR/stiker_qr.pdf` (same pages and imposition as the source, with red cut lines) and `WORKDIR/preview.jpg` (for the manager: no cut lines, with a title and sizes).
- Several outlets at once: run once per file, with its own outlet name. Name the results `Stiker_QR_LaundryTown_<Outlet>_CETAK_A3.pdf` and `Preview_Stiker_QR_LaundryTown_<Outlet>.jpg`.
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
  - DRY: card 154 pt (≈5.4 cm), QR ≈4.9 cm. The large dryer sticker (414×292) scales this up by its height (card ≈180 pt).
  - The user asked for the QR to be "agak diperkecil" (a bit smaller) than the first version. Don't make it bigger again.
- **Price slots:** white boxes with a pink dashed line and a dark-red shadow. 1 box on WASH, 4 boxes in the red right column on DRY.
- **Price labels:**
  - WASH: red band, Rp 10.000.
  - DRY 45 Min: dark-red band, Rp 10.000.
  - EXTRA DRY 15 Min: white band with red text, Rp 5.000.
  - Format "Rp 10.000" (no dot after Rp).
  - Kind, price and minutes are **taken from each source label** (e.g. Binong/Daxen: DRY Rp 10.000 with no minutes, no EXTRA DRY). Don't add 45 Min / EXTRA DRY where the source has none.
- **The design must not go past the cut line.** `BLEED = 0`, and everything is clipped to the cut shape (user request). If the printer asks for bleed, make a separate version by setting `BLEED` in `theme_red.py`, and explain the risk of a white edge.
- "Powered by Saku Laundry" from the old file has been removed.

## Imposition: copied from each source file
`build_any.py` reads the red cut outlines of the source and puts the new design in the same place and the same size, so the printer's kiss-cut setup still fits. Box types it recognises (pt, cut size; either orientation, a turned box is drawn rotated −90°):

| Type | Size | Seen in |
|---|---|---|
| WASH sticker | 258×286 (9.1×10.1 cm) | all |
| DRY sticker | 343×250 (12.1×8.8 cm) | Dasana, Daxen (turned) |
| Large DRY sticker | 414×292 (14.6×10.3 cm) | Binong, Coin Binong |
| Price label, large | 130.8×54.6 | all |
| Price label, small | 124.1×52 | Dasana, Binong, Coin Binong |

- An unknown size is reported (`! unknown box`) and skipped. Add it to `TYPES` and make the design fit it before sending.
- Title + printer notes (vinyl glossy, cutting sesuai line merah, 1 lembar A3, kisscut) go where the source had "Note:".
- The source's small vertical job texts ("wash 1-3 = LAUNDRY TOWN", "V LAUNDRYTOWN … >") are not copied.
- Cut lines are red CMYK 0/100/100/0, 0.75 pt.
- `layout.py:build()` is the old fixed Dasana-only layout (10+10). Keep it only as a helper library; use `build_any.py`.

## Files
- `scripts/run.sh`: the full pipeline.
- `scripts/build_any.py`: reads the source layout (boxes, QR, label texts, notes), numbers the machines, and draws the print PDF + preview.
- `scripts/decode_qr.py`: decode all QRs + CRC check + merchant names (also useful just to inspect a file).
- `scripts/verify_qr.py`: compares source vs output by position (exit 1 if it fails).
- `scripts/layout.py`: A3 imposition, vector QR helper (segno, EC level Q), QRIS mark, text helpers.
- `scripts/theme_red.py`: the red/white sticker designs (WASH, DRY, price labels). Change the look here.
- `scripts/preview_jpg.py`: old Dasana-only preview (`build_any.py` makes the preview now).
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
