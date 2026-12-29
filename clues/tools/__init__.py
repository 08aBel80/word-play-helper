"""Finds every Tool in this folder. A new file is picked up by itself."""
import importlib
import pkgutil

from clues.core import Tool


def load_tools():
    for module in pkgutil.iter_modules(__path__):
        importlib.import_module(f"{__name__}.{module.name}")
    found = [cls() for cls in Tool.__subclasses__() if cls.__module__.startswith(__name__ + ".")]
    return {tool.name: tool for tool in sorted(found, key=lambda t: (t.order, t.name))}


TOOLS = load_tools()
