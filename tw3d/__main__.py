"""Command line: python -m tw3d <command>. Run from the repository root."""
import argparse
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tw3d import brand, catalog, checks, export, preview  # noqa: E402


def _stem(design_id, colorway):
    return design_id if colorway == "fixed" else f"{design_id}_{colorway}"


def _objects(models, colorway):
    return [(m.title, m.filaments(colorway)) for m in models]


def _report(design_id, colorway, models, slots=None):
    ok = True
    for m in models:
        facts, problems = checks.check(m, colorway)
        size = " x ".join(f"{v:g}" for v in facts["size_mm"])
        extra = {k: v for k, v in facts.items() if k not in ("size_mm", "filaments", "volume_cm3", "solid_pla_g")}
        print(f"  {m.title}: {size} mm, {facts['volume_cm3']} cm3, filaments {', '.join(facts['filaments'])}" + (f"  {extra}" if extra else ""))
        for p in problems:
            ok = False
            print(f"    PROBLEM: {p}")
    if slots:
        print("  slots: " + ", ".join(f"{n} = {name}" for name, n in sorted(slots.items(), key=lambda kv: kv[1])))
    return ok


def build_design(design_id, module, colorway, out_dir, stl=False, with_preview=True, **params):
    models = catalog.models(module, **params)
    out_dir.mkdir(parents=True, exist_ok=True)
    objects = _objects(models, colorway)
    path = out_dir / (_stem(design_id, colorway) + ".3mf")
    slots = export.write_3mf(path, objects)
    print(f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    ok = _report(design_id, colorway, models, slots)
    if stl:
        export.write_stl_zip(path.with_name(path.stem + "_STL.zip"), objects)
    if with_preview:
        preview.render([f for _, f in objects], path.with_suffix(".png"), positions=export.arrange([f for _, f in objects]))
    return ok


def cmd_list(args):
    current = None
    for design_id, module in catalog.designs().items():
        info = module.INFO
        if info["category"] != current:
            current = info["category"]
            print(f"\n{current}")
        print(f"  {design_id:24s} {'/'.join(info['colorways']):14s} {info['summary']}")


def _select(ids):
    all_designs = catalog.designs()
    if not ids:
        return all_designs
    missing = [i for i in ids if i not in all_designs]
    if missing:
        sys.exit(f"unknown design {missing}; run: python -m tw3d list")
    return {i: all_designs[i] for i in ids}


def cmd_build(args):
    ok = True
    for design_id, module in _select(args.ids).items():
        ways = module.INFO["colorways"] if args.colorway == "all" else [args.colorway]
        for cw in ways:
            if cw not in module.INFO["colorways"]:
                print(f"{design_id}: not offered in colourway {cw!r} (has {module.INFO['colorways']})")
                continue
            ok &= build_design(design_id, module, cw, Path(args.out), stl=args.stl, with_preview=not args.no_preview)
    sys.exit(0 if ok else 1)


def cmd_build_all(args):
    """Refresh prints/ (ready-to-print files) and docs/gallery/ (one picture per design)."""
    ok = True
    gallery = ROOT / "docs" / "gallery"
    gallery.mkdir(parents=True, exist_ok=True)
    for design_id, module in catalog.designs().items():
        info = module.INFO
        for cw in info["colorways"]:
            ok &= build_design(design_id, module, cw, ROOT / "prints" / info["category"], with_preview=False)
        show = "four" if "four" in info["colorways"] else info["colorways"][0]
        objects = [m.filaments(show) for m in catalog.models(module)]
        preview.render(objects, gallery / f"{design_id}.png", positions=export.arrange(objects), width=640)
    _overview(gallery)
    sys.exit(0 if ok else 1)


def _overview(gallery, columns=4, cell=(360, 300)):
    """One contact sheet of every design, for the README."""
    from PIL import Image, ImageDraw, ImageFont
    items = list(catalog.designs().items())
    rows = -(-len(items) // columns)
    sheet = Image.new("RGB", (columns * cell[0], rows * cell[1]), preview.BACKGROUND)
    draw = ImageDraw.Draw(sheet)
    try:
        label_font = ImageFont.truetype("DejaVuSans.ttf", 17)
    except OSError:
        label_font = ImageFont.load_default()
    for i, (design_id, module) in enumerate(items):
        info = module.INFO
        show = "four" if "four" in info["colorways"] else info["colorways"][0]
        objects = [m.filaments(show) for m in catalog.models(module)]
        T, C = preview.triangles(objects, export.arrange(objects))
        tile = preview.view(T, C, 14, 48, cell[0], cell[1] - 34, pad=14)
        x, y = (i % columns) * cell[0], (i // columns) * cell[1]
        sheet.paste(tile, (x, y))
        draw.text((x + 12, y + cell[1] - 30), info["title"], fill=(20, 21, 20), font=label_font)
    sheet.save(gallery / "overview.png")


def cmd_check(args):
    ok = True
    for design_id, module in _select(args.ids).items():
        for cw in module.INFO["colorways"]:
            print(f"{design_id} [{cw}]")
            ok &= _report(design_id, cw, catalog.models(module))
    print("\nall checks passed" if ok else "\nPROBLEMS FOUND")
    sys.exit(0 if ok else 1)


def cmd_nametag(args):
    tag = importlib.import_module("designs.nametag.tag")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ok = True
    for name in args.names:
        try:
            model = tag.build(name)
        except ValueError as e:
            ok = False
            print(f"{name}: {e}")
            continue
        objects = _objects([model], "fixed")
        path = out / f"name-tag_{model.notes['name'].lower().replace(' ', '-')}.3mf"
        slots = export.write_3mf(path, objects)
        preview.render([f for _, f in objects], path.with_suffix(".png"), width=900)
        if args.stl:
            export.write_stl_zip(path.with_name(path.stem + "_STL.zip"), objects)
        n = model.notes
        print(f"{path}  (+ {path.with_suffix('.png').name})")
        print(f"  {n['name']}: letters {n['letter_height_mm']:g} mm tall, name {n['name_width_mm']:g} mm wide")
        if not n["readable"]:
            print(f"  NOTE: letters under {tag.READABLE_MM:g} mm are hard to read across a room. Consider a shorter form of the name.")
        ok &= _report("name-tag", "fixed", [model], slots)
    sys.exit(0 if ok else 1)


def cmd_nametag_page(args):
    from tw3d import nametag_page
    path = ROOT / "designs" / "nametag" / "preview.html"
    path.write_text(nametag_page.html())
    print(path.relative_to(ROOT))


def main():
    p = argparse.ArgumentParser(prog="python -m tw3d", description="Tech Wednesdays 3D kit")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="list every design").set_defaults(fn=cmd_list)
    b = sub.add_parser("build", help="build designs into print files with a preview picture")
    b.add_argument("ids", nargs="*", help="design ids (default: all)")
    b.add_argument("--colorway", default="all", choices=["all"] + list(brand.COLORWAYS))
    b.add_argument("--out", default=str(ROOT / "out"))
    b.add_argument("--stl", action="store_true", help="also write one STL per filament, zipped")
    b.add_argument("--no-preview", action="store_true")
    b.set_defaults(fn=cmd_build)
    sub.add_parser("build-all", help="refresh prints/ and docs/gallery/").set_defaults(fn=cmd_build_all)
    c = sub.add_parser("check", help="run the print checks")
    c.add_argument("ids", nargs="*")
    c.set_defaults(fn=cmd_check)
    n = sub.add_parser("nametag", help="make name tags: python -m tw3d nametag SIMON ALEX")
    n.add_argument("names", nargs="+")
    n.add_argument("--out", default=str(ROOT / "out" / "nametags"))
    n.add_argument("--stl", action="store_true")
    n.set_defaults(fn=cmd_nametag)
    sub.add_parser("nametag-page", help="regenerate designs/nametag/preview.html").set_defaults(fn=cmd_nametag_page)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
