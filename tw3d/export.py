"""Writers for 3MF (Bambu Studio flavour, one filament slot per part) and binary STL."""
import io
import zipfile
from xml.sax.saxutils import quoteattr

import numpy as np

from . import brand

_CONTENT_TYPES = ('<?xml version="1.0" encoding="UTF-8"?>\n<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                  '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                  '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
                  '<Default Extension="config" ContentType="text/xml"/></Types>\n')
_RELS = ('<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
         '<Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>\n')
BED = 256.0           # Bambu Lab A1 plate, mm
GAP = 8.0             # space between objects on a plate


def mesh(solid):
    m = solid.to_mesh()
    return np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(int)


def slots_for(filament_sets):
    """Filament -> slot number for a file: brand.SLOT_ORDER with unused filaments skipped."""
    used = set()
    for filaments in filament_sets:
        used |= set(filaments)
    return {name: i + 1 for i, name in enumerate(n for n in brand.SLOT_ORDER if n in used)}


def arrange(objects, bed=BED, gap=GAP):
    """Positions that lay objects out in rows, tallest footprint first, centred on the bed.
    `objects` is a list of {filament: Manifold}. Returns a list of (dx, dy) to add to each object."""
    boxes = []
    for filaments in objects:
        bbs = [s.bounding_box() for s in filaments.values()]
        boxes.append((min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[3] for b in bbs), max(b[4] for b in bbs)))
    order = sorted(range(len(objects)), key=lambda i: -(boxes[i][3] - boxes[i][1]))
    usable = bed - 2 * 10
    placed = {}
    x = y = row_h = 0.0
    for i in order:
        w, h = boxes[i][2] - boxes[i][0], boxes[i][3] - boxes[i][1]
        if x > 0 and x + w > usable:
            x, y, row_h = 0.0, y + row_h + gap, 0.0
        placed[i] = (x, y)
        x += w + gap
        row_h = max(row_h, h)
    total_w = max(placed[i][0] + boxes[i][2] - boxes[i][0] for i in placed)
    total_h = y + row_h
    if total_w > bed or total_h > bed:
        raise ValueError(f"objects need {total_w:.0f} x {total_h:.0f} mm, more than the {bed:.0f} mm plate")
    ox, oy = (bed - total_w) / 2, (bed - total_h) / 2
    return [(ox + placed[i][0] - boxes[i][0], oy + placed[i][1] - boxes[i][1]) for i in range(len(objects))]


def threemf_bytes(objects):
    """objects: list of (title, {filament: Manifold}). Each object becomes one printable object whose parts
    carry their filament slot. Returns (file bytes, {filament: slot})."""
    slots = slots_for([f for _, f in objects])
    positions = arrange([f for _, f in objects])
    resources, build, config = [], [], ['<?xml version="1.0" encoding="UTF-8"?>\n<config>\n']
    oid = 0
    for (title, filaments), (dx, dy) in zip(objects, positions):
        part_ids = []
        for name in brand.SLOT_ORDER:
            if name not in filaments:
                continue
            oid += 1
            part_ids.append((oid, name))
            v, f = mesh(filaments[name])
            verts = "".join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in v)
            tris = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in f)
            resources.append(f'<object id="{oid}" name={quoteattr(title + " " + name)} type="model"><mesh><vertices>{verts}</vertices><triangles>{tris}</triangles></mesh></object>\n')
        oid += 1
        top = oid
        comps = "".join(f'<component objectid="{i}"/>' for i, _ in part_ids)
        resources.append(f'<object id="{top}" name={quoteattr(title)} type="model"><components>{comps}</components></object>\n')
        build.append(f'<item objectid="{top}" transform="1 0 0 0 1 0 0 0 1 {dx:.3f} {dy:.3f} 0" printable="1"/>\n')
        first_slot = slots[part_ids[0][1]]
        config.append(f'  <object id="{top}">\n    <metadata key="name" value={quoteattr(title)}/>\n    <metadata key="extruder" value="{first_slot}"/>\n')
        for i, name in part_ids:
            config.append(f'    <part id="{i}" subtype="normal_part">\n      <metadata key="name" value="{name}"/>\n'
                          f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n      <metadata key="extruder" value="{slots[name]}"/>\n    </part>\n')
        config.append('  </object>\n')
    config.append('</config>\n')
    # The Application tag is what makes Bambu Studio read the per-part filament slots from model_settings.config.
    model = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">\n<metadata name="Application">BambuStudio-01.09.00.70</metadata>\n'
             '<metadata name="BambuStudio:3mfVersion">1</metadata>\n'
             f'<resources>\n{"".join(resources)}</resources>\n<build>\n{"".join(build)}</build>\n</model>\n')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _CONTENT_TYPES)
        z.writestr("_rels/.rels", _RELS)
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", "".join(config))
    return buf.getvalue(), slots


def write_3mf(path, objects):
    data, slots = threemf_bytes(objects)
    with open(path, "wb") as fh:
        fh.write(data)
    return slots


def stl_bytes(solid, label="tw3d"):
    v, f = mesh(solid)
    tri = v[f]
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    length = np.linalg.norm(n, axis=1)[:, None]
    n = np.where(length > 0, n / np.where(length > 0, length, 1), 0)
    rec = np.zeros(len(f), dtype=[("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec["n"], rec["v"] = n, tri
    return label.encode()[:80].ljust(80, b" ") + np.uint32(len(f)).tobytes() + rec.tobytes()


def write_stl_zip(path, objects):
    """One STL per object and filament, for slicers that do not read the 3MF's filament slots."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for title, filaments in objects:
            stem = title.lower().replace(" ", "-").replace(":", "")
            for name, solid in filaments.items():
                z.writestr(f"{stem}_{name.upper()}.stl", stl_bytes(solid, title))
