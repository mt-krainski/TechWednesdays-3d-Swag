from tw3d import shapes
from ._fob import CENTRES, fob

INFO = dict(id="logo-circle", title="Logo circle", category="logo_shapes", colorways=("two", "four"),
            summary="44 mm disc, 3.2 mm thick, ring hole near the top edge.")


def build():
    return fob("logo-circle", INFO["title"], shapes.circle(22, 160), (0, 17.25), 0, CENTRES)
