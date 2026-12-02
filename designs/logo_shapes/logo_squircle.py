from tw3d import shapes
from ._fob import CENTRES, fob

INFO = dict(id="logo-squircle", title="Logo squircle", category="logo_shapes", colorways=("two", "four"),
            summary="42 mm squircle, 3.2 mm thick, ring hole near the top edge.")


def build():
    return fob("logo-squircle", INFO["title"], shapes.squircle(21), (0, 16.0), 0, CENTRES)
