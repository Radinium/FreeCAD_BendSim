# FreeCAD-BendSim

> An open-source FreeCAD workbench for kinematic press brake simulation, bend-sequence planning, and collision detection.

[![Build Status](https://img.shields.io/badge/build-planned-lightgrey)](#getting-started)
[![License: LGPL](https://img.shields.io/badge/license-LGPL--3.0-blue.svg)](#license)
[![Contributors](https://img.shields.io/github/contributors/Radinium/FreeCAD_BendSim)](https://github.com/Radinium/FreeCAD_BendSim/graphs/contributors)

FreeCAD-BendSim aims to bring practical press brake simulation to the open-source CAD/CAM ecosystem. It is being developed as a Python workbench for [FreeCAD](https://www.freecad.org/), with a focus on transparent algorithms, extensible tooling, and workflows that are useful on a real shop floor.

## Why this exists

FreeCAD already provides powerful sheet metal modeling and unfolding capabilities, but there is no complete free and open-source alternative for kinematic press brake simulation, bend-sequence calculation, and collision detection. Commercial systems such as MBend, Radbend, Delem, and AutoPOL can be valuable, but their proprietary Offline Programming (OLP) workflows are often out of reach for makers, students, educators, and small fabrication shops. Press brake simulation should not be limited to organizations with large software budgets. FreeCAD-BendSim is an attempt to close that gap through open development, inspectable geometry, and collaboration with the people who design, program, operate, and maintain press brakes.

## Planned features

The project is ambitious and will evolve with community input. The initial roadmap includes:

- **Parametric punch and die library**
  - Create, edit, save, and reuse standard and custom tooling.
  - Define geometry through parameters such as radii, angles, heights, and openings.
- **3D visual machine simulation**
  - Simulate ram movement, backgauge positioning, tooling, and sheet movement.
  - Animate individual strokes and the complete bending process.
- **Automatic and manual bend sequencing**
  - Calculate candidate sequences from bend geometry and machine constraints.
  - Allow operators to review, reorder, and override proposed operations.
- **Collision detection**
  - Detect intersections between the workpiece, punch, die, machine frame, and other static or moving components.
  - Provide actionable feedback when a proposed stroke is unsafe.
- **SheetMetal Workbench integration**
  - Reuse FreeCAD SheetMetal unfolding and bend metadata where appropriate.
  - Preserve the separation between document data, geometric computation, and GUI presentation.
- **Extensible machine and tooling models**
  - Support different machine envelopes, tool holders, axes, and shop-specific constraints.
- **Reproducible, inspectable results**
  - Keep calculations in Python where practical so users can audit and extend them.

This roadmap is a direction, not a promise that every feature is complete today. Early contributions that improve the foundations, documentation, test coverage, or user workflow are just as valuable as large feature implementations.

## Technology stack

- **Python** for workbench logic, parametric objects, sequencing, and kinematics.
- **FreeCAD Python API** for document objects, placements, workbench integration, and visualization.
- **OpenCASCADE** through FreeCAD's `Part` module for solid modeling and boolean collision calculations.
- **PySide / Qt** for task panels, configuration dialogs, tooling libraries, and simulation controls.
- **FreeCAD SheetMetal Workbench** for interoperability with existing sheet metal models and unfolding workflows.

## Workbench architecture

Phase 1 establishes the FreeCAD workbench boundary and its user entry point:

- `Init.py` is application-side bootstrap code and intentionally does not import `FreeCADGui`.
- `InitGui.py` registers `PressBrakeSimWorkbench`, the **Press Brake Sim** toolbar, and its matching menu.
- `PressBrakeSimCommands.py` owns command registration. Commands load document and geometry modules only after activation.

This separation keeps document-side work usable independently of the GUI and provides a stable command-registration location for later simulation phases.

## Parametric tooling

Phase 2 provides `Part::FeaturePython` Punch and Die objects. Their
application-side proxies persist editable dimensions and generate prism solids
from 2D profiles; GUI-only view providers assign their colors and icons. The
Insert Punch and Insert Die commands each create one undoable document
operation.

## Bend-data extraction

Phase 3 analyses folded B-rep geometry for paired, concentric cylindrical
faces. It reports each inferred bend's inside radius, material thickness,
angular span, bend-axis endpoints, source-face indices, and confidence. Since
this is geometry inference rather than SheetMetal feature history, consumers
should retain the confidence value and allow users to review the result.

## Contributing

Everyone is welcome here, regardless of experience level. You do not need to be a FreeCAD expert, a Python specialist, or a press brake programmer to make a useful contribution. Questions, small fixes, documentation improvements, example models, usability feedback, and careful testing all help move the project forward.

Areas where help is especially welcome:

- **Python developers** — geometry, kinematics, bend allowances, sequencing algorithms, FreeCAD integration, and automated tests.
- **UI/UX designers** — task panels, simulation controls, visual feedback, accessibility, and workflows that make complex calculations understandable.
- **CNC and press brake operators** — practical domain knowledge about tooling, setup constraints, safe sequences, machine behavior, and real-world edge cases.
- **Beta testers** — reproducible examples, regression reports, performance feedback, and validation against shop-floor results.
- **Technical writers and educators** — tutorials, terminology, worked examples, and onboarding material.

Before starting substantial work, please open an issue or discussion describing the proposed change. This helps avoid duplicated effort and makes it easier to coordinate the design. Contributions should be focused, documented where appropriate, and consistent with the project's open-source goals.

## Getting started

FreeCAD workbenches are normally loaded from the user's `Mod` directory. The project is under active development, so installation steps may change as packaging and releases mature.

### Development installation

1. Install a supported version of [FreeCAD](https://www.freecad.org/downloads.php).
2. Clone this repository into the FreeCAD `Mod` directory:

   ```bash
   cd path/to/FreeCAD/Mod
   git clone https://github.com/Radinium/FreeCAD_BendSim.git FreeCAD-BendSim
   ```

3. Restart FreeCAD.
4. Select **Press Brake Sim** from the workbench selector.

On Windows, the user workbench directory is commonly located under:

```text
%APPDATA%\FreeCAD\Mod
```

On Linux and macOS, the exact location can vary by package and FreeCAD version. Check FreeCAD's **Edit → Preferences → General → Macro** or installation documentation for the active user module path.

> **Development note:** The repository is currently a prototype. APIs, object names, installation details, and file layout may change before the first stable release.

## Project status

FreeCAD-BendSim is an early-stage community project. The best way to help shape it is to try the current code, share realistic examples, report limitations, and discuss the design of the simulation and sequencing model before implementation choices become difficult to change.

## License

FreeCAD-BendSim is intended to be open-source software released under the **GNU Lesser General Public License v3.0 (LGPL-3.0)**. See the repository license file for the authoritative terms once the project license is finalized.
