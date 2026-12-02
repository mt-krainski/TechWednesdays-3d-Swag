"""The logo's three layers stacked as three 2 mm slabs, one filament each."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model, extrude

INFO = dict(id="logo-key-stacked", title="Logo key: stacked layers", category="keychains", colorways=("two", "four"),
            summary="42 x 37 x 6 mm. Coloured by height, so print it on its own plate.")
LAYER_H = 2.0


def build():
    mark = logo.layers(scale=0.04, style="true")
    tab = shapes.rect(1.5, 27.5, 11.5, 37.0) - shapes.rect(4.0, 30.3, 9.0, 34.5)
    m = Model("logo-key-stacked", title=INFO["title"])                      # no body: three coloured slabs
    m.add(extrude(mark.all + tab, 0, LAYER_H), "haze_l")
    m.add(extrude(mark.w + mark.right + tab, LAYER_H, 2 * LAYER_H), "haze_r")
    m.add(extrude(mark.w, 2 * LAYER_H, 3 * LAYER_H), "logo")
    return m
