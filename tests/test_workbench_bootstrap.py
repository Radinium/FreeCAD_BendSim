"""Headless contract tests for the workbench bootstrap modules."""

import importlib
import os
import sys
import types
import unittest


REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class FakeWorkbench:
    """Minimal stand-in for ``Gui.Workbench`` used during import tests."""

    def __init__(self):
        self.toolbars = []
        self.menus = []

    def appendToolbar(self, name, command_ids):
        self.toolbars.append((name, tuple(command_ids)))

    def appendMenu(self, name, command_ids):
        self.menus.append((name, tuple(command_ids)))


class WorkbenchBootstrapTests(unittest.TestCase):
    """Verify the Phase 1 workbench registration contract without FreeCAD."""

    def setUp(self):
        self.original_modules = {
            name: sys.modules.get(name)
            for name in ("FreeCADGui", "Init", "InitGui", "PressBrakeSimCommands")
        }
        self.gui = types.ModuleType("FreeCADGui")
        self.gui.Workbench = FakeWorkbench
        self.gui.registered_workbenches = []
        self.gui.addWorkbench = self.gui.registered_workbenches.append
        sys.modules["FreeCADGui"] = self.gui
        sys.path.insert(0, REPOSITORY_ROOT)

    def tearDown(self):
        sys.path.remove(REPOSITORY_ROOT)
        for name, module in self.original_modules.items():
            if module is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = module

    def test_application_bootstrap_does_not_require_gui_module(self):
        sys.modules.pop("FreeCADGui", None)
        app_bootstrap = importlib.import_module("Init")
        self.assertIsNotNone(app_bootstrap)
        self.assertNotIn("FreeCADGui", sys.modules)

    def test_gui_bootstrap_registers_workbench_and_populates_ui(self):
        gui_bootstrap = importlib.import_module("InitGui")

        self.assertEqual(1, len(self.gui.registered_workbenches))
        workbench = self.gui.registered_workbenches[0]
        self.assertIsInstance(workbench, gui_bootstrap.PressBrakeSimWorkbench)
        self.assertEqual("Gui::PythonWorkbench", workbench.GetClassName())

        commands = types.ModuleType("PressBrakeSimCommands")
        commands.register_calls = 0

        def register_commands():
            commands.register_calls += 1

        commands.register_commands = register_commands
        sys.modules["PressBrakeSimCommands"] = commands
        workbench.Initialize()

        expected = tuple(gui_bootstrap.COMMAND_IDS)
        self.assertEqual(1, commands.register_calls)
        self.assertEqual([("Press Brake Sim", expected)], workbench.toolbars)
        self.assertEqual([("Press Brake Sim", expected)], workbench.menus)
        self.assertTrue(workbench.Icon.endswith("Resources/icons/workbench_icon.svg"))


if __name__ == "__main__":
    unittest.main()
