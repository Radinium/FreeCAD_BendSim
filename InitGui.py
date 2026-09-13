"""GUI initialization for the Press Brake Sim workbench."""

import os

import FreeCADGui as Gui


class PressBrakeSimWorkbench(Gui.Workbench):
    """Workbench entry point and GUI command registration."""

    MenuText = "Press Brake Sim"
    ToolTip = "Press brake kinematic simulation, sequencing, and collision detection"
    Icon = os.path.join(
        os.path.dirname(__file__),
        "Resources",
        "icons",
        "workbench_icon.svg",
    )

    def Initialize(self):
        """Register commands when the workbench is first activated."""
        import PressBrakeSimCommands as commands

        commands.register_commands()
        self.command_list = [
            "PressBrakeSim_Placeholder",
            "PressBrakeSim_InsertPunch",
            "PressBrakeSim_InsertDie",
            "PressBrakeSim_ExtractBendData",
        ]
        self.appendToolbar("Press Brake Sim", self.command_list)
        self.appendMenu("Press Brake Sim", self.command_list)

    def GetClassName(self):
        return "Gui::PythonWorkbench"


Gui.addWorkbench(PressBrakeSimWorkbench())
