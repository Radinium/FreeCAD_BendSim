"""GUI bootstrap for the Press Brake Sim FreeCAD workbench.

Only FreeCAD GUI registration belongs here.  Geometry and document-object
implementations are loaded lazily by their commands, after a user invokes
them.
"""

import os

import FreeCADGui as Gui


WORKBENCH_NAME = "Press Brake Sim"
WORKBENCH_TOOLTIP = (
    "Press brake kinematic simulation, sequencing, and collision detection"
)
COMMAND_IDS = (
    "PressBrakeSim_Placeholder",
    "PressBrakeSim_InsertPunch",
    "PressBrakeSim_InsertDie",
    "PressBrakeSim_ExtractBendData",
)
ICON_PATH = os.path.join(
    os.path.dirname(__file__),
    "Resources",
    "icons",
    "workbench_icon.svg",
)


class PressBrakeSimWorkbench(Gui.Workbench):
    """Workbench entry point and GUI command registration."""

    MenuText = WORKBENCH_NAME
    ToolTip = WORKBENCH_TOOLTIP
    Icon = ICON_PATH

    def Initialize(self):
        """Register commands when the workbench is first activated."""
        from PressBrakeSimCommands import register_commands

        register_commands()
        self.appendToolbar(WORKBENCH_NAME, COMMAND_IDS)
        self.appendMenu(WORKBENCH_NAME, COMMAND_IDS)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(PressBrakeSimWorkbench())
