"""Finds every design under designs/. A design is a module with an INFO dict and a build() function."""
import importlib
import pkgutil

from .model import Model

REQUIRED = ("id", "title", "category", "colorways", "summary")


def designs():
    import designs as package
    found = {}
    for info in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
        if info.ispkg or info.name.rsplit(".", 1)[-1].startswith("_"):
            continue
        module = importlib.import_module(info.name)
        meta = getattr(module, "INFO", None)
        if meta is None or not hasattr(module, "build"):
            continue
        missing = [k for k in REQUIRED if k not in meta]
        if missing:
            raise ValueError(f"{info.name}: INFO is missing {missing}")
        if meta["id"] in found:
            raise ValueError(f"duplicate design id {meta['id']!r}")
        found[meta["id"]] = module
    return dict(sorted(found.items(), key=lambda kv: (kv[1].INFO["category"], kv[1].INFO.get("order", 50), kv[0])))


def models(module, **params):
    built = module.build(**params)
    return [built] if isinstance(built, Model) else list(built)
