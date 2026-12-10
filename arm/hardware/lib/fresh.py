"""Import our own modules fresh in a long-running FreeCAD GUI session.

The GUI keeps every imported module. After an edit to params, cadlib or a calculation, a build script run again in the
same session would still see the old values. importlib.reload does not help for packages: it re-runs only the package's
__init__.py, and the submodules it imports from (params.fits, cadlib.gt2 ...) stay as they were.

A build script calls forget_inputs() before its imports: every module loaded from hardware/lib/ or analysis/ is
dropped, so params, cadlib and all calculations (including the ones they import from each other) load again. Part
modules of a hardware folder are dropped by name with forget(). A fresh freecadcmd process is not affected.

    import fresh
    fresh.forget_inputs()
    fresh.forget("base_parts")
    import params as P
"""
import os
import sys

__all__ = ["forget", "forget_inputs"]

_ARM = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))       # arm/
_INPUTS = (os.path.join(_ARM, "hardware", "lib") + os.sep, os.path.join(_ARM, "analysis") + os.sep)


def forget(*names: str) -> None:
    """Drop the named modules and all their submodules from sys.modules, so the next import runs their code again."""
    for k in [k for k in sys.modules if k.split(".")[0] in names]:
        del sys.modules[k]


def forget_inputs() -> None:
    """Drop every module loaded from hardware/lib/ or analysis/ (this one excepted)."""
    for k, m in list(sys.modules.items()):
        f = getattr(m, "__file__", None)
        if f and os.path.abspath(f).startswith(_INPUTS) and k != __name__:
            del sys.modules[k]
