"""Application-side FeaturePython objects for press brake tooling.

This module owns persisted document properties and OCCT geometry only.  GUI
view providers are intentionally defined in ``PressBrakeSimViewProviders``.
"""

import math

import FreeCAD as App
import Part


_MINIMUM_LENGTH = 0.001


def _profile_prism(points, depth):
    """Create a solid by closing a 2D profile and prisming it along Y."""
    profile = Part.makePolygon(points + [points[0]])
    face = Part.Face(profile)
    return Part.makePrism(face, App.Vector(0, depth, 0))


def _angle_in_degrees(value):
    """Read a FreeCAD angle quantity without depending on its base unit."""
    return value.getValueAs("deg")


def _positive_value(value, property_name):
    """Return a valid positive length or raise a clear recompute error."""
    value = float(value)
    if value < _MINIMUM_LENGTH:
        raise ValueError(
            "{} must be at least {:.3f} mm.".format(property_name, _MINIMUM_LENGTH)
        )
    return value


def _included_angle(value, property_name):
    """Return a valid included angle for a V-shaped tool profile."""
    angle = _angle_in_degrees(value)
    if not 0.0 < angle < 180.0:
        raise ValueError(
            "{} must be greater than 0 and less than 180 degrees.".format(
                property_name
            )
        )
    return angle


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
        tip_radius = _positive_value(obj.TipRadius, "Tip radius")
        height = _positive_value(obj.Height, "Punch height")
        length = _positive_value(obj.Length, "Punch length")
        half_angle = math.radians(_included_angle(obj.Angle, "Punch angle") / 2.0)
        side_offset = tip_radius + (height / math.tan(half_angle))
        points = [
            App.Vector(-side_offset, 0, height),
            App.Vector(side_offset, 0, height),
            App.Vector(tip_radius, 0, 0),
            App.Vector(-tip_radius, 0, 0),
        ]
        obj.Shape = _profile_prism(points, length)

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
        opening_width = _positive_value(obj.VOpeningWidth, "V opening width")
        height = _positive_value(obj.Height, "Die height")
        length = _positive_value(obj.Length, "Die length")
        opening_half_width = opening_width / 2.0
        half_angle = math.radians(_included_angle(obj.VAngle, "V angle") / 2.0)
        v_depth = opening_half_width / math.tan(half_angle)
        if v_depth >= height:
            raise ValueError("Die height must exceed the V opening depth.")
        outer_half_width = max(opening_width, height)
        points = [
            App.Vector(-outer_half_width, 0, 0),
            App.Vector(outer_half_width, 0, 0),
            App.Vector(outer_half_width, 0, height),
            App.Vector(opening_half_width, 0, height),
            App.Vector(0, 0, height - v_depth),
            App.Vector(-opening_half_width, 0, height),
            App.Vector(-outer_half_width, 0, height),
        ]
        obj.Shape = _profile_prism(points, length)

    def onDocumentRestored(self, obj):
        self.Object = obj


def create_punch(doc, name="Punch"):
    """Create and return an application-side Punch FeaturePython object."""
    obj = doc.addObject("Part::FeaturePython", name)
    obj.Label = "Press Brake Punch"
    Punch(obj)
    obj.recompute()
    return obj


def create_die(doc, name="Die"):
    """Create and return an application-side Die FeaturePython object."""
    obj = doc.addObject("Part::FeaturePython", name)
    obj.Label = "Press Brake Die"
    Die(obj)
    obj.recompute()
    return obj
