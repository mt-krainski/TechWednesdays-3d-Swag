"""Cable wrap: wind the cable round the waist and snap the ends into the slits."""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="cable-wrap", title="Cable wrap", category="trinkets", colorways=("two", "four"),
            summary="72 x 28 x 3 mm bobbin with a slit and a 3.4 mm hole at each end for the cable.")


def build():
    r = shapes.rect
    outline = (shapes.notched_rect(72, 28) - r(14, 22, 58, 28.1) - r(14, -0.1, 58, 6)             # waist
               - r(6, 20, 8.2, 28.1) - r(5.4, 17, 8.8, 20.4)                                      # slit and hole, left end
               - r(63.8, -0.1, 66, 8) - r(63.2, 7.6, 66.6, 11))                                   # slit and hole, right end
    m = Model("cable-wrap", outline, brand.BODY_THICK, title=INFO["title"])
    return recipes.inlay_logo(m, logo.layers(scale=0.019, style="chunky").centred_at(36, 14))
