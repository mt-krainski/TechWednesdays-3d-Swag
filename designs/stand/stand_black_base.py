"""The Luma-colour stand (green plaque, black W, white haze) with the base in black instead of green."""
from . import stand

INFO = dict(id="stand-black-base", title="Logo stand, black base", category="stand", order=2, colorways=("luma",),
            summary="Same stand; green plaque in a black base. Print the base on its own plate to avoid a swap on every layer.")


def build():
    return stand.build(base_color="black")
