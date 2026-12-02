"""Shopping-cart token the size of a Canadian one-dollar coin (26.5 mm), with a handle for a key ring."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="cart-coin", title="Cart coin", category="trinkets", colorways=("two", "four"),
            summary="Loonie-sized disc, 2 mm thick, logo inlaid flush so the thickness stays even.")
DIAMETER, THICKNESS = 26.5, 2.0


def build():
    outline = shapes.circle(DIAMETER / 2) + shapes.rect(-6, 10, 6, 25) - shapes.rect(-2.5, 17.5, 2.5, 22.5)
    m = Model("cart-coin", outline, THICKNESS, title=INFO["title"])
    return recipes.inlay_logo(m, logo.layers(scale=0.018, style="chunky").centred_at(0, 0))
