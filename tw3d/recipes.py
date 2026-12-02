"""Ready-made moves that keep designs consistent. Prefer these over hand-rolled versions."""
from . import brand, shapes
from .model import extrude

_POKE = 1.0


def relief_logo(model, logo, w_height=brand.RELIEF_LOGO, haze_height=brand.RELIEF_HAZE, z=None):
    """The standard raised logo: W highest, offset layers half as high."""
    model.relief(logo.w, w_height, "logo", z)
    model.relief(logo.left, haze_height, "haze_l", z)
    model.relief(logo.right, haze_height, "haze_r", z)
    model.notes.update(logo_style=logo.style, logo_width_mm=round(logo.width, 1), logo_thinnest_mm=round(logo.thinnest_mm, 2))
    return model


def inlay_logo(model, logo, depth=brand.INLAY, face="top", z=None):
    """The standard flush logo. For face="bottom" pass a logo that is already mirrored."""
    model.inlay(logo.w, "logo", depth, face, z)
    model.inlay(logo.left, "haze_l", depth, face, z)
    model.inlay(logo.right, "haze_r", depth, face, z)
    model.notes.update(logo_style=logo.style, logo_width_mm=round(logo.width, 1), logo_thinnest_mm=round(logo.thinnest_mm, 2))
    return model


def ring_tab(cx, y, width=10.0, height=9.5, hole_w=brand.RING_HOLE, hole_h=4.0, rise=3.0):
    """A key-ring tab that grows upward from y, centred on cx. Returns (tab, hole): add the tab to the
    outline, then subtract the hole. Let the tab overlap the body by about 1 mm."""
    tab = shapes.rect(cx - width / 2, y, cx + width / 2, y + height)
    hole = shapes.rect(cx - hole_w / 2, y + rise, cx + hole_w / 2, y + rise + hole_h)
    return tab, hole


def round_ring_hole(cx, cy, diameter=4.5):
    return shapes.circle(diameter / 2, 64).translate([cx, cy])


def face_cutter(section, depth, size, turns=0):
    """A cutter for artwork on the side of a cube of edge `size` standing on the bed.

    `section` is drawn in face coordinates (x to the right, y up, origin at the face's lower-left corner) and
    reads correctly from outside. turns = 0 is the front face; each turn moves a quarter-turn round the cube.
    The cutter pokes out of the face; use it with Model.cut (a recess) or Model.inset (colour).
    """
    cutter = section.extrude(depth + _POKE).rotate([90, 0, 0]).translate([0, depth, 0])
    return cutter.translate([-size / 2, -size / 2, 0]).rotate([0, 0, 90 * turns]).translate([size / 2, size / 2, 0])


def magnet_holder_outline(model, cx, cy, length=45.5, width=12.5, line=0.6, depth=0.2):
    """A faint outline on the back showing where a stick-on magnetic badge holder goes."""
    w, h = length + 1.0, width + 1.2
    outer = shapes.rect(cx - w / 2 - line, cy - h / 2 - line, cx + w / 2 + line, cy + h / 2 + line)
    inner = shapes.rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    model.recess(outer - inner, depth, face="bottom")
    return model
