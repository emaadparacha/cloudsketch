"""Rebuild every example into docs/images (PNG) and docs/drawio (draw.io).

Run from the repository root:  python examples/build_all.py
"""
import importlib.util
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DOCS = HERE.parent / "docs"


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def diagrams():
    """Yield (group, name, Diagram) for every example, including provider variants."""
    for path in sorted(HERE.glob("*/*.py")):
        module = load(path)
        group = path.parent.name
        variants = getattr(module, "VARIANTS", None)
        if variants:
            for v in variants:
                yield group, f"{path.stem}_{v}", module.build(v)
        else:
            yield group, path.stem, module.build()


if __name__ == "__main__":
    for group, name, d in diagrams():
        for sub, save, ext in (("images", lambda p: d.save(p, dpi=110), "png"), ("drawio", d.save_drawio, "drawio")):
            folder = DOCS / sub / group
            folder.mkdir(parents=True, exist_ok=True)
            save(folder / f"{name}.{ext}")
        print("built", group, name)
