"""Stash box with a friction-fit lid. The lid prints top-face down, so its logo is on the bed face."""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model, extrude

INFO = dict(id="stash-box", title="Stash box", category="trinkets", colorways=("two", "four"),
            summary="44 x 44 x 20 mm box with 2 mm walls and two stripes; lid with a 3 mm lip.")
SIZE, HEIGHT, WALL, FLOOR = 44.0, 20.0, 2.0, 1.6
LID_PLATE, LIP_H, LIP_W = 2.4, 3.0, 1.6


def build():
    outer = shapes.notched_rect(SIZE, SIZE)
    box = Model("stash-box", outer, HEIGHT, title="Stash box")
    box.cut(extrude(shapes.grow(outer, -WALL), FLOOR, HEIGHT + 1))
    box.band(10, 12.5, "pop_b").band(12.5, 15, "pop_a")        # above the lid's height, so the two can share a plate

    lid = Model("stash-box-lid", outer, LID_PLATE, title="Stash box lid")
    lip = shapes.grow(outer, -(WALL + brand.LID_CLEARANCE)) - shapes.grow(outer, -(WALL + brand.LID_CLEARANCE + LIP_W))
    lid.add(extrude(lip, LID_PLATE, LID_PLATE + LIP_H))
    mark = logo.layers(scale=0.032, style="chunky").centred_at(SIZE / 2, SIZE / 2).mirrored(SIZE / 2)
    recipes.inlay_logo(lid, mark, face="bottom")
    return [box, lid]
