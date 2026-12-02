# Design principles

These rules are why a keychain, a coaster and a name tag made by different people still look like one family. Every number here lives in `tw3d/brand.py`; use the constant, not the number.

## 1. The logo is traced, never redrawn

The W comes from `tw3d.logo`, which holds an exact tracing of the official mark. It has three layers: the W, and two offset layers behind it.

- Ask for the logo by width: `logo.layers(width=40)`. The kit picks the most faithful version whose details still print.
- Never stretch, rotate, recolour or redraw it, and never rebuild it from rectangles of your own.
- Keep clear space around it: 1.5 mm from any outer edge, 2 mm inside a simple shape.
- Artwork on the bed face must be mirrored (`mark.mirrored(...)`), so it reads correctly when the print is turned over.

| Style | When the kit uses it | Offset layers |
|---|---|---|
| `exact` | logo about 94 mm wide or more (the stand) | exactly as drawn |
| `true` | about 47 mm wide or more | as drawn, snapped to a coarser grid |
| `chunky` | anything smaller | redrawn as plain shifts of the W, 40 to 80 px wide |

When even chunky layers would be thinner than 0.8 mm, use `logo.w_only()` and leave the offsets out.

## 2. Colour

Filaments are black, green, red, blue and white. Red stands in for the logo's pink.

Designs colour their parts by **role**, and a **colourway** turns roles into filaments. That is how one design gives a two-colour and a four-colour print.

| Role | Meaning | `two` | `four` | `luma` |
|---|---|---|---|---|
| `base` | the body | black | black | green |
| `logo` | the W | green | green | black |
| `haze_l` | left offset layer; detail that may vanish | black | red | white |
| `haze_r` | right offset layer; detail that may vanish | black | blue | white |
| `pop_a` | accent that must stay visible | green | red | white |
| `pop_b` | second such accent | green | blue | white |

- Use `haze_*` for anything that is allowed to merge into the body in the two-colour version, and `pop_*` for anything that must not.
- Filament slots are always in the order black, green, red, blue, white, skipping what a file does not use. Black is slot 1 and green is slot 2 in every file.
- Only the name tag names filaments directly, because it has one fixed look.

## 3. Shape language

- Pixel art: straight edges on a grid, no fillets, no chamfers.
- Rectangles get one 2 mm pixel taken out of each corner (`shapes.notched_rect`).
- Plain geometric outlines (circle, squircle, hexagon, pill) are fine when the logo is the only artwork.
- Pixels must touch along an edge, never only at a corner. `shapes.diagonal_pinches` must return 0.
- Grow outlines with `shapes.grow`, which keeps corners square.

## 4. Lettering

- **Slab** (`font.slab_text`, `font.fit_slab`) is the house alphabet, built the way the W is built. Use it for names and anything read from a distance. Its smallest detail is one seventh of the letter height.
- **Pixel** (`font.pixel_text`) is a small bitmap alphabet for short words on coins and labels. It only has the letters used so far.
- Aim for letters of at least 8 mm when the text must be read across a room.

## 5. Standard dimensions

| What | Value | Constant |
|---|---|---|
| Body of a flat keychain or tag | 2.4 mm | `BODY` |
| Body of something handled a lot | 3.0 mm | `BODY_THICK` |
| W raised above the body | 0.8 mm | `RELIEF_LOGO` |
| Offset layers raised | 0.4 mm | `RELIEF_HAZE` |
| Other raised shapes | 0.6 mm | `RELIEF_SHAPE` |
| Flush colour | 0.6 mm deep | `INLAY` |
| Flush colour in parts under 2 mm | 0.4 mm deep | `INLAY_THIN` |
| Colour in a vertical face | 0.8 mm deep | `SIDE_INLAY` |
| Narrowest coloured feature | 0.8 mm (0.9 preferred) | `MIN_FEATURE` |
| Key-ring hole | 5 mm square or 4.5 mm round | `RING_HOLE` |
| Material around a ring hole | 2.5 mm (2.0 at least) | `RING_WALL` |
| Part into slot | 0.2 mm clearance per side | `SLOT_CLEARANCE` |
| Lid lip into box | 0.25 mm per side | `LID_CLEARANCE` |

Every height is a multiple of the 0.2 mm layer.

## 6. Spend filament swaps carefully

On an AMS, every layer that contains more than one colour costs a swap. Design so that few layers do.

- **Flat pieces:** keep colour in the top few layers, as relief or a flush inlay. A raised logo needs colour changes in only four layers.
- **Chunky pieces:** colour by height with `Model.band`. One filament per band is one swap per band.
- **Do not colour vertical faces** unless the swaps are worth it. The 20 mm logo cube swaps on about 60 layers.
- **Sharing a plate:** pieces with the same body thickness share their colour layers, so they can print together for free. Pieces coloured by height should print on a plate of their own, or only with copies of themselves.
- Relief reads better than flush colour and costs the same. Use flush where the surface must stay flat or the part is handled a lot.

## 7. Printability

- Everything prints flat on the bed with no supports. Overhangs stay at 45 degrees or less; bridges stay short.
- The lowest point is at z = 0.
- **A cut must never end exactly on a face.** Make the cutter poke through. `Model.inlay`, `Model.cut`, `Model.recess` and `recipes.face_cutter` already do this. A cut that ends on a face leaves a zero-thickness skin that hides the pocket from the slicer.
- A part in the same filament as the body is never cut out and glued back; `Model` handles this per colourway.
- Fit-sensitive parts (slots, lids, coins that go into machines) need one test print before a batch.

## 8. Layout

- The most important element is the largest. On a name tag that is the name.
- The logo is a signature: clearly second, never competing.
- Let the content set the shape. Do not pick a rectangle first and then look for things to put in it.
- Large elements run edge to edge (a band, a panel) so that what remains is a clean rectangle.
- Use one alignment per piece.

## 9. Before you send anything to print

```
python -m tw3d check my-thing
python -m tw3d build my-thing
```

The check must report no problems, and you should look at the preview picture. It checks that every solid is valid and closed, that parts do not overlap, that there are no zero-thickness skins, that the piece sits on the bed and that it fits the plate.

## The name tag is not a starting point

`designs/nametag/tag.py` is a template with one variable: the name. Do not restyle it per person. If the template itself should change, change it once for everyone.
