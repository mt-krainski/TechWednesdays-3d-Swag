"""Logo stand: a plaque with the logo in relief that slots into a base and leans back 12 degrees."""
from manifold3d import Manifold

from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="stand", title="Logo stand", category="stand", order=1, colorways=("two", "four", "luma"),
            summary="Two flat prints: plaque 124 x 98 mm and base 124 x 45 x 10 mm. The plaque's tab drops into the slot.")

MARGIN, NOTCH = 10.0, 4.0
BACKER, H_HAZE, H_W = 3.0, 0.8, 1.6
TAB_W, TAB_H = 100.0, 7.0
BASE_D, BASE_H = 45.0, 10.0
LEAN = 12.0                                      # degrees from vertical
SLOT_T = BACKER + 2 * brand.SLOT_CLEARANCE       # slot thickness
SLOT_W = TAB_W + 0.6
SLOT_Y, SLOT_DEPTH = 15.0, 6.5


def build(base_color="base"):
    mark = logo.layers(scale=0.1, style="exact").at(MARGIN, MARGIN)
    pw, ph = mark.width + 2 * MARGIN, mark.height + 2 * MARGIN
    x0 = (pw - TAB_W) / 2
    tab = shapes.polygon([(x0, 0.01), (x0, -TAB_H + 1), (x0 + 1, -TAB_H), (x0 + TAB_W - 1, -TAB_H), (x0 + TAB_W, -TAB_H + 1), (x0 + TAB_W, 0.01)])
    plaque = Model("plaque", (shapes.notched_rect(pw, ph, NOTCH) + tab).translate([0, TAB_H]), BACKER, title="Stand plaque")
    recipes.relief_logo(plaque, mark.translate(0, TAB_H), H_W, H_HAZE)

    slot = Manifold.cube([SLOT_W, SLOT_T, SLOT_DEPTH + 5]).translate([-SLOT_W / 2, -SLOT_T / 2, -SLOT_DEPTH])
    slot = slot.rotate([-LEAN, 0, 0]).translate([pw / 2, SLOT_Y, BASE_H])
    base = Model("base", solid=shapes.notched_rect(pw, BASE_D, NOTCH).extrude(BASE_H) - slot, thickness=BASE_H, title="Stand base", body_color=base_color)
    return [plaque, base]
