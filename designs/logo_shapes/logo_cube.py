"""A 20 mm cube with the logo in colour on all six faces.

Colour on the four sides means a filament swap on every layer the side logos span (about 60 layers). Printing
several cubes on one plate costs the same number of swaps as printing one.
"""
from manifold3d import Manifold

from tw3d import brand, logo, recipes
from tw3d.model import Model

INFO = dict(id="logo-cube", title="Logo cube 20 mm", category="logo_shapes", colorways=("two", "four"),
            summary="20 mm cube, logo 17.6 mm wide on every face. Many swaps: see the note in the file.")
SIZE = 20.0


def build():
    cube = Manifold.cube([SIZE, SIZE, SIZE])
    m = Model("logo-cube", solid=cube, thickness=SIZE, title=INFO["title"])
    mark = logo.layers(scale=0.0157, style="chunky").centred_at(SIZE / 2, SIZE / 2)
    recipes.inlay_logo(m, mark)                                              # top
    recipes.inlay_logo(m, mark.mirrored(SIZE / 2), face="bottom")            # underside
    for turns in range(4):                                                   # the four sides
        for section, role in ((mark.w, "logo"), (mark.left, "haze_l"), (mark.right, "haze_r")):
            m.inset(recipes.face_cutter(section, brand.SIDE_INLAY, SIZE, turns), role, limit=cube)
    return m
