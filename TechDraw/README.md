# TechDraw Scale Bar

A FreeCAD macro that adds a live scale bar to the active TechDraw page.

The scale bar is created as a TechDraw symbol view (`TechDraw::DrawViewSymbolPython`)
whose scale type is set to **Page**, so it always matches the page scale. When the
page scale changes, the bar, its labels and the drawing scale caption are regenerated
automatically.

![TechDraw scale bar example](CreateTechDrawScaleBar/ksnip_20261219-145112.png)

## Features

- Adds a scale bar to the active TechDraw page in one click.
- Follows the page `Scale` property, e.g. `0.01` becomes **1:100**, `0.5` becomes
  **1:2**, `2.0` becomes **2:1**.
- Automatically chooses a sensible round real-world length near the preferred paper
  length (default 60 mm on paper).
- Automatically chooses useful divisions and units (`mm`, `cm` or `m`).
- Draws alternating bar blocks, division ticks, labels and a `Scale 1:...` caption.
- Updates automatically after a page scale change.
- The result is a regular TechDraw view, so it can be dragged to any position on the
  page.
- Fully editable through the Property editor.

## Requirements

- FreeCAD 1.1 or newer (tested with FreeCAD 26.3).
- The companion package folder `CreateTechDrawScaleBar/` must be installed next to
  the macro in the Macro folder.

## Files

| File | Purpose |
|---|---|
| `CreateTechDrawScaleBar.FCMacro` | Macro to run from FreeCAD. |
| `CreateTechDrawScaleBar/TechDrawScaleBar.py` | Companion module with the SVG generator and the persistent proxy. It is required for live updates and for restoring saved documents. |
| `CreateTechDrawScaleBar/__init__.py` | Marks the companion folder as an importable package. |
| `CreateTechDrawScaleBar/ksnip_20261219-145112.png` | Example scale bar screenshot used in this README. |
| `README.md` | This documentation file. |

## Installation

### FreeCAD Addon Manager

Once this macro is available in the FreeCAD macros repository, install it from
**Tools → Addon Manager** and search for **TechDraw Scale Bar**.

### Manual installation

Copy `CreateTechDrawScaleBar.FCMacro` and the whole `CreateTechDrawScaleBar/`
folder into your FreeCAD Macro folder. The resulting layout must look like this:

```text
Macro/
├── CreateTechDrawScaleBar.FCMacro
└── CreateTechDrawScaleBar/
    ├── __init__.py
    └── TechDrawScaleBar.py
```

Typical Macro folders:

- **Linux:** `~/.local/share/FreeCAD/Macro/` (or the versioned path, e.g. `~/.local/share/FreeCAD/v1-1/Macro/`)
- **Windows:** `%APPDATA%\FreeCAD\Macro\`
- **macOS:** `~/Library/Application Support/FreeCAD/Macro/` (or the versioned equivalent)

## Usage

1. Open or activate the TechDraw page you want to add the scale bar to.
2. Set the page scale as required (for example `0.01` for 1:100).
3. Run `CreateTechDrawScaleBar.FCMacro` (for example from **Macro → Macros… →
   CreateTechDrawScaleBar.FCMacro → Execute**).
4. The scale bar is added near the bottom-left corner of the page. Drag it to the
   desired position.
5. If you change the page scale later, the scale bar updates automatically.

If several TechDraw pages are open, activate the target page tab before running the
macro, or select the page (or a view on the page) in the tree.

## Editable properties

The `ScaleBar` object exposes these properties in the Property editor:

| Property | Type | Description |
|---|---|---|
| `PreferredLength` | Length (mm on paper) | Preferred paper length of the bar. Used to pick a round real-world length when `AutoLength` is on. Default `60 mm`. |
| `AutoLength` | Boolean | When true, picks a nice round real-world length close to `PreferredLength` for the current page scale. When false, uses `BarLength`. Default `True`. |
| `BarLength` | Length (real-world mm) | Real-world (1:1) length of the bar when `AutoLength` is off. Default `1000 mm`. |
| `Unit` | Enumeration | Unit used on the labels: `Auto`, `mm`, `cm` or `m`. `Auto` uses `m` for bars of 1000 mm or more, otherwise `mm`. |
| `Divisions` | Integer | Number of bar divisions. `0` chooses an automatic value. |
| `BarHeight` | Length (mm on paper) | Height of the bar on paper. Default `3 mm`. |
| `TextSize` | Length (mm on paper) | Text height on paper. Default `3 mm`. |
| `ShowScaleText` | Boolean | Show the `Scale 1:...` caption above the bar. Default `True`. |

## How it works

The scale bar is an SVG symbol view placed on the page. Its `Scale` is driven by the
page through `ScaleType = "Page"`. The generated SVG is sized in real-world units for
the current page scale, so the combo of view scale and page scale displays the bar at
the intended paper size.

The proxy stored in `CreateTechDrawScaleBar/TechDrawScaleBar.py` rebuilds the SVG
whenever the object is recomputed. Changing the page scale marks the scale bar for
recompute, which refreshes the labels, divisions, units and scale caption.

Because the proxy lives in the companion package, keep the
`CreateTechDrawScaleBar/` folder next to the macro and leave the file names
unchanged so saved documents can restore the live scale bar when reopened.

## Examples

| Page `Scale` | Shown as | Auto bar (default settings) |
|---|---|---|
| `1.0` | `Scale 1:1` | 0 – 50 mm |
| `0.5` | `Scale 1:2` | 0 – 100 mm |
| `0.02` | `Scale 1:50` | 0 – 2.5 m |
| `0.01` | `Scale 1:100` | 0 – 5 m |
| `2.0` | `Scale 2:1` | 0 – 25 mm |

## Notes

- The macro does not change the page scale; it only displays the current scale.
- The macro uses the page's document, so it also works when several documents are
  open.
- The scale bar is a view on a TechDraw page; it is not a 3D object.
- `CreateTechDrawScaleBar.FCMacro` is the entry point; the files in
  `CreateTechDrawScaleBar/` are supporting files and must not be removed or renamed.

## Author and license

- Author: Chris Hamono
- License: LGPL-2.1-or-later
- FreeCAD macro repository: <https://github.com/FreeCAD/FreeCAD-macros>
