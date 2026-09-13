"""GUI commands for creating Press Brake Sim document objects."""

import os

import FreeCAD as App
import FreeCADGui as Gui


_ICON_DIR = os.path.join(os.path.dirname(__file__), "Resources", "icons")


class PlaceholderCommand:
    """Basic command retained as a workbench smoke test."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(_ICON_DIR, "workbench_icon.svg"),
            "MenuText": "Press Brake Sim",
            "ToolTip": "Press Brake Sim placeholder command",
        }

    def Activated(self):
        App.Console.PrintMessage("Press Brake Sim placeholder command\n")

    def IsActive(self):
        return App.ActiveDocument is not None


class InsertPunchCommand:
    """Create a parametric Punch object in the active document."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(_ICON_DIR, "insert_punch.svg"),
            "MenuText": "Insert Punch",
            "ToolTip": "Insert a parametric press brake punch tool",
        }

    def Activated(self):
        import PressBrakeTools
        import PressBrakeSimViewProviders

        doc = App.ActiveDocument or App.newDocument("PressBrakeSim")
        doc.openTransaction("Insert press brake punch")
        try:
            punch = PressBrakeTools.create_punch(doc)
            PressBrakeSimViewProviders.attach_punch_view(punch)
            doc.recompute()
        except Exception:
            doc.abortTransaction()
            raise
        else:
            doc.commitTransaction()
        Gui.SendMsgToActiveView("ViewFit")

    def IsActive(self):
        return True


class InsertDieCommand:
    """Create a parametric Die object in the active document."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(_ICON_DIR, "insert_die.svg"),
            "MenuText": "Insert Die",
            "ToolTip": "Insert a parametric press brake die",
        }

    def Activated(self):
        import PressBrakeTools
        import PressBrakeSimViewProviders

        doc = App.ActiveDocument or App.newDocument("PressBrakeSim")
        doc.openTransaction("Insert press brake die")
        try:
            die = PressBrakeTools.create_die(doc)
            PressBrakeSimViewProviders.attach_die_view(die)
            doc.recompute()
        except Exception:
            doc.abortTransaction()
            raise
        else:
            doc.commitTransaction()
        Gui.SendMsgToActiveView("ViewFit")

    def IsActive(self):
        return True


class ExtractBendDataCommand:
    """Extract bend geometry from the selected folded sheet metal solid."""

    def GetResources(self):
        return {
            "Pixmap": os.path.join(_ICON_DIR, "workbench_icon.svg"),
            "MenuText": "Extract Bend Data",
            "ToolTip": "Extract bend lines, radii, angles, and thickness",
        }

    def Activated(self):
        from DataExtraction.BendExtractor import (
            consensus_thickness,
            extract_bends,
            summarize,
        )

        selection = Gui.Selection.getSelection()
        if len(selection) != 1:
            App.Console.PrintError(
                "Extract Bend Data: select exactly one sheet metal object.\n"
            )
            return
        obj = selection[0]
        if not hasattr(obj, "Shape") or obj.Shape.isNull():
            App.Console.PrintError(
                "Extract Bend Data: selected object has no usable shape.\n"
            )
            return

        bends = extract_bends(obj.Shape)
        App.Console.PrintMessage(summarize(bends) + "\n")
        thickness = consensus_thickness(bends)
        if thickness is not None:
            App.Console.PrintMessage(
                "Consensus thickness: {:.3f} mm\n".format(thickness)
            )

    def IsActive(self):
        return App.ActiveDocument is not None


def register_commands():
    """Register the stable command identifiers exposed by the workbench."""
    commands = {
        "PressBrakeSim_Placeholder": PlaceholderCommand(),
        "PressBrakeSim_InsertPunch": InsertPunchCommand(),
        "PressBrakeSim_InsertDie": InsertDieCommand(),
        "PressBrakeSim_ExtractBendData": ExtractBendDataCommand(),
    }
    for command_id, command in commands.items():
        Gui.addCommand(command_id, command)
