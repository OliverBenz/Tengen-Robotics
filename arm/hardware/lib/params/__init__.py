"""Design parameters of Sente: the single source for every fit, bought-part dimension and layout value (lesson E4).

Every CAD build script, calculation and BOM generator reads its numbers from here; nothing else hard-codes a fit or a
vendor dimension. Plain Python without FreeCAD, so the calculations in analysis/ can import it too.

    import params as P
    P.cad("bond_25")            # CAD diameter of a fit, printer correction included
    P.BRG["6807"].D             # bearing outer diameter
    P.ARM["L1"]                 # link length

Contents, one file per topic:

    printer.py   what the printer does (bias, scatter, overhang limits) and the correction measured on the fit coupon
    vendor.py    bought parts: bearings, tubes, springs, rails, belts, Z-head parts (nominal dimensions and sources)
    fits.py      printed fits: the FIT table, cad(), crush-rib bearing seats, glue bores with centring ribs, threads
    layout.py    the arm (link lengths, joint limits, interface heights) and the table layout (board, trays, bins)
    masses.py    catalogue masses of bought parts and material densities

`python3 -m params` (from hardware/lib) prints the fit table.
"""
from .printer import *  # noqa: F401,F403
from .vendor import *  # noqa: F401,F403
from .fits import *  # noqa: F401,F403
from .layout import *  # noqa: F401,F403
from .masses import *  # noqa: F401,F403
