"""Extract bend geometry directly from a folded sheet metal solid.

The extractor intentionally operates on the resulting B-rep instead of
depending on SheetMetal workbench internals.  Its output is therefore an
inference with a confidence value, rather than an assertion of feature
history.
"""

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
        face_indices=(),
        confidence=1.0,
    ):
        self.radius = radius
        self.thickness = thickness
        self.angle_deg = angle_deg
        self.axis_point = axis_point
        self.axis_dir = axis_dir
        self.line_start = line_start
        self.line_end = line_end
        self.face_indices = tuple(face_indices)
        self.confidence = confidence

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
            "face_indices": self.face_indices,
            "confidence": self.confidence,
        }

    def __repr__(self):
        return (
            "BendData(radius={:.3f}, thickness={:.3f}, "
            "angle={:.2f}deg, length={:.2f}, confidence={:.0%})"
        ).format(
            self.radius,
            self.thickness,
            self.angle_deg,
            self.length,
            self.confidence,
        )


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


def _axis_intervals_overlap(face_a, face_b, tolerance):
    """Return whether two coaxial faces occupy an overlapping axial span."""
    axis = face_a.Surface.Axis.normalize()
    start_a, end_a = _axis_extent([face_a], face_a.Surface.Center, axis)
    start_b, end_b = _axis_extent([face_b], face_a.Surface.Center, axis)
    a_min = (start_a - face_a.Surface.Center).dot(axis)
    a_max = (end_a - face_a.Surface.Center).dot(axis)
    b_min = (start_b - face_a.Surface.Center).dot(axis)
    b_max = (end_b - face_a.Surface.Center).dot(axis)
    return max(a_min, b_min) <= min(a_max, b_max) + tolerance


def _pair_confidence(span_first, span_second):
    """Score the agreement between paired inner and outer cylinder faces."""
    difference = abs(math.degrees(span_first - span_second))
    return max(0.0, min(1.0, 1.0 - difference / 5.0))


def extract_bends(
    shape,
    distance_tolerance=1e-3,
    direction_tolerance=1e-6,
    min_bend_angle=1.0,
):
    """Extract paired cylindrical bend faces from ``shape``.

    A real sheet bend is represented by inner and outer concentric
    cylindrical faces. Unpaired cylinders, such as holes, are ignored.
    """
    cylindrical_faces = [
        (index, face)
        for index, face in enumerate(shape.Faces, start=1)
        if isinstance(face.Surface, Part.Cylinder)
    ]
    groups = []
    for face_data in cylindrical_faces:
        _face_index, face = face_data
        for group in groups:
            if _same_axis(
                face,
                group[0][1],
                distance_tolerance,
                direction_tolerance,
            ) and _axis_intervals_overlap(
                face,
                group[0][1],
                distance_tolerance,
            ):
                group.append(face_data)
                break
        else:
            groups.append([face_data])

    bends = []
    for group in groups:
        if len(group) < 2:
            continue
        candidate_pairs = []
        for first_index, first in group:
            for second_index, second in group:
                if first_index >= second_index:
                    continue
                if first.Surface.Radius == second.Surface.Radius:
                    continue
                candidate_pairs.append((first_index, first, second_index, second))
        if not candidate_pairs:
            continue

        first_index, first, second_index, second = min(
            candidate_pairs,
            key=lambda pair: abs(_angular_span(pair[1]) - _angular_span(pair[3])),
        )
        span_first = _angular_span(first)
        span_second = _angular_span(second)
        angle_deg = math.degrees((span_first + span_second) / 2.0)
        confidence = _pair_confidence(span_first, span_second)
        if (
            math.degrees(max(span_first, span_second)) >= 350.0
            or angle_deg < min_bend_angle
            or confidence < 0.5
        ):
            continue

        inner, outer = sorted(
            (first.Surface.Radius, second.Surface.Radius)
        )
        axis = first.Surface.Axis.normalize()
        line_start, line_end = _axis_extent(
            (first, second),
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
                face_indices=(first_index, second_index),
                confidence=confidence,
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
            "angle={:.2f}deg length={:.2f}mm confidence={:.0%}".format(
                index,
                bend.radius,
                bend.thickness,
                bend.angle_deg,
                bend.length,
                bend.confidence,
            )
        )
    return "\n".join(lines)
