"""Headless tests for application-side parametric tooling helpers."""

import importlib
import os
import sys
import types
import unittest


REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Quantity:
    """Minimal FreeCAD angle-quantity substitute."""

    def __init__(self, degrees):
        self.degrees = degrees

    def getValueAs(self, unit):
        self.unit = unit
        return self.degrees


class ToolingModelTests(unittest.TestCase):
    """Verify geometry helpers without requiring a FreeCAD installation."""

    def setUp(self):
        self.original_modules = {
            name: sys.modules.get(name)
            for name in ("FreeCAD", "FreeCADGui", "Part", "PressBrakeTools")
        }
        self.app = types.ModuleType("FreeCAD")
        self.app.Vector = lambda x, y, z: (x, y, z)
        self.part = types.ModuleType("Part")
        self.part.makePolygon = lambda points: ("wire", points)
        self.part.Face = lambda wire: ("face", wire)
        self.part.makePrism = lambda face, vector: ("solid", face, vector)
        sys.modules["FreeCAD"] = self.app
        sys.modules["Part"] = self.part
        sys.modules.pop("FreeCADGui", None)
        sys.path.insert(0, REPOSITORY_ROOT)
        self.tools = importlib.import_module("PressBrakeTools")

    def tearDown(self):
        sys.path.remove(REPOSITORY_ROOT)
        for name, module in self.original_modules.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    def test_model_import_does_not_require_gui_module(self):
        self.assertNotIn("FreeCADGui", sys.modules)

    def test_profile_prism_closes_profile_and_extrudes_along_bend_line(self):
        points = [(0, 0, 0), (10, 0, 0), (10, 0, 5)]

        solid = self.tools._profile_prism(points, 200)

        expected = (
            "solid",
            ("face", ("wire", points + [points[0]])),
            (0, 200, 0),
        )
        self.assertEqual(expected, solid)

    def test_invalid_dimensions_and_angles_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Punch height"):
            self.tools._positive_value(0, "Punch height")
        with self.assertRaisesRegex(ValueError, "Punch angle"):
            self.tools._included_angle(Quantity(180), "Punch angle")
        self.assertEqual(90, self.tools._included_angle(Quantity(90), "Punch angle"))


if __name__ == "__main__":
    unittest.main()
