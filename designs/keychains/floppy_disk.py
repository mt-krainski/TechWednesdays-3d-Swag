"""Floppy-disk keychain. The W is left in the body colour inside the label."""
from tw3d import brand, logo, shapes
from tw3d.model import Model

INFO = dict(id="key-floppy-disk", title="Key: floppy disk", category="keychains", colorways=("two", "four"),
            summary="40 x 40 x 3.6 mm. Raised shutter, flush label; the ring goes through the corner hole.")


def build():
    r = shapes.rect
    outline = shapes.polygon([(0, 0), (40, 0), (40, 36), (36, 36), (36, 40), (0, 40)]) - r(2.5, 32.5, 7.5, 37.5) - r(34.5, 2.5, 37.5, 5.5)
    m = Model("key-floppy-disk", outline, brand.BODY_THICK, title=INFO["title"])
    m.relief(r(11, 26, 29, 38.5) - r(22, 28, 26, 36.5), brand.RELIEF_SHAPE, "logo")                 # shutter with its window
    m.inlay(r(6, 3, 34, 15) - shapes.centred(logo.w_only(scale=0.014), 20, 9), "pop_b")             # label, W knocked out
    m.inlay(r(6, 15, 34, 17.5), "haze_l")                                                           # stripe
    m.inlay(r(6, 17.5, 34, 21), "pop_b")
    return m
