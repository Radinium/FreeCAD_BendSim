"""Place root PressBrakeTools Punch and Die objects on a bend line."""

import FreeCAD as App

from Kinematics.RigidMotion import align_length_axis


def position_tooling_for_bend(
    punch_obj,
    die_obj,
    bend,
    table_z=0.0,
    approach_height=40.0,
):
    """Align tooling to ``bend`` and return punch approach/down Z values.

    ``bend`` is a ``DataExtraction.BendExtractor.BendData`` instance. The
    root Punch and Die models extrude along local Y and expose ``Length`` and
    ``Height`` properties.
    """
    rotation = align_length_axis(App.Vector(0, 1, 0), bend.axis_dir)
    bend_center = bend.midpoint
    die_length = float(die_obj.Length)
    punch_length = float(punch_obj.Length)
    die_height = float(die_obj.Height)

    die_base = bend_center - rotation.multVec(
        App.Vector(0, die_length / 2.0, 0)
    )
    die_base.z = table_z - die_height
    die_obj.Placement = App.Placement(die_base, rotation)

    punch_base = bend_center - rotation.multVec(
        App.Vector(0, punch_length / 2.0, 0)
    )
    up_z = table_z + approach_height
    down_z = table_z
    punch_base.z = up_z
    punch_obj.Placement = App.Placement(punch_base, rotation)
    return up_z, down_z
