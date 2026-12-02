"""Shared recipe for the plain-shape keychains: a simple outline, a round ring hole, the largest logo that fits."""
from tw3d import brand, logo, recipes, shapes
from tw3d.model import Model


def fob(name, title, shape, hole_xy, cx, cys):
    hole = recipes.round_ring_hole(*hole_xy)
    mark = logo.fit_in(shape - shapes.grow(hole, 1.5), cx, cys, margin=brand.LOGO_MARGIN)
    return recipes.relief_logo(Model(name, shape - hole, title=title), mark)


CENTRES = [c / 2 for c in range(-12, 5)]      # candidate logo centres, mm above or below the shape's middle
