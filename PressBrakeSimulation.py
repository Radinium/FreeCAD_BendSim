"""Simple press-brake stroke animation for the Press Brake Sim workbench."""

import math
import time

import FreeCAD as App
import FreeCADGui as Gui
import Part


def create_dummy_sheet(doc, name="DummySheet", length=80.0, width=40.0, thickness=2.0):
    """Create a flat sheet with separate flange objects for the animation."""
    sheet = doc.addObject("App::Part", name)
    base = doc.addObject("Part::Feature", name + "_Base")
    base.Shape = Part.makeBox(length, width, thickness)
    sheet.addObject(base)

    left_flange = doc.addObject("Part::Feature", name + "_LeftFlange")
    left_flange.Shape = Part.makeBox(length, width / 2.0, thickness)
    left_flange.Placement.Base = App.Vector(0, -width / 2.0, 0)
    sheet.addObject(left_flange)

    right_flange = doc.addObject("Part::Feature", name + "_RightFlange")
    right_flange.Shape = Part.makeBox(length, width / 2.0, thickness)
    right_flange.Placement.Base = App.Vector(0, width, 0)
    sheet.addObject(right_flange)

    doc.recompute()
    return {
        "group": sheet,
        "base": base,
        "left_flange": left_flange,
        "right_flange": right_flange,
        "thickness": thickness,
    }


def _property_value(obj, name):
    if not hasattr(obj, name):
        raise ValueError("Object {!r} has no {} property".format(obj.Name, name))
    return float(getattr(obj, name))


def _world_shape(obj):
    """Return an object's shape transformed into document coordinates."""
    shape = obj.Shape.copy()
    shape.Placement = obj.Placement
    return shape


def _has_volume_intersection(first_shape, second_shape, tolerance):
    """Return whether two solids overlap by more than ``tolerance``."""
    if first_shape.isNull() or second_shape.isNull():
        return False
    if not first_shape.BoundBox.intersect(second_shape.BoundBox):
        return False
    return first_shape.common(second_shape).Volume > tolerance


def detect_collision(sheet, punch=None, die=None, machine_frame=None, tolerance=1e-7):
    """Check the current sheet flanges for a solid collision.

    Args:
        sheet: Dictionary returned by :func:`create_dummy_sheet`, or a
            dictionary containing ``left_flange`` and ``right_flange``.
        punch: Optional Punch document object.
        die: Optional Die document object.
        machine_frame: Optional static machine-frame document object.
        tolerance: Minimum intersection volume in cubic FreeCAD units.

    Returns:
        ``True`` when any flange intersects a supplied tool/frame with a
        volume greater than ``tolerance``; otherwise ``False``.
    """
    if tolerance < 0:
        raise ValueError("tolerance must not be negative")

    flanges = [
        sheet.get("left_flange"),
        sheet.get("right_flange"),
    ]
    if any(flange is None for flange in flanges):
        raise ValueError("sheet must contain left_flange and right_flange")

    obstacles = [
        obstacle
        for obstacle in (punch, die, machine_frame)
        if obstacle is not None
    ]
    for flange in flanges:
        flange_shape = _world_shape(flange)
        if flange_shape.isNull():
            continue
        for obstacle in obstacles:
            obstacle_shape = _world_shape(obstacle)
            if _has_volume_intersection(
                flange_shape,
                obstacle_shape,
                tolerance,
            ):
                return True
    return False


def _rotate_flange(flange, angle, pivot):
    """Rotate a flange around an X-axis bend line through ``pivot``."""
    current = flange.Placement
    rotation = App.Rotation(App.Vector(1, 0, 0), angle)
    flange.Placement = App.Placement(
        pivot + rotation.multVec(current.Base - pivot),
        rotation.multiply(current.Rotation),
    )


def simulate_press_stroke(
    punch,
    die,
    sheet,
    material_thickness,
    stroke=25.0,
    steps=40,
    delay=0.03,
):
    """Animate a punch stroke and rotate sheet flanges at bottom dead center.

    ``punch`` and ``die`` are the FeaturePython objects created by
    ``PressBrakeTools.create_punch`` and ``create_die``. ``sheet`` is the
    dictionary returned by :func:`create_dummy_sheet`.

    The bottom position is the die's Z position plus its V opening depth and
    the material thickness. This keeps the punch tip clear of the die apex by
    one material thickness.
    """
    if steps < 1:
        raise ValueError("steps must be at least 1")
    if material_thickness <= 0:
        raise ValueError("material_thickness must be positive")
    if stroke <= 0:
        raise ValueError("stroke must be positive")
    if "left_flange" not in sheet or "right_flange" not in sheet:
        raise ValueError("sheet must contain left_flange and right_flange")

    die_z = die.Placement.Base.z
    die_height = _property_value(die, "Height")
    die_width = _property_value(die, "VOpeningWidth")
    die_angle = math.radians(_property_value(die, "VAngle") / 2.0)
    v_depth = (die_width / 2.0) / math.tan(die_angle)
    bottom_dead_center = die_z + die_height - v_depth + material_thickness

    start_z = bottom_dead_center + stroke
    punch.Placement.Base.z = start_z
    for step in range(steps + 1):
        progress = step / float(steps)
        punch.Placement.Base.z = start_z + (bottom_dead_center - start_z) * progress
        App.ActiveDocument.recompute()
        Gui.updateGui()
        if delay > 0 and step < steps:
            time.sleep(delay)

    flange_angle = (180.0 - _property_value(die, "VAngle")) / 2.0
    bend_pivot = App.Vector(
        punch.Placement.Base.x,
        punch.Placement.Base.y,
        bottom_dead_center - material_thickness,
    )
    _rotate_flange(sheet["left_flange"], flange_angle, bend_pivot)
    _rotate_flange(sheet["right_flange"], -flange_angle, bend_pivot)
    App.ActiveDocument.recompute()
    Gui.updateGui()

    return bottom_dead_center
