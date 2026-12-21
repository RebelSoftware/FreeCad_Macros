# FreeCAD Macros

A collection of macros for [FreeCAD](https://www.freecad.org/).

This repository is intended to grow: each macro lives in its own category folder
(such as `TechDraw/`) with a dedicated README, and more macros will be added in
the same way over time.

## Available macros

| Macro | Category | Description |
|---|---|---|
| [Align Section Plane to View](BIM/README.md) | BIM | Aligns selected BIM section planes to the current 3D view. |
| [TechDraw Scale Bar](TechDraw/README.md) | TechDraw | Adds a live scale bar to the active TechDraw page that follows the page scale. |

### TechDraw Scale Bar

A scale bar is a ruler printed on a drawing so readers can measure real-world
distances without calculating from the drawing scale. The **TechDraw Scale Bar**
macro creates one on a TechDraw page as a normal, movable symbol view. Its length,
labels, divisions and scale caption update automatically when the page scale
changes.

![Example scale bar produced by the macro: a bar labelled 0 to 2.5 m with the caption Scale 1:40](TechDraw/CreateTechDrawScaleBar/ksnip_20261219-145112.png)

*Example output: a scale bar for a 1:40 drawing, labelled from 0 to 2.5 m.*

See [TechDraw/README.md](TechDraw/README.md) for requirements, installation,
usage, editable properties and technical details.

### Align Section Plane to View

The **Align Section Plane to View** macro moves and rotates one or more selected BIM
section planes so they match the current 3D view. Frame the area you want to section
using the normal 3D navigation, select the section plane(s), and run the macro. The
section plane is positioned at the viewpoint and oriented to match the camera, so the
section reproduces the view on screen.

See [BIM/README.md](BIM/README.md) for requirements, installation, usage and
technical details.

## Repository layout

```text
.
├── BIM/
│   ├── AlignSectionPlaneToView.FCMacro
│   └── README.md
└── TechDraw/
    ├── CreateTechDrawScaleBar.FCMacro
    ├── CreateTechDrawScaleBar/
    │   ├── __init__.py
    │   ├── TechDrawScaleBar.py
    │   └── ksnip_20261219-145112.png
    └── README.md
```

Macros are grouped by FreeCAD workbench or category folder. Each macro folder
contains the macro file, any supporting files it needs, documentation, and
example images. Additional macros and categories will be added as they become
available.

## License

Each macro states its own license in its metadata. The currently included
[Align Section Plane to View](BIM/README.md) and
[TechDraw Scale Bar](TechDraw/README.md) macros are licensed under
LGPL-2.1-or-later.
