# Name tag

One name tag design for everyone. The tag never changes; only the name does.

![The name tag](../../docs/gallery/name-tag.png)

- **Size:** 90 × 42 × 3.4 mm, about 11 g.
- **Look:** black tag, green band across the top third with the Tech Wednesdays W, and the name raised in white.
- **Filaments:** black, green and white.
- **Attachment:** a stick-on magnetic badge holder (45 × 13 mm) on the back. A faint outline on the back shows where it goes.

## Try your name

Open [`preview.html`](preview.html) in a browser. It is a single file that works offline: download it, double-click it, type a name. It draws the tag from the same numbers as the 3D model and tells you how tall your letters will be.

## Get it printed

Pick whichever is easiest.

1. **Send the name.** In the previewer, press *Copy request* and send that line to whoever prints for your chapter.
2. **Make the file yourself.** With Python installed:
   ```
   pip install -r requirements.txt
   python -m tw3d nametag SIMON
   ```
   This writes `out/nametags/name-tag_simon.3mf` and a preview picture. Send the `.3mf`.
3. **Ask Claude.** Give Claude this repository and say "make me a Tech Wednesdays name tag for SIMON". `CLAUDE.md` tells it what to do.

## How names fit

The name sits in a box 80 mm wide. Letters are 13 mm tall unless the name is too long for that, in which case they shrink to fit.

| Letters | Example | Letter height |
|---|---|---|
| up to 5 | MATT, SIMON | 13 mm |
| 6 | NICOLE | 11.8 mm |
| 7 | MICHAEL | 9.3 mm |
| 8 | JENNIFER | 8.4 mm |
| 9 | ALEXANDER | 6.9 mm |

Under 8 mm the name gets hard to read across a room. If your name lands there, use a shorter form (ALEX, CHRIS) rather than a smaller one.

Available characters: A to Z, space and hyphen. Accented letters are not drawn yet; use the plain letter, or add the glyph to `tw3d/font.py`.

## Printing

- Print flat, face up, no supports, 0.2 mm layers.
- Filament slots: 1 black, 2 green, 3 white.
- Everything below 2 mm is black; colour changes happen only in the top seven layers.
- Stick the holder's adhesive plate inside the outline on the back and press firmly. On a textured plate, a drop of superglue helps.

## Changing the template

Change `tag.py` only when the tag should change for everyone, then run `python -m tw3d nametag-page` to refresh the previewer and `python -m tw3d build-all` to refresh the gallery. The layout numbers are at the top of the file.
