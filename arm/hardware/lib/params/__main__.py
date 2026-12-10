"""python3 -m params (from hardware/lib): the fit table with the CAD values in use."""
from . import FIT, cad, rib_bore, rib_tip

for k, f in FIT.items():
    print(f"{k:14s} CAD {cad(k):7.3f}  class {f.cls:6s}  mate {f.mate:6.2f}  want {f.want}")
for b in ("6807", "608"):
    print(f"rib seat {b}: tip {rib_tip(b)}  bore {rib_bore(b)}")
