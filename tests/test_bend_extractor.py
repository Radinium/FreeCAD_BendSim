"""Headless tests for B-rep bend-data inference."""

import importlib
import math
import os
import sys
import types
import unittest


REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Vector:
    """Small vector implementation matching the extractor's FreeCAD usage."""

    def __init__(self, x, y, z):
        self.x, self.y, self.z = x, y, z

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, value):
        return Vector(self.x * value, self.y * value, self.z * value)

    @property
    def Length(self):
        return math.sqrt(self.dot(self))

    def dot(self, other):
        return self.x * other.x + self.y * other.y + self.z * other.z

    def normalize(self):
        length = self.Length
        return Vector(self.x / length, self.y / length, self.z / length)


class Cylinder:
    """Minimal cylindrical surface substitute."""

    def __init__(self, radius):
        self.Radius = radius
        self.Center = Vector(0, 0, 0)
        self.Axis = Vector(0, 1, 0)


class Face:
    """Minimal cylindrical face substitute with a 90-degree angular span."""

    def __init__(self, radius):
        self.Surface = Cylinder(radius)
        self.ParameterRange = (0, math.pi / 2, 0, 1)
        self.Vertexes = [
            types.SimpleNamespace(Point=Vector(0, 0, 0)),
            types.SimpleNamespace(Point=Vector(0, 200, 0)),
        ]


class BendExtractorTests(unittest.TestCase):
    """Exercise concentric-cylinder pairing without a FreeCAD installation."""

    def setUp(self):
        self.original_modules = {
            name: sys.modules.get(name)
            for name in ("FreeCAD", "Part", "DataExtraction.BendExtractor")
        }
        app = types.ModuleType("FreeCAD")
        app.Console = types.SimpleNamespace(PrintWarning=lambda message: None)
        part = types.ModuleType("Part")
        part.Cylinder = Cylinder
        sys.modules["FreeCAD"] = app
        sys.modules["Part"] = part
        sys.path.insert(0, REPOSITORY_ROOT)
        self.extractor = importlib.import_module("DataExtraction.BendExtractor")

    def tearDown(self):
        sys.path.remove(REPOSITORY_ROOT)
        for name, module in self.original_modules.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    def test_extracts_a_bend_from_paired_concentric_cylinders(self):
        shape = types.SimpleNamespace(Faces=[Face(3), Face(4)])

        bends = self.extractor.extract_bends(shape)

        self.assertEqual(1, len(bends))
        bend = bends[0]
        self.assertEqual(3, bend.radius)
        self.assertEqual(1, bend.thickness)
        self.assertAlmostEqual(90, bend.angle_deg)
        self.assertEqual((1, 2), bend.face_indices)
        self.assertEqual(1.0, bend.confidence)
        self.assertAlmostEqual(200, bend.length)

    def test_ignores_full_cylinders_that_are_not_sheet_bends(self):
        full_face = Face(3)
        full_face.ParameterRange = (0, 2 * math.pi, 0, 1)
        shape = types.SimpleNamespace(Faces=[full_face, Face(4)])

        self.assertEqual([], self.extractor.extract_bends(shape))


if __name__ == "__main__":
    unittest.main()
