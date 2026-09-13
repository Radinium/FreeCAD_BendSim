"""FreeCAD placement helpers for press-brake kinematics."""

import FreeCAD as App


def rotate_about_axis(placement, axis_point, axis_dir, angle_deg):
    """Return ``placement`` rigidly rotated around a world-space axis line."""
    axis = axis_dir.normalize()
    rotation = App.Rotation(axis, angle_deg)
    translation = axis_point - rotation.multVec(axis_point)
    return App.Placement(translation, rotation).multiply(placement)


def align_length_axis(local_axis, target_dir):
    """Return a rotation mapping a local tooling axis to ``target_dir``."""
    return App.Rotation(local_axis, target_dir.normalize())


def set_z(placement, z):
    """Return a placement with its base Z replaced."""
    base = placement.Base
    return App.Placement(
        App.Vector(base.x, base.y, z),
        placement.Rotation,
    )
