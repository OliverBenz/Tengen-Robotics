"""The FreeCAD document of one module: its groups and the lists that the checks and the export walk.

    m = PartsDoc("Base", ("Printed", "Vendor", "Tools"))
    m.add("P01_top_plate", plate_shape, BLUE, "Printed", transp=30)
    m.add("V_6807_lower", ring_shape, GREY)                  # bought parts go to "Vendor" by default

Every body is a Part::Feature named after the part (P.. printed, V_.. vendor, X_.. interface stub, tools in "Tools").
Printed parts and tools are listed in .printed (print checks, STL export), tools also in .tools, and bodies that turn
with the module's joint (rotor=True) in .rotor (sweep checks, kinematics).
"""
import FreeCAD as App
import Part

__all__ = ["PartsDoc"]


class PartsDoc:
    """A fresh document `name` (an open document of that name is closed first) with one group per name in `groups`."""

    def __init__(self, name: str, groups):
        if name in App.listDocuments():
            App.closeDocument(name)
        self.doc = App.newDocument(name)
        self.groups = {n: self.doc.addObject("App::DocumentObjectGroup", n) for n in groups}
        self.printed, self.tools, self.rotor = [], [], []

    def add(self, name: str, shape: Part.Shape, color, group: str = "Vendor", transp: int = 0, rotor: bool = False):
        """File shape as body `name` in `group`; colour and transparency show in the GUI only. Returns the object."""
        o = self.doc.addObject("Part::Feature", name)
        o.Shape = shape
        if App.GuiUp:
            o.ViewObject.ShapeColor = color
            o.ViewObject.Transparency = transp
        self.groups[group].addObject(o)
        if group in ("Printed", "Tools"):
            self.printed.append(o)
        if group == "Tools":
            self.tools.append(o)
        if rotor:
            self.rotor.append(o)
        return o

    def shape(self, name: str) -> Part.Shape:
        """The shape of body `name`."""
        return self.doc.getObject(name).Shape
