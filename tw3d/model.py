"""A Model is one printed object: a body plus coloured parts.

Parts are coloured by role (see brand.COLORWAYS) or by a filament name. A model records what the design
asked for and works out the solids separately for each colourway, so that a part which ends up in the same
filament as the body is never cut out and glued back (that leaves zero-thickness seams inside the print).
The result has at most one solid per filament.
"""
from manifold3d import Manifold

from . import brand, shapes

_FAR = 1000.0
_POKE = 1.0      # cutters reach this far past the face they cut, so a cut never ends exactly on a face
_SINK = 0.2      # a relief in the body's own filament is sunk this far into the body before joining it


def box(x0, y0, z0, x1, y1, z1):
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def extrude(section, z0, z1):
    return section.extrude(z1 - z0).translate([0, 0, z0])


class Model:
    def __init__(self, name, outline=None, thickness=brand.BODY, title=None, solid=None, body_color="base"):
        """`outline` is extruded to `thickness` to make the body. Pass `solid` instead for a 3D body (and set
        `thickness` to the height of its top face), or neither for an object made only of coloured parts."""
        self.name = name
        self.title = title or name
        self.thickness = thickness
        self.body_color = body_color   # a role or a filament name
        if solid is not None:
            self.base = solid
        elif outline is not None:
            self.base = outline.extrude(thickness)
        else:
            self.base = Manifold()
        self._ops = []
        self.notes = {}                # facts a design wants reported (logo style, letter height ...)

    # ---- adding colour ---------------------------------------------------------------------------
    def relief(self, section, height, color, z=None):
        """Raise `section` by `height` above the top face (or above z)."""
        z0 = self.thickness if z is None else z
        self._ops.append(("relief", section, z0, z0 + height, color))
        return self

    def inlay(self, section, color, depth=brand.INLAY, face="top", z=None):
        """Set colour flush into the top face, or into the bed face with face="bottom".

        Artwork for the bed face must already be mirrored (shapes.mirror_x or Logo.mirrored).
        `z` overrides the height of the top face, for example the floor inside a raised rim.
        """
        if face == "top":
            top = self.thickness if z is None else z
            self._ops.append(("inlay", section, top - depth, top, "top", color))
        elif face == "bottom":
            self._ops.append(("inlay", section, 0.0, depth, "bottom", color))
        else:
            raise ValueError("face must be 'top' or 'bottom'")
        return self

    def band(self, z0, z1, color):
        """Recolour the body between two heights. One filament per band means one swap per band."""
        self._ops.append(("band", z0, z1, color))
        return self

    def inset(self, cutter, color, limit=None):
        """Set colour into any face. `cutter` must poke out through that face; the coloured part is the piece
        of it that lies inside `limit` (default: the body)."""
        self._ops.append(("inset", cutter, limit, color))
        return self

    def add(self, solid, color="base"):
        """Add any solid. With color="base" it joins the body."""
        self._ops.append(("add", solid, color))
        return self

    # ---- removing material -----------------------------------------------------------------------
    def cut(self, solid):
        """Remove a solid from the body and from every part added so far."""
        self._ops.append(("cut", solid))
        return self

    def hole(self, section):
        """Cut a hole straight through, top to bottom."""
        return self.cut(extrude(section, -_FAR, _FAR))

    def recess(self, section, depth, face="bottom"):
        """Shallow pocket in the bed face (default) or the top face, left in the body colour."""
        if face == "bottom":
            return self.cut(extrude(section, -_POKE, depth))
        return self.cut(extrude(section, self.thickness - depth, self.thickness + _POKE))

    # ---- results ---------------------------------------------------------------------------------
    def filaments(self, colorway):
        """{filament name: Manifold} for a colourway. Empty pieces are dropped."""
        if colorway not in brand.COLORWAYS:
            raise KeyError(f"unknown colourway {colorway!r}; choose from {list(brand.COLORWAYS)}")
        roles = brand.COLORWAYS[colorway]

        def filament(color):
            name = roles.get(color, color)
            if name not in brand.FILAMENTS:
                raise KeyError(f"{self.name}: {color!r} is neither a role nor a filament")
            return name

        body_filament = filament(self.body_color)
        body = self.base
        solids = []            # (filament, Manifold), in the order they were made
        flat = {}              # (filament, z0, z1) -> sections that share one height range, joined in 2D first

        def flush():
            for (name, z0, z1), sections in flat.items():
                solids.append((name, extrude(shapes.union(sections), z0, z1)))
            flat.clear()

        for op in self._ops:
            kind = op[0]
            if kind == "relief":
                _, section, z0, z1, color = op
                name = filament(color)
                if name == body_filament and abs(z0 - self.thickness) < 1e-9:
                    body = body + extrude(section, z0 - _SINK, z1)
                else:
                    flat.setdefault((name, z0, z1), []).append(section)
            elif kind == "inlay":
                _, section, z0, z1, face, color = op
                name = filament(color)
                if name == body_filament:
                    continue                                   # stays part of the body
                body = body - (extrude(section, z0, z1 + _POKE) if face == "top" else extrude(section, z0 - _POKE, z1))
                flat.setdefault((name, z0, z1), []).append(section)
            elif kind == "band":
                _, z0, z1, color = op
                name = filament(color)
                if name == body_filament:
                    continue
                slab = box(-_FAR, -_FAR, z0, _FAR, _FAR, z1)
                solids.append((name, body ^ slab))
                body = body - slab
            elif kind == "inset":
                _, cutter, limit, color = op
                name = filament(color)
                if name == body_filament:
                    continue
                solids.append((name, cutter ^ (limit if limit is not None else body)))
                body = body - cutter
            elif kind == "add":
                _, solid, color = op
                if color == "base":
                    body = body + solid
                else:
                    solids.append((filament(color), solid))
            elif kind == "cut":
                flush()
                body = body - op[1]
                solids = [(name, s - op[1]) for name, s in solids]
        flush()

        out = {}
        for name, solid in [(body_filament, body)] + solids:
            if solid.is_empty() or solid.volume() < 1e-6:
                continue
            out[name] = out[name] + solid if name in out else solid
        return out

    def size(self, colorway="four"):
        boxes = [s.bounding_box() for s in self.filaments(colorway if colorway in brand.COLORWAYS else "four").values()]
        return tuple(round(max(b[i + 3] for b in boxes) - min(b[i] for b in boxes), 2) for i in range(3))
