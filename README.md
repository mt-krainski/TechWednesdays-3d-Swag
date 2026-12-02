# Tech Wednesdays 3D kit

A shared base for 3D-printable Tech Wednesdays pieces: the logo stand, keychains and other giveaways, and the name tag. It exists so that anyone, or Claude on their behalf, can design a new piece that still looks like part of the family.

![Every design in the kit](docs/gallery/overview.png)

The kit has three parts:

- **Components** (`tw3d/`): the traced logo, the lettering, standard sizes and colours, and the tools that turn a design into a print file and a preview picture.
- **Designs** (`designs/`): one small Python file per piece, built from the components.
- **Principles** ([`docs/DESIGN_PRINCIPLES.md`](docs/DESIGN_PRINCIPLES.md)): the rules that keep everything uniform.

## I just want a name tag

See [`designs/nametag/`](designs/nametag/README.md). Open [`designs/nametag/preview.html`](designs/nametag/preview.html) in a browser, type a name, and send the result to whoever prints for your chapter. The name tag is a fixed template: only the name changes.

## I just want to print something

Ready-to-print files are in [`prints/`](prints/), grouped by category. Each design comes as `<name>_two.3mf` (black and green) and `<name>_four.3mf` (black, green, red, blue). The stand also comes as `_luma` (green, black, white).

Open a file in Bambu Studio. It shows a "load geometry data only" notice, which is expected; every part arrives assigned to its filament slot.

| Slot | Filament |
|---|---|
| 1 | black |
| 2 | green |
| 3 | red (or white in files that use no red or blue) |
| 4 | blue |

## Quick start

```
pip install -r requirements.txt

python -m tw3d list                    # every design
python -m tw3d build keychain-tag      # print files and preview pictures in out/
python -m tw3d build coaster --colorway four --stl
python -m tw3d nametag SIMON           # a name tag in out/nametags/
python -m tw3d check                   # run the print checks on everything
```

Needs Python 3.10 or newer. Run the commands from the repository root.

## Designing a new piece

1. Read [`docs/DESIGN_PRINCIPLES.md`](docs/DESIGN_PRINCIPLES.md).
2. Copy the starter: `cp designs/_template.py designs/keychains/my_thing.py`.
3. Edit `INFO` and `build()`. A whole design is usually under twenty lines:

   ```python
   def build():
       plate = shapes.notched_rect(48, 34)
       tab, hole = recipes.ring_tab(cx=8, y=33)
       model = Model("my-thing", plate + tab - hole, brand.BODY, title="My thing")
       mark = logo.layers(width=40).centred_at(24, 17)
       return recipes.relief_logo(model, mark)
   ```

4. `python -m tw3d build my-thing`, look at the picture, and make `python -m tw3d check my-thing` pass.

**With Claude:** give Claude this repository (Claude Code reads `CLAUDE.md` on its own; in a chat, attach the zip) and describe what you want, for example "design a Tech Wednesdays bottle-opener keychain". [`CLAUDE.md`](CLAUDE.md) tells it which rules to follow and what to hand back.

## Catalogue

| Category | Designs |
|---|---|
| `stand` | `stand`, `stand-black-base` |
| `nametag` | `name-tag` (template) |
| `keychains` | `keychain-tag`, `key-w-cutout`, `key-wed-calendar`, `key-floppy-disk`, `key-hi-bubble`, `key-black-maple-leaf`, `logo-key-stacked` |
| `logo_shapes` | `logo-circle`, `logo-squircle`, `logo-hexagon`, `logo-pill`, `logo-cube` |
| `trinkets` | `cart-coin`, `cable-wrap`, `coaster`, `page-clip`, `phone-stand`, `decision-coin`, `pr-dice`, `stash-box` |

`python -m tw3d list` prints sizes and a one-line description of each. Pictures are in [`docs/gallery/`](docs/gallery/).

## Repository layout

```
tw3d/                 components
  brand.py              filaments, colourways, standard dimensions
  logo.py               the traced W and how to size it
  font.py               slab alphabet (names) and small pixel alphabet
  shapes.py             2D building blocks
  model.py              Model: body, relief, inlay, band, cut
  recipes.py            raised logo, flush logo, ring tab, cube faces
  checks.py             print checks
  export.py             3MF and STL writers
  preview.py            preview pictures
  data/logo.json        the tracing
designs/              one file per design
  stand/  keychains/  logo_shapes/  trinkets/
  nametag/              the name tag template, its guide, preview.html
  _template.py          starter for a new design
prints/               ready-to-print 3MF files (generated)
docs/                 design principles and gallery pictures (generated)
assets/logo/          the official mark the tracing comes from
tools/trace_logo.py   regenerates tw3d/data/logo.json
tests/                pytest suite
CLAUDE.md             instructions for Claude
```

`prints/`, `docs/gallery/` and `designs/nametag/preview.html` are generated. After changing a design or a component, refresh them:

```
python -m tw3d build-all
python -m tw3d nametag-page
```

## Printing notes

- Made for a Bambu Lab A1 with a 0.4 mm nozzle and 0.2 mm layers. Everything prints flat with no supports.
- Flat pieces only change colour in their top few layers.
- `logo-key-stacked`, `pr-dice` and `stash-box` are coloured by height. Print each on its own plate, or only with copies of itself, or the printer swaps filament on nearly every layer.
- `logo-cube` has colour on its sides and swaps on about 60 layers.
- If a slicer ignores the filament slots, build with `--stl` to get one STL per filament and assign them by hand.

## What is and is not verified

- Every design passes the automated checks in every colourway: valid closed solids, no overlapping parts, no zero-thickness skins, sitting on the bed, fits the plate. `pytest -q` runs them.
- The checks do not test fits. The stand slot, the stash-box lid, the cart coin and the cable-wrap slits should each be test-printed once before a batch.
- Not every design has been printed.

## Licence

No licence has been chosen yet. The Tech Wednesdays name and logo belong to Tech Wednesdays; ask the organisers before using them outside the community.
