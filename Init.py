"""Application-side initialization for the Press Brake Sim workbench.

FreeCAD imports this module when the workbench package is discovered.  It is
deliberately free of ``FreeCADGui`` imports: GUI registration belongs in
``InitGui.py`` so command-line and document-side loading remain possible.
"""

# This module is intentionally small.  Keeping it importable without the GUI
# module is the application/GUI boundary for the workbench bootstrap.
