"""Keychain whose body follows the logo's outline instead of a rectangle."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="key-w-cutout", title="Key: W cut-out", category="keychains", colorways=("two", "four"),
            summary="50 x 44 x 3.2 mm. The body is the logo grown by 1.6 mm, with slivers under 2 mm closed.")


def build():
    mark = logo.layers(scale=0.045, style="true")
    body = shapes.grow(shapes.grow(mark.all, 2.6), -1.0)
    outline = body + shapes.rect(2.5, 31.5, 13.5, 42) - shapes.rect(5.5, 35.5, 10.5, 39.5)
    return recipes.relief_logo(Model("key-w-cutout", outline, title=INFO["title"]), mark)
