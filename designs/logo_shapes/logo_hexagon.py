from tw3d import shapes
from ._fob import CENTRES, fob

INFO = dict(id="logo-hexagon", title="Logo hexagon", category="logo_shapes", colorways=("two", "four"),
            summary="Hexagon 43 mm across and 50 mm tall, 3.2 mm thick, ring hole under the top corner.")


def build():
    return fob("logo-hexagon", INFO["title"], shapes.hexagon(25), (0, 19.0), 0, CENTRES)
