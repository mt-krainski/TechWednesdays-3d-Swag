"""Checks every design must pass before it is sent to a printer."""
import numpy as np
import manifold3d as m3
from manifold3d import CrossSection

from . import export


def _union_of_triangles(tris2d):
    polys = []
    for t in tris2d:
        a = (t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[2, 0] - t[0, 0]) * (t[1, 1] - t[0, 1])
        polys.append(CrossSection([t.tolist() if a > 0 else t[::-1].tolist()]))
    return CrossSection.batch_boolean(polys, m3.OpType.Add) if polys else CrossSection()


def skin_area(solid):
    """Area of zero-thickness skins: places where one flat plane carries overlapping faces that point both ways.

    A skin appears when a cut ends exactly on a face. It hides a pocket or an inlay from the slicer, so it must be 0.
    Coordinates are rounded the way the 3MF writer rounds them.
    """
    v, f = export.mesh(solid)
    v = np.round(v, 5)
    t = v[f]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    area = np.linalg.norm(n, axis=1) / 2
    total = 0.0
    for ax in range(3):
        flat = (np.ptp(t[:, :, ax], axis=1) < 1e-7) & (area > 1e-9)
        if not flat.any():
            continue
        coord = t[flat, 0, ax]
        sign = np.sign(n[flat, ax])
        tt = t[flat][:, :, [i for i in range(3) if i != ax]]
        for c in np.unique(coord):
            p, q = (coord == c) & (sign > 0), (coord == c) & (sign < 0)
            if p.any() and q.any():
                total += (_union_of_triangles(tt[p]) ^ _union_of_triangles(tt[q])).area()
    return total


def closed(solid):
    """Every edge is shared by an even number of triangles."""
    _, f = export.mesh(solid)
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1)
    _, count = np.unique(e, axis=0, return_counts=True)
    return bool((count % 2 == 0).all())


def check(model, colorway):
    """Returns (facts, problems). `problems` is a list of strings; empty means the model is fit to print."""
    filaments = model.filaments(colorway)
    problems = []
    names = list(filaments)
    for name, solid in filaments.items():
        if not str(solid.status()).endswith("NoError"):
            problems.append(f"{name}: invalid solid ({solid.status()})")
        if not closed(solid):
            problems.append(f"{name}: mesh is not closed")
        s = skin_area(solid)
        if s > 1e-4:
            problems.append(f"{name}: {s:.2f} mm2 of zero-thickness skin (a cut ends exactly on a face)")
    overlap = sum((filaments[a] ^ filaments[b]).volume() for i, a in enumerate(names) for b in names[i + 1:])
    if overlap > 1e-6:
        problems.append(f"parts overlap by {overlap:.4f} mm3")
    boxes = [s.bounding_box() for s in filaments.values()]
    zmin = min(b[2] for b in boxes)
    if abs(zmin) > 1e-6:
        problems.append(f"lowest point is at z = {zmin:.3f} mm, not on the bed")
    size = (max(b[3] for b in boxes) - min(b[0] for b in boxes), max(b[4] for b in boxes) - min(b[1] for b in boxes), max(b[5] for b in boxes) - zmin)
    if size[0] > export.BED - 20 or size[1] > export.BED - 20:
        problems.append(f"{size[0]:.0f} x {size[1]:.0f} mm does not fit the plate")
    volume = sum(s.volume() for s in filaments.values())
    facts = {"size_mm": [round(v, 1) for v in size], "filaments": names, "volume_cm3": round(volume / 1000, 2), "solid_pla_g": round(volume / 1000 * 1.24, 1)}
    facts.update(model.notes)
    return facts, problems
