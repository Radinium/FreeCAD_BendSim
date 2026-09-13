"""FeaturePython objects for the Press Brake Sim workbench.

The proxy classes own document data and geometry.  The view providers only
configure presentation through the object's ViewObject.
"""

import math

import FreeCAD as App
import Part


def _profile_prism(points, depth):
    """Create a solid by closing a 2D profile and prisming it along Y."""
    profile = Part.makePolygon(points + [points[0]])
    face = Part.Face(profile)
    return Part.makePrism(face, App.Vector(0, depth, 0))


def _angle_in_degrees(value):
    """Read a FreeCAD angle quantity without depending on its base unit."""
    return value.getValueAs("deg")


class Punch:
    """FeaturePython proxy for a press brake punch."""

    def __init__(self, obj):
        self.Object = obj
        obj.Proxy = self
        obj.addProperty(
            "App::PropertyLength",
            "TipRadius",
            "Punch",
            "Radius of the punch tip",
        )
        obj.addProperty(
            "App::PropertyAngle",
            "Angle",
            "Punch",
            "Included angle of the punch tip",
        )
        obj.addProperty(
            "App::PropertyLength",
            "Height",
            "Punch",
            "Overall punch height",
        )
        obj.addProperty(
            "App::PropertyLength",
            "Length",
            "Punch",
            "Length of the punch along the bend line",
        )
        obj.TipRadius = 2.0
        obj.Angle = 60.0
        obj.Height = 50.0
        obj.Length = 200.0

    def execute(self, obj):
        half_angle = math.radians(_angle_in_degrees(obj.Angle) / 2.0)
        side_offset = float(obj.TipRadius) + (
            float(obj.Height) / math.tan(half_angle)
        )
        points = [
            App.Vector(-side_offset, 0, float(obj.Height)),
            App.Vector(side_offset, 0, float(obj.Height)),
            App.Vector(float(obj.TipRadius), 0, 0),
            App.Vector(-float(obj.TipRadius), 0, 0),
        ]
        obj.Shape = _profile_prism(points, float(obj.Length))

    def onDocumentRestored(self, obj):
        self.Object = obj


class Die:
    """FeaturePython proxy for a press brake V-die."""

    def __init__(self, obj):
        self.Object = obj
        obj.Proxy = self
        obj.addProperty(
            "App::PropertyLength",
            "VOpeningWidth",
            "Die",
            "Width of the V opening",
        )
        obj.addProperty(
            "App::PropertyAngle",
            "VAngle",
            "Die",
            "Included angle of the V opening",
        )
        obj.addProperty(
            "App::PropertyLength",
            "Height",
            "Die",
            "Overall die height",
        )
        obj.addProperty(
            "App::PropertyLength",
            "Length",
            "Die",
            "Length of the die along the bend line",
        )
        obj.VOpeningWidth = 20.0
        obj.VAngle = 90.0
        obj.Height = 25.0
        obj.Length = 200.0

    def execute(self, obj):
        opening_half_width = float(obj.VOpeningWidth) / 2.0
        half_angle = math.radians(_angle_in_degrees(obj.VAngle) / 2.0)
        v_depth = opening_half_width / math.tan(half_angle)
        outer_half_width = max(float(obj.VOpeningWidth), float(obj.Height))
        points = [
            App.Vector(-outer_half_width, 0, 0),
            App.Vector(outer_half_width, 0, 0),
            App.Vector(outer_half_width, 0, float(obj.Height)),
            App.Vector(opening_half_width, 0, float(obj.Height)),
            App.Vector(0, 0, float(obj.Height) - v_depth),
            App.Vector(-opening_half_width, 0, float(obj.Height)),
            App.Vector(-outer_half_width, 0, float(obj.Height)),
        ]
        obj.Shape = _profile_prism(points, float(obj.Length))

    def onDocumentRestored(self, obj):
        self.Object = obj


class ViewProviderPunch:
    """View provider for the punch's visual presentation."""

    def __init__(self, view_object):
        self.ViewObject = view_object
        view_object.Proxy = self
        view_object.ShapeColor = (0.85, 0.85, 0.88)
        view_object.LineColor = (0.15, 0.15, 0.15)

    def getIcon(self):
        return ""

    def __getstate__(self):
        return None

    def __setstate__(self, state):
        return None


class ViewProviderDie:
    """View provider for the die's visual presentation."""

    def __init__(self, view_object):
        self.ViewObject = view_object
        view_object.Proxy = self
        view_object.ShapeColor = (0.35, 0.45, 0.55)
        view_object.LineColor = (0.10, 0.10, 0.10)

    def getIcon(self):
        return ""

    def __getstate__(self):
        return None

    def __setstate__(self, state):
        return None


def create_punch(doc, name="Punch"):
    """Create and return a Punch FeaturePython object in ``doc``."""
    obj = doc.addObject("Part::FeaturePython", name)
    Punch(obj)
    ViewProviderPunch(obj.ViewObject)
    obj.recompute()
    return obj


def create_die(doc, name="Die"):
    """Create and return a Die FeaturePython object in ``doc``."""
    obj = doc.addObject("Part::FeaturePython", name)
    Die(obj)
    ViewProviderDie(obj.ViewObject)
    obj.recompute()
    return obj
