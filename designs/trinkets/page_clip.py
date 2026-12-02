"""Bookmark: a thin plate with a tongue that slides over the page."""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="page-clip", title="Bookmark / page clip", category="trinkets", colorways=("two", "four"),
            summary="26 x 78 x 1.2 mm. Three 0.8 mm slits free the tongue.")
THICKNESS = 1.2


def build():
    r = shapes.rect
    outline = shapes.notched_rect(26, 78) - r(5, 5, 5.8, 50) - r(20.2, 5, 21, 50) - r(5, 5, 21, 5.8)
    m = Model("page-clip", outline, THICKNESS, title=INFO["title"])
    return recipes.inlay_logo(m, logo.layers(scale=0.02, style="chunky").centred_at(13, 66), depth=brand.INLAY_THIN)
