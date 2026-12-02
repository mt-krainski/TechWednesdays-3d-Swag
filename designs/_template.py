"""Copy this file to start a new design. Files whose names start with an underscore are not listed.

    cp designs/_template.py designs/keychains/my_thing.py
    python -m tw3d build my-thing          # print file + preview picture in out/
    python -m tw3d check my-thing

Read docs/DESIGN_PRINCIPLES.md first. The short version: take sizes from tw3d.brand, take the logo from
tw3d.logo, colour by role, keep colour in the top few layers, and make the check pass.
"""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(
    id="my-thing",                         # unique, lower-case, hyphens; becomes the file name
    title="My thing",
    category="keychains",                  # the folder it lives in
    colorways=("two", "four"),             # which colourways it offers
    summary="One line: size and what it is.",
)


def build():
    # 1. The outline: a simple shape, with a ring tab if it hangs on a key ring.
    plate = shapes.notched_rect(48, 34)
    tab, hole = recipes.ring_tab(cx=8, y=33)
    model = Model(INFO["id"], plate + tab - hole, brand.BODY, title=INFO["title"])

    # 2. The logo: ask for a width and let the kit pick the most faithful version that still prints.
    mark = logo.layers(width=40).centred_at(24, 17)

    # 3. Colour by role. relief_logo raises the W 0.8 mm and its offset layers 0.4 mm.
    return recipes.relief_logo(model, mark)
