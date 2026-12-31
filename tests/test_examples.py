"""Smoke tests: every example builds, renders and exports valid draw.io XML."""
import pathlib
import sys
import xml.etree.ElementTree as ET

import matplotlib
import pytest

matplotlib.use("Agg")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "examples"))

import build_all  # noqa: E402

CASES = [(f"{group}/{name}", d) for group, name, d in build_all.diagrams()]


@pytest.mark.parametrize("name,d", CASES, ids=[c[0] for c in CASES])
def test_example_renders_and_exports(name, d, tmp_path):
    assert d.blocks and d.arrows

    png = d.save(tmp_path / "out.png", dpi=40)
    assert pathlib.Path(png).stat().st_size > 0

    path = d.save_drawio(tmp_path / "out.drawio")
    cells = ET.parse(path).getroot().findall(".//mxCell")
    ids = [c.get("id") for c in cells]
    assert len(ids) == len(set(ids))
    edges = [c for c in cells if c.get("edge") == "1"]
    assert len(edges) == len(d.arrows)
    for e in edges:
        for end in ("source", "target"):
            assert e.get(end) is None or e.get(end) in ids


def test_blocks_do_not_overlap():
    for name, d in CASES:
        for i, a in enumerate(d.blocks):
            for b in d.blocks[i + 1:]:
                apart = a.x + a.w <= b.x or b.x + b.w <= a.x or a.y + a.h <= b.y or b.y + b.h <= a.y
                assert apart, f"{name}: {a.title!r} overlaps {b.title!r}"
