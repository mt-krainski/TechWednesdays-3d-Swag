"""Run with: pytest -q   (from the repository root)."""
import importlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tw3d import brand, catalog, checks, font, logo, shapes  # noqa: E402

DESIGNS = catalog.designs()
CASES = [(design_id, cw) for design_id, module in DESIGNS.items() for cw in module.INFO["colorways"]]


@pytest.mark.parametrize("design_id,colorway", CASES)
def test_design_is_fit_to_print(design_id, colorway):
    for model in catalog.models(DESIGNS[design_id]):
        _, problems = checks.check(model, colorway)
        assert not problems, f"{design_id} [{colorway}] {model.name}: {problems}"


def test_logo_layers_never_overlap():
    for style in ("exact", "true", "chunky"):
        mark = logo.layers(scale=0.05, style=style)
        assert (mark.w ^ mark.left).area() + (mark.w ^ mark.right).area() + (mark.left ^ mark.right).area() < 1e-9


def test_logo_auto_keeps_details_printable():
    for width in (15, 20, 30, 45, 60, 100):
        assert logo.layers(width=width).thinnest_mm >= brand.MIN_FEATURE - 1e-9


def test_logo_data_matches_the_tracer():
    spec = importlib.util.spec_from_file_location("trace_logo", ROOT / "tools" / "trace_logo.py")
    tracer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tracer)
    assert tracer.trace() == json.loads((ROOT / "tw3d" / "data" / "logo.json").read_text())


def test_slab_alphabet_is_complete_and_sound():
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        glyph, width = font.slab_glyph_px(ch)
        b = glyph.bounds()
        assert len(glyph.decompose()) == 1, f"{ch} is in pieces"
        assert abs(b[3] - font.SLAB_HEIGHT_PX) < 1 and b[1] > -1 and b[0] > -1 and b[2] < width + 1, f"{ch} is out of its box"
        assert (shapes.close_gaps(glyph, 98) - glyph).area() < 1, f"{ch} has a gap under 100 px"
        assert (glyph - shapes.grow(shapes.grow(glyph, -49), 49)).area() < 1, f"{ch} has a stroke under 100 px"


def test_pixel_glyphs_have_no_corner_only_contacts():
    for ch, rows in font.PIXEL_GLYPHS.items():
        assert shapes.diagonal_pinches(rows) == 0, ch


def test_name_tag_is_one_size_and_scales_only_the_name():
    tag = importlib.import_module("designs.nametag.tag")
    sizes = {name: tag.build(name).size("fixed") for name in ("MATT", "SIMON", "ALEXANDER")}
    assert len(set(sizes.values())) == 1 and sizes["MATT"][:2] == (tag.TAG_W, tag.TAG_H)
    assert tag.name_fit("MATT")[0] == tag.name_fit("SIMON")[0] == tag.LETTER_CAP
    assert tag.name_fit("ALEXANDER")[0] < tag.READABLE_MM < tag.name_fit("JENNIFER")[0]
    with pytest.raises(ValueError):
        tag.build("ZOË")
