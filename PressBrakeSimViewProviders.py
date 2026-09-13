"""GUI-only view providers for Press Brake Sim document objects."""

import os


_ICON_DIR = os.path.join(os.path.dirname(__file__), "Resources", "icons")


class _ToolViewProvider:
    """Shared non-persistent presentation behavior for tooling objects."""

    icon_name = "workbench_icon.svg"
    shape_color = (0.80, 0.80, 0.80)
    line_color = (0.15, 0.15, 0.15)

    def __init__(self, view_object):
        self.ViewObject = view_object
        view_object.Proxy = self
        view_object.ShapeColor = self.shape_color
        view_object.LineColor = self.line_color

    def getIcon(self):
        return os.path.join(_ICON_DIR, self.icon_name)

    def __getstate__(self):
        return None

    def __setstate__(self, state):
        return None


class ViewProviderPunch(_ToolViewProvider):
    """Visual presentation for a parametric punch."""

    icon_name = "insert_punch.svg"
    shape_color = (0.85, 0.85, 0.88)


class ViewProviderDie(_ToolViewProvider):
    """Visual presentation for a parametric die."""

    icon_name = "insert_die.svg"
    shape_color = (0.35, 0.45, 0.55)
    line_color = (0.10, 0.10, 0.10)


def attach_punch_view(obj):
    """Attach the GUI view provider for an existing Punch object."""
    ViewProviderPunch(obj.ViewObject)


def attach_die_view(obj):
    """Attach the GUI view provider for an existing Die object."""
    ViewProviderDie(obj.ViewObject)
