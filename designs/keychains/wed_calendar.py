"""Calendar-page keychain that always says WED."""
from tw3d import brand, font, shapes
from tw3d.model import Model

INFO = dict(id="key-wed-calendar", title="Key: WED calendar", category="keychains", colorways=("two", "four"),
            summary="36 x 50 x 3 mm. Header band, WED and underline inlaid flush.")


def build():
    outline = shapes.notched_rect(36, 42) + shapes.rect(13, 41.9, 23, 49.5) - shapes.rect(15, 43.5, 21, 47)
    m = Model("key-wed-calendar", outline, brand.BODY_THICK, title=INFO["title"])
    wed, tw, _ = font.pixel_text("WED", 1.8)
    m.inlay(shapes.rect(3, 31, 33, 39), "pop_a")
    m.inlay(wed.translate([18 - tw / 2, 14]), "logo")
    m.inlay(shapes.rect(5.4, 7, 30.6, 9.4), "haze_r")
    return m
