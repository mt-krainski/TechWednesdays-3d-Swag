"""THE NAME TAG. This is a template: only the name changes. Do not restyle it per person.

Layout (mm), fixed for every name:

    +--------------------------------------------------+
    |  W                green band, 1/3 of the height  |   14
    +--------------------------------------------------+
    |                                                  |
    |              N A M E   (centred)                 |   28
    |                                                  |
    +--------------------------------------------------+
                           90

The name is set in the slab alphabet and sized automatically: as tall as LETTER_CAP unless the 80 mm box
width limits it first. Names of up to five letters all print at the cap; longer names get smaller.
"""
from tw3d import brand, font, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="name-tag", title="Name tag", category="nametag", colorways=("fixed",),
            summary="90 x 42 x 3.4 mm. Black tag, green band with the logo, raised white name. Takes a stick-on magnetic badge holder.")

TAG_W, TAG_H = 90.0, 42.0
BAND_H = 14.0                    # green strip across the top: one third of the height
SIDE_MARGIN = 5.0
BOX_W = TAG_W - 2 * SIDE_MARGIN  # the name's box
LETTER_CAP = 13.0                # tallest the letters ever get
LOGO_W = 15.6
LOGO_OFFSET_PX = 60              # wider than the mark's 40 px so the haze still prints at this size
THICKNESS = 2.0
H_BAND, H_NAME = brand.RELIEF_SHAPE, 1.0
READABLE_MM = 8.0                # below this a name is hard to read across a room: shorten it instead
MAX_LETTERS_AT_CAP = 5


def name_fit(name):
    """(letter height in mm, text width in mm) the template gives a name."""
    _, height, width = font.fit_slab(clean(name), BOX_W, LETTER_CAP)
    return height, width


def clean(name):
    name = " ".join(name.upper().split())
    bad = sorted(set(ch for ch in name if ch not in font.available_slab()))
    if bad:
        raise ValueError(f"no letter drawn yet for {' '.join(bad)!r}. Available: {font.available_slab().strip()} and space.")
    if not name:
        raise ValueError("the name is empty")
    return name


def build(name="MATT"):
    name = clean(name)
    outline = shapes.notched_rect(TAG_W, TAG_H)
    band = outline ^ shapes.rect(-1, TAG_H - BAND_H, TAG_W + 1, TAG_H + 1)
    body_h = TAG_H - BAND_H

    tag = Model("name-tag-" + name.lower().replace(" ", "-"), outline, THICKNESS, title=f"Name tag {name}", body_color="black")
    tag.relief(band, H_BAND, "green")

    mark = logo.layers(width=LOGO_W, style="chunky", offset_px=LOGO_OFFSET_PX)
    mark = mark.at(SIDE_MARGIN, TAG_H - BAND_H / 2 - mark.height / 2)
    tag.relief(mark.w, brand.RELIEF_LOGO, "black", z=THICKNESS + H_BAND)
    tag.relief(mark.haze, brand.RELIEF_HAZE, "white", z=THICKNESS + H_BAND)

    text, height, width = font.fit_slab(name, BOX_W, LETTER_CAP)
    tag.relief(text.translate([(TAG_W - width) / 2, (body_h - height) / 2]), H_NAME, "white")

    recipes.magnet_holder_outline(tag, TAG_W / 2, TAG_H / 2)
    tag.notes.update(name=name, letters=len(name.replace(" ", "")), letter_height_mm=height, name_width_mm=round(width, 1),
                     smallest_letter_detail_mm=round(height / 7, 2), readable=height >= READABLE_MM)
    return tag
