"""Maple-leaf keychain: a flat black pixel leaf with the logo raised on it."""
from tw3d import logo, recipes, shapes
from tw3d.model import Model

INFO = dict(id="key-black-maple-leaf", title="Key: black maple leaf", category="keychains", colorways=("two", "four"),
            summary="46.5 x 52 x 3.2 mm. 1.5 mm pixels; the logo is as large as fits inside the leaf.")
PX = 1.5
LEAF = [
    '..............X..............',
    '..............X..............',
    '.............XXX.............',
    '.............XXX.............',
    '............XXXXX............',
    '..........X.XXXXX.X..........',
    '..........XXXXXXXXX..........',
    '....X......XXXXXXX......X....',
    '....XX.....XXXXXXX.....XX....',
    '....XXX...XXXXXXXXX...XXX....',
    '...XXXXXX..XXXXXXX..XXXXXX...',
    'X.XXXXXXXX.XXXXXXX.XXXXXXXX.X',
    'XXXXXXXXXX.XXXXXXX.XXXXXXXXXX',
    '.XXXXXXXXXXXXXXXXXXXXXXXXXXX.',
    'XXXXXXXXXXXXXXXXXXXXXXXXXXXXX',
    '.XXXXXXXXXXXXXXXXXXXXXXXXXXX.',
    '.XXXXXXXXXXXXXXXXXXXXXXXXXXX.',
    '...XXXXXXXXXXXXXXXXXXXXXXX...',
    '.....XXXXXXXXXXXXXXXXXXX.....',
    '......XXXXXXXXXXXXXXXXX......',
    '.....XXXXXXXXXXXXXXXXXXX.....',
    '....XXXXXXXXXXXXXXXXXXXXX....',
    '........XXXXXXXXXXXXX........',
    '...........XXXXXXX...........',
    '.............XXX.............',
    '..............X..............',
    '..............X..............',
    '..............X..............',
]


def build():
    assert shapes.diagonal_pinches(LEAF) == 0
    leaf = shapes.cells(LEAF, PX)
    cx, top = len(LEAF[0]) * PX / 2, len(LEAF) * PX
    silhouette = shapes.grow(leaf, 1.5)
    tab, hole = recipes.ring_tab(cx, top - 1)
    m = Model("key-black-maple-leaf", silhouette + tab - hole, title=INFO["title"])
    mark = logo.fit_in(silhouette, cx, [top - rows * PX for rows in (13, 14, 15, 16, 17, 18, 19)], margin=1.6)
    return recipes.relief_logo(m, mark)
