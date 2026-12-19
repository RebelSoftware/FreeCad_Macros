# FreeCAD Macros

A collection of macros for [FreeCAD](https://www.freecad.org/).

This repository is intended to grow: each macro lives in its own category folder
(such as `TechDraw/`) with a dedicated README, and more macros will be added in
the same way over time.

## Available macros

| Macro | Category | Description |
|---|---|---|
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

## Repository layout

```text
.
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
[TechDraw Scale Bar](TechDraw/README.md) macro is licensed under
LGPL-2.1-or-later.
