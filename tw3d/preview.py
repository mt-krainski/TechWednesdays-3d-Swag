"""Preview images without a GPU: a small z-buffer renderer. Good enough to judge layout, colour and relief."""
import numpy as np
from PIL import Image

from . import brand, export

BACKGROUND = (150, 154, 160)


def _rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def triangles(objects, positions=None):
    """objects: list of {filament: Manifold}. Returns (T, C): triangle corners and one colour per triangle."""
    T, C = [], []
    for i, filaments in enumerate(objects):
        dx, dy = positions[i] if positions else (0.0, 0.0)
        for name, solid in filaments.items():
            v, f = export.mesh(solid)
            v = v + np.array([dx, dy, 0.0])
            T.append(v[f])
            C += [_rgb(brand.FILAMENTS[name])] * len(f)
    return np.concatenate(T), np.array(C, float)


def view(T, C, azimuth, elevation, width, height, pad=24, supersample=2, background=BACKGROUND):
    """Orthographic view. azimuth 0 looks from the front (-y); elevation 90 looks straight down."""
    az, el = np.radians(azimuth), np.radians(elevation)
    f = np.array([np.sin(az) * np.cos(el), np.cos(az) * np.cos(el), -np.sin(el)])
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    P = np.stack([T @ r, T @ u, T @ f], -1)
    mn, mx = P[..., :2].reshape(-1, 2).min(0), P[..., :2].reshape(-1, 2).max(0)
    Wp, Hp = width * supersample, height * supersample
    sc = min((Wp - 2 * pad * supersample) / (mx[0] - mn[0]), (Hp - 2 * pad * supersample) / (mx[1] - mn[1]))
    off = np.array([(Wp - sc * (mx[0] - mn[0])) / 2, (Hp - sc * (mx[1] - mn[1])) / 2])
    X = (P[..., 0] - mn[0]) * sc + off[0]
    Y = Hp - ((P[..., 1] - mn[1]) * sc + off[1])
    Z = P[..., 2]
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    length = np.linalg.norm(n, axis=1)
    ok = length > 1e-12
    n[ok] /= length[ok][:, None]
    light = -f * 0.55 + np.array([-0.35, -0.3, 0.55])
    light /= np.linalg.norm(light)
    shade = 0.42 + 0.58 * np.clip(n @ light, 0, 1)
    img = np.full((Hp, Wp, 3), background, float)
    zbuf = np.full((Hp, Wp), np.inf)
    for i in np.nonzero(ok & (n @ f < 0))[0]:
        x, y, z = X[i], Y[i], Z[i]
        x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), Wp - 1))
        y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), Hp - 1))
        if x1 < x0 or y1 < y0:
            continue
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        c = 1 - a - b
        inside = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6)
        zz = a * z[0] + b * z[1] + c * z[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        inside &= zz < sub - 1e-7
        sub[inside] = zz[inside]
        img[y0:y1 + 1, x0:x1 + 1][inside] = C[i] * shade[i]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).resize((width, height), Image.LANCZOS)


def render(objects, path=None, positions=None, width=1000, top_height=None, angled=True):
    """A straight-down view, with a low-angle view under it so the relief shows. Returns the PIL image."""
    T, C = triangles(objects, positions)
    span = T.reshape(-1, 3).max(0) - T.reshape(-1, 3).min(0)
    top_h = top_height or int(max(160, min(900, width * span[1] / max(span[0], 1e-6))) + 48)
    top = view(T, C, 0, 89.9, width, top_h)
    if not angled:
        out = top
    else:
        low_h = int(max(200, top_h * 0.62))
        low = view(T, C, 16, 32, width, low_h)
        out = Image.new("RGB", (width, top_h + low_h), BACKGROUND)
        out.paste(top, (0, 0))
        out.paste(low, (0, top_h))
    if path:
        out.save(path)
    return out
