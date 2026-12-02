"""The Tech Wednesdays W, traced from the official mark. Never redraw it: build from these layers.

The mark has three layers: the W itself and two offset layers behind it (pink to the left, blue to the
lower right on the website; white 'haze' on the green Luma version). All coordinates come from
tw3d/data/logo.json, which tools/trace_logo.py produces from assets/logo/w-mark.png.
"""
import json
from dataclasses import dataclass
from pathlib import Path

from manifold3d import CrossSection

from . import brand, shapes

_DATA = json.loads((Path(__file__).parent / "data" / "logo.json").read_text())
BLOCK_PX = 100          # one logo block
TRUE_OFFSET_PX = 40     # how far the offset layers are shifted in the real mark
EXACT_DETAIL_PX = 10    # narrowest strip in the offset layers exactly as drawn
TRUE_DETAIL_PX = 20     # narrowest strip once those layers are snapped to a 20 px grid
W_WIDTH_PX, W_HEIGHT_PX = 1040, 700


def _layer_px(kind, name):
    return shapes.union([shapes.rect(x0, -y1, x1, -y0) for x0, y0, x1, y1 in _DATA[kind][name]])


_W = _layer_px("exact", "w")                                              # the W is identical in both tracings
_EXACT = (_layer_px("exact", "left"), _layer_px("exact", "right"))
_SNAPPED = (_layer_px("snapped", "left"), _layer_px("snapped", "right"))


@dataclass
class Logo:
    """The three layers, in millimetres. `w`, `left` and `right` never overlap."""
    w: CrossSection
    left: CrossSection
    right: CrossSection
    scale: float          # mm per source pixel
    style: str            # "exact", "true" or "chunky"
    offset_px: int        # width of the offset layers in source pixels

    @property
    def haze(self):
        return self.left + self.right

    @property
    def all(self):
        return self.w + self.left + self.right

    @property
    def bounds(self):
        return self.all.bounds()

    @property
    def width(self):
        b = self.bounds
        return b[2] - b[0]

    @property
    def height(self):
        b = self.bounds
        return b[3] - b[1]

    @property
    def offset_mm(self):
        return self.offset_px * self.scale

    @property
    def thinnest_mm(self):
        """Narrowest coloured strip in the offset layers."""
        px = {"exact": EXACT_DETAIL_PX, "true": TRUE_DETAIL_PX}.get(self.style, self.offset_px)
        return px * self.scale

    def _map(self, fn):
        return Logo(fn(self.w), fn(self.left), fn(self.right), self.scale, self.style, self.offset_px)

    def translate(self, dx, dy):
        return self._map(lambda c: c.translate([dx, dy]))

    def at(self, x, y):
        """Move so the lower-left corner of the whole logo sits at (x, y)."""
        b = self.bounds
        return self.translate(x - b[0], y - b[1])

    def centred_at(self, cx, cy):
        b = self.bounds
        return self.translate(cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2)

    def mirrored(self, about):
        """Left-right mirror, for artwork that prints on the bed face."""
        return self._map(lambda c: shapes.mirror_x(c, about))

    def minus(self, section):
        return self._map(lambda c: c - section)


def _raw(style, offset_px):
    if style == "exact":
        return _W, _EXACT[0], _EXACT[1]
    if style == "true":
        return _W, _SNAPPED[0], _SNAPPED[1]
    left = _W.translate([-offset_px, 0]) - _W
    right = _W.translate([offset_px, -offset_px]) - _W - left
    return _W, left, right


def _make(scale, style, offset_px):
    w, left, right = _raw(style, offset_px)
    b = (w + left + right).bounds()
    f = lambda c: c.translate([-b[0], -b[1]]).scale([scale, scale])
    return Logo(f(w), f(left), f(right), scale, style, offset_px if style == "chunky" else TRUE_OFFSET_PX)


def layers(width=None, scale=None, style="auto", offset_px=None):
    """The logo with its lower-left corner at the origin.

    Give either `width` (mm, of the whole logo including the offset layers) or `scale` (mm per source pixel).

    style
      "exact"   the offset layers exactly as drawn. Their narrowest strips are 10 px wide, so this needs a
                scale of about 0.09 mm/px or more (a logo roughly 94 mm wide, as on the stand).
      "true"    the same layers snapped to a 20 px grid, which doubles the narrowest strip. Needs about
                0.045 mm/px or more (a logo roughly 47 mm wide).
      "chunky"  the offset layers redrawn as plain shifts of the W, `offset_px` wide (40 px matches the mark;
                60 or 80 keeps them printable when the logo is small).
      "auto"    the most faithful of the three whose details stay printable: "exact", then "true" (both need
                brand.PREFERRED_FEATURE), then "chunky" with the smallest offset of at least brand.MIN_FEATURE.
    """
    if (width is None) == (scale is None):
        raise ValueError("give exactly one of width or scale")

    def scale_for(style_, off):
        if scale is not None:
            return scale
        w, left, right = _raw(style_, off)
        b = (w + left + right).bounds()
        return width / (b[2] - b[0])

    if style in ("exact", "true"):
        return _make(scale_for(style, TRUE_OFFSET_PX), style, TRUE_OFFSET_PX)
    if style == "chunky":
        off = offset_px or TRUE_OFFSET_PX
        return _make(scale_for("chunky", off), "chunky", off)
    if style != "auto":
        raise ValueError(f"unknown logo style {style!r}")
    for faithful, detail in (("exact", EXACT_DETAIL_PX), ("true", TRUE_DETAIL_PX)):
        s = scale_for(faithful, TRUE_OFFSET_PX)
        if detail * s >= brand.PREFERRED_FEATURE:
            return _make(s, faithful, TRUE_OFFSET_PX)
    for off in (40, 60, 80):
        s = scale_for("chunky", off)
        if off * s >= brand.MIN_FEATURE:
            return _make(s, "chunky", off)
    return _make(scale_for("chunky", 80), "chunky", 80)


def w_only(width=None, scale=None):
    """Just the W, lower-left corner at the origin. Use when the offset layers would be too small to print."""
    if (width is None) == (scale is None):
        raise ValueError("give exactly one of width or scale")
    s = scale if scale is not None else width / W_WIDTH_PX
    b = _W.bounds()
    return _W.translate([-b[0], -b[1]]).scale([s, s])


def fit_in(keep_in, cx, cys, margin=brand.LOGO_MARGIN, style="auto"):
    """Largest logo centred at (cx, one of cys) that stays `margin` inside the region `keep_in`.

    Tries the traced offset layers ("true") first and falls back to chunky ones when their details would be
    too thin to print.
    """
    def best_for(style_, off):
        best = None
        for cy in cys:
            lo, hi = 0.005, 0.12
            for _ in range(20):
                s = (lo + hi) / 2
                candidate = _make(s, style_, off).centred_at(cx, cy)
                ok = (shapes.grow(candidate.all, margin) - keep_in).area() < 1e-6
                lo, hi = (s, hi) if ok else (lo, s)
            if best is None or lo > best[0]:
                best = (lo, cy)
        s = int(best[0] * 2000) / 2000
        return _make(s, style_, off).centred_at(cx, best[1])

    if style in ("auto", "true"):
        candidate = best_for("true", TRUE_OFFSET_PX)
        if style == "true" or TRUE_DETAIL_PX * candidate.scale >= brand.PREFERRED_FEATURE:
            return candidate
    for off in (40, 60, 80):
        candidate = best_for("chunky", off)
        if off * candidate.scale >= brand.MIN_FEATURE or off == 80:
            return candidate
