"""Speech-bubble keychain that says HI!"""
from tw3d import brand, font, shapes
from tw3d.model import Model

INFO = dict(id="key-hi-bubble", title="Key: HI! speech bubble", category="keychains", colorways=("two", "four"),
            summary="44 x 45 x 3 mm. Border and lettering inlaid flush.")


def build():
    r = shapes.rect
    bubble = shapes.notched_rect(44, 28, 3.0)
    outline = bubble + r(8, -4, 16, 0.1) + r(8, -8, 12, -3.9) + r(31, 27.9, 41, 36.5) - r(33.5, 30.5, 38.5, 34)
    m = Model("key-hi-bubble", outline, brand.BODY_THICK, title=INFO["title"])
    m.inlay(shapes.grow(bubble, -1.5) - shapes.grow(bubble, -3.2), "pop_b")
    hi, hw, _ = font.pixel_text("HI", 2.4)
    bang, bw, _ = font.pixel_text("!", 2.4)
    x0 = 22 - (hw + 2.4 + bw) / 2
    m.inlay(hi.translate([x0, 8]), "logo")
    m.inlay(bang.translate([x0 + hw + 2.4, 8]), "pop_a")
    return m
