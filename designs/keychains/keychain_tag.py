"""The basic keychain: a pixel-cornered rectangle with the logo in relief."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="keychain-tag", title="Keychain tag", category="keychains", order=1, colorways=("two", "four"),
            summary="60 x 53 x 3.2 mm with a ring tab at the top left.")


def build():
    outline = shapes.notched_rect(60, 44) + shapes.rect(3, 43.9, 17, 53) - shapes.rect(7, 45.5, 13, 50.5)
    m = Model("keychain-tag", outline, title=INFO["title"])
    return recipes.relief_logo(m, logo.layers(scale=0.05, style="true").at(4, 4))
