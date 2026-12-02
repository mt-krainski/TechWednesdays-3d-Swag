"""Phone stand: one piece, printed lying on its side, with the logo on the face that ends up on top."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="phone-stand", title="Phone stand", category="trinkets", colorways=("two", "four"),
            summary="60 x 48 mm side profile, 40 mm wide. The phone rests in a 13 mm channel and leans back 20 degrees.")
WIDTH = 40.0
PROFILE = [(0, 0), (60, 0), (60, 6), (39.6, 48.3), (33.4, 48.3), (18, 6), (5, 6), (5, 14), (0, 14)]   # side view, mm


def build():
    m = Model("phone-stand", shapes.polygon(PROFILE), WIDTH, title=INFO["title"])
    return recipes.inlay_logo(m, logo.layers(scale=0.02, style="chunky").at(27, 9))
