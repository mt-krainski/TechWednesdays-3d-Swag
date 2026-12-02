from tw3d import shapes
from ._fob import fob

INFO = dict(id="logo-pill", title="Logo pill", category="logo_shapes", colorways=("two", "four"),
            summary="54 x 30 mm pill, 3.2 mm thick, ring hole at one end.")


def build():
    return fob("logo-pill", INFO["title"], shapes.pill(54, 30), (-21.75, 0), 4.0, [c / 2 for c in range(-3, 4)])
