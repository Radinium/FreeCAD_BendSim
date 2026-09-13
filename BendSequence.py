"""Extract bend information for press-brake sequence calculations."""

import math

import Part


def _vector_tuple(vector):
    """Return a plain tuple that is easy to serialize or inspect."""
    return (vector.x, vector.y, vector.z)


def _bend_line(face, surface, axis):
    """Return the cylinder axis segment covered by a bend face."""
    parameter_range = face.ParameterRange
    v_start = parameter_range[2]
    v_end = parameter_range[3]
    center = surface.Center
    start = center + axis * v_start
    end = center + axis * v_end
    return start, end


def _extract_cylindrical_bend(face, face_index):
    """Convert one cylindrical face into a sequence-ready bend record."""
    surface = face.Surface
    if not isinstance(surface, Part.Cylinder):
        return None

    axis = surface.Axis
    parameter_range = face.ParameterRange
    angle_radians = abs(parameter_range[1] - parameter_range[0])
    if angle_radians <= 1e-7:
        return None

    line_start, line_end = _bend_line(face, surface, axis)
    return {
        "face_index": face_index,
        "line_start": line_start,
        "line_end": line_end,
        "line_start_xyz": _vector_tuple(line_start),
        "line_end_xyz": _vector_tuple(line_end),
        "radius": surface.Radius,
        "angle": math.degrees(angle_radians),
        "angle_radians": angle_radians,
        "axis": axis,
        "axis_xyz": _vector_tuple(axis),
        "center": surface.Center,
        "center_xyz": _vector_tuple(surface.Center),
    }


def _selected_object():
    """Return the sole GUI-selected object, or raise a useful error."""
    try:
        import FreeCADGui as Gui
    except ImportError as error:
        raise RuntimeError(
            "FreeCADGui is required when no object is passed explicitly"
        ) from error

    selection = Gui.Selection.getSelection()
    if len(selection) != 1:
        raise ValueError("Select exactly one sheet metal object")
    return selection[0]


def extract_bend_data(selected_object=None):
    """Extract bend lines, radii, and angles from a selected sheet metal object.

    Args:
        selected_object: Optional FreeCAD document object.  If omitted, the
            sole object selected in the GUI is used.

    Returns:
        A list of dictionaries, one per cylindrical bend face.  Each record
        contains ``line_start``/``line_end`` vectors, ``radius``, ``angle``,
        ``axis``, and the corresponding plain XYZ tuples.

    Raises:
        ValueError: If no object, an invalid object, or multiple GUI
            selections are supplied.
    """
    obj = selected_object if selected_object is not None else _selected_object()
    if not hasattr(obj, "Shape") or obj.Shape.isNull():
        raise ValueError("The selected object has no usable shape")

    bends = []
    for face_index, face in enumerate(obj.Shape.Faces, start=1):
        bend = _extract_cylindrical_bend(face, face_index)
        if bend is not None:
            bends.append(bend)

    return bends


def extract_bend_data_as_dict(selected_object=None):
    """Return extracted bend records keyed by their 1-based face index."""
    return {
        bend["face_index"]: bend
        for bend in extract_bend_data(selected_object)
    }
