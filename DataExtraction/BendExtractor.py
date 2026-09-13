"""Extract bend geometry directly from a folded sheet metal solid."""

import math

import FreeCAD as App
import Part


class BendData:
    """Plain bend record suitable for sequencing and kinematics code."""

    def __init__(
        self,
        radius,
        thickness,
        angle_deg,
        axis_point,
        axis_dir,
        line_start,
        line_end,
    ):
        self.radius = radius
        self.thickness = thickness
        self.angle_deg = angle_deg
        self.axis_point = axis_point
        self.axis_dir = axis_dir
        self.line_start = line_start
        self.line_end = line_end

    @property
    def midpoint(self):
        return (self.line_start + self.line_end) * 0.5

    @property
    def length(self):
        return (self.line_end - self.line_start).Length

    def as_dict(self):
        """Return a serializable bend record for downstream calculations."""
        return {
            "radius": self.radius,
            "thickness": self.thickness,
            "angle": self.angle_deg,
            "line_start": (
                self.line_start.x,
                self.line_start.y,
                self.line_start.z,
            ),
            "line_end": (
                self.line_end.x,
                self.line_end.y,
                self.line_end.z,
            ),
            "axis": (self.axis_dir.x, self.axis_dir.y, self.axis_dir.z),
            "length": self.length,
        }

    def __repr__(self):
        return (
            "BendData(radius={:.3f}, thickness={:.3f}, "
            "angle={:.2f}deg, length={:.2f})"
        ).format(self.radius, self.thickness, self.angle_deg, self.length)


def _same_axis(face_a, face_b, distance_tolerance, direction_tolerance):
    axis_a = face_a.Surface.Axis.normalize()
    axis_b = face_b.Surface.Axis.normalize()
    if abs(axis_a.dot(axis_b)) < 1.0 - direction_tolerance:
        return False

    delta = face_b.Surface.Center - face_a.Surface.Center
    perpendicular = delta - axis_a * delta.dot(axis_a)
    return perpendicular.Length < distance_tolerance


def _angular_span(face):
    u_min, u_max, _v_min, _v_max = face.ParameterRange
    return abs(u_max - u_min)


def _axis_extent(faces, center, axis):
    projections = [
        (vertex.Point - center).dot(axis)
        for face in faces
        for vertex in face.Vertexes
    ]
    return (
        center + axis * min(projections),
        center + axis * max(projections),
    )


def extract_bends(shape, distance_tolerance=1e-3, direction_tolerance=1e-6):
    """Extract paired cylindrical bend faces from ``shape``.

    A real sheet bend is represented by inner and outer concentric
    cylindrical faces. Unpaired cylinders, such as holes, are ignored.
    """
    cylindrical_faces = [
        face for face in shape.Faces if isinstance(face.Surface, Part.Cylinder)
    ]
    groups = []
    for face in cylindrical_faces:
        for group in groups:
            if _same_axis(
                face,
                group[0],
                distance_tolerance,
                direction_tolerance,
            ):
                group.append(face)
                break
        else:
            groups.append([face])

    bends = []
    for group in groups:
        if len(group) != 2:
            continue
        first, second = group
        span_first = _angular_span(first)
        span_second = _angular_span(second)
        if math.degrees(max(span_first, span_second)) >= 350.0:
            continue

        inner, outer = sorted(
            (first.Surface.Radius, second.Surface.Radius)
        )
        axis = first.Surface.Axis.normalize()
        line_start, line_end = _axis_extent(
            group,
            first.Surface.Center,
            axis,
        )
        bends.append(
            BendData(
                radius=inner,
                thickness=outer - inner,
                angle_deg=math.degrees((span_first + span_second) / 2.0),
                axis_point=first.Surface.Center,
                axis_dir=axis,
                line_start=line_start,
                line_end=line_end,
            )
        )

    bends.sort(key=lambda bend: (bend.midpoint.z, bend.midpoint.x, bend.midpoint.y))
    return bends


def consensus_thickness(bends, tolerance=0.05):
    """Return the mean detected thickness and warn about large variation."""
    if not bends:
        return None
    values = [bend.thickness for bend in bends]
    mean_thickness = sum(values) / len(values)
    spread = max(values) - min(values)
    if spread > tolerance:
        App.Console.PrintWarning(
            "Detected bend thicknesses vary by {:.3f} mm.\n".format(spread)
        )
    return mean_thickness


def summarize(bends):
    """Format extracted bends for the FreeCAD report or console view."""
    if not bends:
        return "No bends detected."
    lines = ["{} bend(s) detected:".format(len(bends))]
    for index, bend in enumerate(bends, start=1):
        lines.append(
            "  [{}] radius={:.3f}mm thickness={:.3f}mm "
            "angle={:.2f}deg length={:.2f}mm".format(
                index,
                bend.radius,
                bend.thickness,
                bend.angle_deg,
                bend.length,
            )
        )
    return "\n".join(lines)
