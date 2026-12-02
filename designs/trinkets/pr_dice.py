"""PR dice: roll it to decide what happens to the pull request."""
from tw3d import font, logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="pr-dice", title="PR dice", category="trinkets", colorways=("two", "four"),
            summary="26 mm cube. Words recessed in the sides, logo on top, NOPE underneath, coloured middle band.")
SIZE, PX, DEPTH = 26.0, 1.2, 0.6
SIDES = ("DONE", "SHIP", "WIP", "TEST")
BAND = (8.6, 17.4)          # the side words sit inside this band


def build():
    m = Model("pr-dice", shapes.notched_rect(SIZE, SIZE, 1.5), SIZE, title=INFO["title"])
    for turns, word in enumerate(SIDES):
        text, tw, th = font.pixel_text(word, PX)
        m.cut(recipes.face_cutter(text.translate([SIZE / 2 - tw / 2, SIZE / 2 - th / 2]), DEPTH, SIZE, turns))
    recipes.inlay_logo(m, logo.layers(scale=0.019, style="chunky").centred_at(SIZE / 2, SIZE / 2), depth=DEPTH)
    nope, nw, nh = font.pixel_text("NOPE", PX)
    m.inlay(shapes.mirror_x(nope.translate([-nw / 2, -nh / 2])).translate([SIZE / 2, SIZE / 2]), "pop_a", DEPTH, face="bottom")
    m.band(BAND[0], BAND[1], "pop_b")
    return m
