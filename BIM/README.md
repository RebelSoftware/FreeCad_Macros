# Align Section Plane to View

A FreeCAD macro that aligns selected BIM section planes with the current 3D view.

Frame the area you want to section with the normal 3D navigation tools, select one or
more section planes, and run the macro. Each section plane is moved and rotated so
that it matches the view on screen: its plane sits at the viewpoint and its axes line
up with the camera. The section cut then reproduces the view you are looking at, with
nothing in front of the camera cut away.

## Features

- Aligns one or more selected BIM section planes to the current 3D view in one step.
- Matches both the orientation and the position of the section plane.
- Works with perspective and orthographic views.
- Preserves the section plane's global placement when it is inside a container.
- Wraps changes in an undo transaction, so **Ctrl+Z** restores the previous placement.
- Leaves the section plane's display size, colour and other properties unchanged.

## Requirements

- FreeCAD 1.1 or newer with the BIM workbench.
- Tested with FreeCAD 26.3.

## Files

| File | Purpose |
|---|---|
| `AlignSectionPlaneToView.FCMacro` | The macro. It has no additional supporting files. |
| `README.md` | This documentation file. |

## Installation

### FreeCAD Addon Manager

Once this macro is available in the FreeCAD macros repository, install it from
**Tools → Addon Manager** and search for **Align Section Plane to View**.

### Manual installation

Copy `AlignSectionPlaneToView.FCMacro` to your FreeCAD Macro folder:

- **Linux:** `~/.local/share/FreeCAD/Macro/` (or the versioned path, e.g. `~/.local/share/FreeCAD/v1-1/Macro/`)
- **Windows:** `%APPDATA%\FreeCAD\Macro\`
- **macOS:** `~/Library/Application Support/FreeCAD/Macro/` (or the versioned equivalent)

## Usage

1. In the 3D view, orbit, pan and zoom until the view shows the section you want.
2. Select the BIM section plane(s) you want to move. The selection can include other
   objects; only section planes are changed.
3. Run `AlignSectionPlaneToView.FCMacro` (for example from **Macro → Macros… →
   AlignSectionPlaneToView.FCMacro → Execute**).

The selected section plane(s) are aligned to the current view. The macro reports the
new position in the Report View.

### Tips

- Because the plane is placed at the viewpoint, use the standard navigation tools to
  choose where the section lies; the macro does not change the camera.
- If you want the section plane to cut through the model, move it manually after
  running the macro (or position the camera so the cut location is in front of the
  geometry).
- Multiple selected section planes are aligned to the same view.

## How it works

The section plane is oriented so that:

- local **+X** points to the camera's right,
- local **+Y** points to the camera's up direction,
- local **+Z** points towards the camera, so the section is viewed along the current
  view direction.

This gives the same cut orientation as looking at the model from the current view.

Positioning depends on the camera type:

- **Perspective view:** the plane is placed at the camera position.
- **Orthographic view:** FreeCAD's orthographic camera node sits near the view centre
  rather than at a viewing distance (zooming changes the view height, not the camera
  distance). The macro therefore finds the nearest visible geometry along the view
  direction and places the plane just on the viewer's side of it, on the screen-centre
  line. Hidden objects are ignored.

The macro respects an existing parent placement if the section plane is inside a
container.

## Notes

- The macro requires the FreeCAD GUI and does not run in console mode.
- It does not modify the model, the camera, or the section plane's other properties.
- If several documents are open, the macro aligns the selected section planes in the
  active document's view.
- If the macro reports "No active 3D view", switch to the 3D view tab (not a TechDraw
  page) and run it again.

## Author and license

- Author: Chris Hamono
- License: LGPL-2.1-or-later
- FreeCAD macro repository: <https://github.com/FreeCAD/FreeCAD-macros>
