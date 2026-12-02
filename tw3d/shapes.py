"""2D building blocks. Everything here returns a manifold3d CrossSection in millimetres."""
import math
import manifold3d as m3
from manifold3d import CrossSection

from . import brand

_MITER = m3.JoinType.Miter


def empty():
    return CrossSection()


def union(sections):
    sections = [s for s in sections if s is not None]
    return CrossSection.batch_boolean(sections, m3.OpType.Add) if sections else CrossSection()


def rect(x0, y0, x1, y1):
    return CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])


def notched_rect(w, h, notch=brand.NOTCH):
    """Rectangle with one square 'pixel' taken out of each corner. Lower-left corner at the origin."""
    n = notch
    return CrossSection([[(n, 0), (w - n, 0), (w - n, n), (w, n), (w, h - n), (w - n, h - n), (w - n, h), (n, h), (n, h - n), (0, h - n), (0, n), (n, n)]])


def circle(r, segments=128):
    return CrossSection.circle(r, segments)


def ring(r_outer, r_inner, segments=128):
    return CrossSection.circle(r_outer, segments) - CrossSection.circle(r_inner, segments)


def squircle(a, n=4.0, segments=160):
    """Superellipse |x/a|^n + |y/a|^n = 1, centred on the origin."""
    pts = []
    for i in range(segments):
        t = 2 * math.pi * i / segments
        c, s = math.cos(t), math.sin(t)
        pts.append((a * math.copysign(abs(c) ** (2 / n), c), a * math.copysign(abs(s) ** (2 / n), s)))
    return CrossSection([pts])


def hexagon(r):
    """Regular hexagon with a corner pointing up, centred on the origin; r is the corner radius."""
    return CrossSection([[(r * math.cos(math.radians(90 + 60 * i)), r * math.sin(math.radians(90 + 60 * i))) for i in range(6)]])


def pill(length, height, segments=96):
    """Stadium shape centred on the origin."""
    half = (length - height) / 2
    return rect(-half, -height / 2, half, height / 2) + circle(height / 2, segments).translate([-half, 0]) + circle(height / 2, segments).translate([half, 0])


def polygon(points):
    return CrossSection([list(points)])


def grow(section, d):
    """Offset outward (d > 0) or inward (d < 0) with square corners, which keeps the pixel look."""
    return section.offset(d, _MITER, 4.0)


def close_gaps(section, width):
    """Fill gaps narrower than `width`."""
    return grow(grow(section, width / 2), -width / 2)


def centred(section, cx, cy):
    b = section.bounds()
    return section.translate([cx - (b[0] + b[2]) / 2, cy - (b[1] + b[3]) / 2])


def mirror_x(section, about=0.0):
    """Mirror left-right about the vertical line x = about. Use for artwork on the bed face."""
    return section.translate([-about, 0]).mirror([1, 0]).translate([about, 0])


def cells(rows, px, letters="X"):
    """Pixel art from rows of text (top row first). Every character in `letters` becomes a px-sized square."""
    n = len(rows)
    squares = [rect(c * px, (n - 1 - r) * px, (c + 1) * px, (n - r) * px) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in letters]
    return union(squares)


def diagonal_pinches(rows, letters="X"):
    """Count places where two pixels touch only at a corner. Redraw the art until this is zero."""
    count = 0
    for r in range(len(rows) - 1):
        for c in range(len(rows[r]) - 1):
            a, b, d, e = [rows[r + i][c + j] in letters for i in (0, 1) for j in (0, 1)]
            if (a and e and not b and not d) or (b and d and not a and not e):
                count += 1
    return count


def width_of(section):
    b = section.bounds()
    return b[2] - b[0]


def height_of(section):
    b = section.bounds()
    return b[3] - b[1]
