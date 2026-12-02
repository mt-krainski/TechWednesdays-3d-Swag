"""Coaster with a raised rim and the logo inlaid flush in the floor."""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model, extrude

INFO = dict(id="coaster", title="Coaster", category="trinkets", colorways=("two", "four"),
            summary="92 x 92 x 4 mm. 1 mm rim, 73 mm logo flush in the 3 mm floor.")
SIZE, FLOOR, RIM_H, RIM_W = 92.0, brand.BODY_THICK, 1.0, 4.0


def build():
    outer = shapes.notched_rect(SIZE, SIZE, 4.0)
    m = Model("coaster", outer, FLOOR, title=INFO["title"])
    m.add(extrude(outer - shapes.notched_rect(SIZE - 2 * RIM_W, SIZE - 2 * RIM_W).translate([RIM_W, RIM_W]), FLOOR, FLOOR + RIM_H))
    return recipes.inlay_logo(m, logo.layers(scale=0.07, style="true").centred_at(SIZE / 2, SIZE / 2), z=FLOOR)
