"""Trace assets/logo/w-mark.png into tw3d/data/logo.json.

The mark is flat pixel art in three colours on a transparent background, so tracing is exact: find every
column and row where the colour changes, and record one rectangle per cell of that grid.

    python tools/trace_logo.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "logo" / "w-mark.png"
COLOURS = {"w": (52, 229, 107), "left": (255, 79, 163), "right": (77, 124, 255)}     # green W, pink layer, blue layer


def trace():
    im = np.array(Image.open(SOURCE).convert("RGBA")).astype(int)
    label = np.zeros(im.shape[:2], int)
    names = list(COLOURS)
    for k, name in enumerate(names, 1):
        c = COLOURS[name]
        label[(im[..., 0] == c[0]) & (im[..., 1] == c[1]) & (im[..., 2] == c[2]) & (im[..., 3] == 255)] = k
    h, w = label.shape
    xs = sorted({0, w} | set((np.nonzero((label[:, 1:] != label[:, :-1]).any(0))[0] + 1).tolist()))
    ys = sorted({0, h} | set((np.nonzero((label[1:, :] != label[:-1, :]).any(1))[0] + 1).tolist()))
    grid = [[int(label[(ys[j] + ys[j + 1]) // 2, (xs[i] + xs[i + 1]) // 2]) for i in range(len(xs) - 1)] for j in range(len(ys) - 1)]

    def rects(snap):
        sx, sy = [snap(v) for v in xs], [snap(v) for v in ys]
        out = {n: [] for n in names}
        for j in range(len(sy) - 1):
            for i in range(len(sx) - 1):
                if grid[j][i] and sx[i + 1] > sx[i] and sy[j + 1] > sy[j]:
                    out[names[grid[j][i] - 1]].append([sx[i], sy[j], sx[i + 1], sy[j + 1]])
        return out

    return {
        "source": "assets/logo/w-mark.png (1200 x 900 px), traced by tools/trace_logo.py",
        "unit": "source pixels; y runs down; 100 px is one logo block",
        "exact": rects(lambda v: int(round(v / 10.0)) * 10),                         # the art sits on a 10 px grid (1 px strays removed)
        "snapped": rects(lambda v: int((round(v / 10.0) * 10 + 10) // 20) * 20),     # 20 px grid: doubles the narrowest strips
    }


if __name__ == "__main__":
    data = trace()
    out = ROOT / "tw3d" / "data" / "logo.json"
    out.write_text(json.dumps(data, separators=(",", ":")))
    print(out.relative_to(ROOT), {k: {n: len(v) for n, v in data[k].items()} for k in ("exact", "snapped")})
