"""Decision coin: SHIP IT on one face, NOPE on the other."""
from tw3d import brand, font, shapes
from tw3d.model import Model

INFO = dict(id="decision-coin", title="Decision coin", category="trinkets", colorways=("two", "four"),
            summary="38 mm coin, 3 mm thick, both faces inlaid. NOPE prints on the bed face.")
RADIUS = 19.0


def build():
    m = Model("decision-coin", shapes.circle(RADIUS), brand.BODY_THICK, title=INFO["title"])
    ring = shapes.ring(17.6, 16.4)
    ship, sw, _ = font.pixel_text("SHIP", 1.4)
    it, iw, ih = font.pixel_text("IT", 1.4)
    m.inlay(ship.translate([-sw / 2, 0.7]) + it.translate([-iw / 2, -0.7 - ih]), "logo")
    m.inlay(ring, "pop_b")
    nope, nw, nh = font.pixel_text("NOPE", 1.8)
    m.inlay(shapes.mirror_x(nope.translate([-nw / 2, -nh / 2])), "pop_a", face="bottom")
    m.inlay(ring, "pop_a", face="bottom")
    return m
