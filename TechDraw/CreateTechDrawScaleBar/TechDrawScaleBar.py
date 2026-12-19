# -*- coding: utf-8 -*-
# ============================================================================
# TechDraw Scale Bar module
# ============================================================================
# Companion module for CreateTechDrawScaleBar.FCMacro.
#
# It provides:
#   - the parametric scale bar proxy (TechDraw::DrawViewSymbolPython) and
#   - the scale bar SVG generator.
#
# The code lives in an importable module (not only in the .FCMacro) so saved
# documents can restore the live scale bar proxy when reopened.
#
# This file can also be executed directly as a macro: it then creates the
# scale bar on the active TechDraw page, just like CreateTechDrawScaleBar.FCMacro.
# ============================================================================

import math

import FreeCAD as App

PROPERTY_GROUP = "ScaleBar"
PROXY_TYPE = "TechDrawScaleBar"

DEFAULT_PREFERRED_PAPER_LENGTH = 60.0  # mm on paper
DEFAULT_BAR_LENGTH = 1000.0            # mm in model space (when AutoLength is off)
DEFAULT_BAR_HEIGHT = 3.0               # mm on paper
DEFAULT_TEXT_SIZE = 3.0                # mm on paper
MARGIN_MM = 15.0                       # distance from the page's left/bottom edges
TITLE = "Create TechDraw Scale Bar"

UNIT_FACTORS = {"mm": 1.0, "cm": 10.0, "m": 1000.0}
NICE_MANTISSAS = (1.0, 2.0, 2.5, 5.0)

SVG_NS = "http://www.w3.org/2000/svg"
FONT_FAMILY = "Arial, Helvetica, sans-serif"


def _add_property(obj, prop_type, name, description, default=None, enum=None):
    if name in obj.PropertiesList:
        return
    obj.addProperty(prop_type, name, PROPERTY_GROUP, description)
    if enum is not None:
        setattr(obj, name, enum)
    if default is not None:
        setattr(obj, name, default)


def ensure_properties(obj):
    """Create the user-editable properties on *obj* if they are missing."""
    _add_property(
        obj,
        "App::PropertyLength",
        "PreferredLength",
        "Preferred scale bar length on paper (used when AutoLength is on)",
        DEFAULT_PREFERRED_PAPER_LENGTH,
    )
    _add_property(
        obj,
        "App::PropertyBool",
        "AutoLength",
        "Choose a nice round real-world length close to PreferredLength for the page scale",
        True,
    )
    _add_property(
        obj,
        "App::PropertyLength",
        "BarLength",
        "Real-world (1:1) total length of the scale bar (used when AutoLength is off)",
        DEFAULT_BAR_LENGTH,
    )
    _add_property(
        obj,
        "App::PropertyEnumeration",
        "Unit",
        "Unit shown on the scale bar labels",
        enum=["Auto", "mm", "cm", "m"],
        default="Auto",
    )
    _add_property(
        obj,
        "App::PropertyInteger",
        "Divisions",
        "Number of bar divisions (0 = automatic)",
        0,
    )
    _add_property(
        obj,
        "App::PropertyLength",
        "BarHeight",
        "Bar height on paper",
        DEFAULT_BAR_HEIGHT,
    )
    _add_property(
        obj,
        "App::PropertyLength",
        "TextSize",
        "Text height on paper",
        DEFAULT_TEXT_SIZE,
    )
    _add_property(
        obj,
        "App::PropertyBool",
        "ShowScaleText",
        "Show the drawing scale (e.g. Scale 1:100) above the bar",
        True,
    )


def scale_ratio_text(scale):
    """Return the drawing scale as text, e.g. '1:100' or '2:1'."""
    try:
        scale = float(scale)
    except (TypeError, ValueError):
        return "1:1"
    if scale <= 0:
        return "1:1"
    if scale >= 1.0:
        return "{}:1".format(format(scale, "g"))
    return "1:{}".format(format(1.0 / scale, "g"))


def choose_real_length(preferred_paper_length, scale):
    """Pick a nice real-world length whose paper length is near the target."""
    if scale <= 0 or not math.isfinite(scale):
        return preferred_paper_length
    if preferred_paper_length <= 0:
        preferred_paper_length = DEFAULT_PREFERRED_PAPER_LENGTH

    raw = preferred_paper_length / scale
    if raw <= 0 or not math.isfinite(raw):
        return preferred_paper_length

    exponent = math.floor(math.log10(raw))
    candidates = []
    for exp in (exponent - 1, exponent, exponent + 1):
        for mantissa in NICE_MANTISSAS:
            candidates.append(mantissa * (10.0 ** exp))

    def sort_key(value):
        paper_length = value * scale
        return (abs(paper_length - preferred_paper_length), -value)

    best = min(candidates, key=sort_key)
    return float("{:.12g}".format(best))


def auto_divisions(real_length):
    """Choose nice divisions for a length in the 1/2/2.5/5 sequence."""
    if real_length <= 0:
        return 5
    exponent = math.floor(math.log10(real_length))
    mantissa = real_length / (10.0 ** exponent)
    for nice, divisions in ((1.0, 5), (2.0, 4), (2.5, 5), (5.0, 5), (10.0, 5)):
        if abs(mantissa - nice) <= 1e-6 * max(1.0, nice):
            return divisions
    return 5


def _decimals_for_increment(increment):
    if increment <= 0:
        return 1
    for decimals in range(0, 7):
        scaled = increment * (10.0 ** decimals)
        if abs(scaled - round(scaled)) < 1e-6:
            return decimals
    return 4


def _format_number(value, decimals):
    text = "{:.{d}f}".format(value, d=decimals)
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("", "-0"):
        text = "0"
    return text


def _fmt(value):
    """Format a coordinate without scientific notation."""
    text = "{:.6f}".format(value)
    return text.rstrip("0").rstrip(".") if "." in text else text


def compute_scale_bar(obj, page):
    """Build the SVG and layout information for *obj* on *page*."""
    scale = 1.0
    if page is not None:
        try:
            scale = float(page.Scale)
        except Exception:
            scale = 1.0
    if not math.isfinite(scale) or scale <= 0:
        scale = 1.0

    preferred = DEFAULT_PREFERRED_PAPER_LENGTH
    if hasattr(obj, "PreferredLength"):
        preferred = float(obj.PreferredLength.Value)
    if preferred <= 0:
        preferred = DEFAULT_PREFERRED_PAPER_LENGTH

    auto_length = True
    if hasattr(obj, "AutoLength"):
        auto_length = bool(obj.AutoLength)

    if auto_length:
        real_length = choose_real_length(preferred, scale)
    else:
        real_length = DEFAULT_BAR_LENGTH
        if hasattr(obj, "BarLength"):
            real_length = float(obj.BarLength.Value)
        if real_length <= 0:
            real_length = preferred / scale

    unit_choice = "Auto"
    if hasattr(obj, "Unit"):
        unit_choice = str(obj.Unit)
    if unit_choice == "Auto":
        unit = "m" if real_length >= 1000.0 else "mm"
    elif unit_choice in UNIT_FACTORS:
        unit = unit_choice
    else:
        unit = "mm"

    divisions = 0
    if hasattr(obj, "Divisions"):
        divisions = int(obj.Divisions)
    if divisions <= 0:
        divisions = auto_divisions(real_length) if auto_length else 5
    divisions = max(1, min(divisions, 100))

    bar_height = DEFAULT_BAR_HEIGHT
    if hasattr(obj, "BarHeight"):
        bar_height = float(obj.BarHeight.Value)
    bar_height = max(bar_height, 0.2)

    text_size = DEFAULT_TEXT_SIZE
    if hasattr(obj, "TextSize"):
        text_size = float(obj.TextSize.Value)
    text_size = max(text_size, 0.5)

    show_ratio = True
    if hasattr(obj, "ShowScaleText"):
        show_ratio = bool(obj.ShowScaleText)

    ratio = scale_ratio_text(scale)
    ratio_text = "Scale " + ratio

    # ---- labels -----------------------------------------------------------
    factor = UNIT_FACTORS[unit]
    total_units = real_length / factor
    increment = total_units / float(divisions)
    decimals = _decimals_for_increment(increment)
    labels = []
    for i in range(divisions + 1):
        value = total_units * i / float(divisions)
        text = _format_number(value, decimals)
        if i == divisions:
            text = "{} {}".format(text, unit)
        labels.append(text)

    # ---- paper layout (all values in mm on paper) -------------------------
    bar_paper_len = real_length * scale
    if bar_paper_len <= 0:
        bar_paper_len = preferred

    ratio_font = text_size * 0.95
    label_font = text_size

    ratio_width_estimate = 0.0
    if show_ratio:
        ratio_width_estimate = len(ratio_text) * ratio_font * 0.6

    pad_x = max(text_size * 1.8, 3.0)
    if show_ratio and ratio_width_estimate > bar_paper_len:
        pad_x = max(pad_x, (ratio_width_estimate - bar_paper_len) / 2.0 + 1.0)

    total_paper_w = bar_paper_len + 2.0 * pad_x

    if show_ratio:
        ratio_baseline = ratio_font
        bar_top = ratio_baseline + ratio_font * 0.45
    else:
        ratio_baseline = 0.0
        bar_top = 0.3
    bar_bottom = bar_top + bar_height

    tick_len = max(0.5, text_size * 0.2)
    label_gap = max(0.8, text_size * 0.3)
    label_baseline = bar_bottom + tick_len + label_gap + label_font * 0.8
    total_paper_h = label_baseline + label_font * 0.3

    # ---- SVG in real-world (model) units -----------------------------------
    # The view has ScaleType "Page", so the page scale converts these model
    # units back to the paper sizes calculated above.
    k = 1.0 / scale  # model mm per paper mm

    def u(paper_mm):
        return paper_mm * k

    total_w = u(total_paper_w)
    total_h = u(total_paper_h)

    # SVG width/height attributes only drive Qt's defaultSize (and hence the
    # precision of TechDraw's SVG scaling).  Scaling them up improves the
    # integer-pixel precision of the default size; TechDraw's page-scale
    # handling cancels this factor, so the rendered paper size still equals
    # total_paper_w x total_paper_h.
    attribute_scale = 10.0

    bar_x = u(pad_x)
    bar_y = u(bar_top)
    bar_w = u(bar_paper_len)
    bar_h = u(bar_height)
    stroke_w = u(0.25)
    tick_w = u(0.25)
    seg_w = bar_w / float(divisions)

    parts = []
    parts.append(
        '<svg xmlns="{}" version="1.1" width="{}mm" height="{}mm" '
        'viewBox="0 0 {} {}">'.format(
            SVG_NS,
            _fmt(total_paper_w * attribute_scale),
            _fmt(total_paper_h * attribute_scale),
            _fmt(total_w),
            _fmt(total_h),
        )
    )
    parts.append(
        '<g font-family="{}" fill="#000000" stroke="#000000">'.format(FONT_FAMILY)
    )

    # alternating black blocks on transparent background
    for i in range(divisions):
        if i % 2 == 0:
            x = bar_x + i * seg_w
            parts.append(
                '<rect x="{}" y="{}" width="{}" height="{}" '
                'fill="#000000" stroke="none"/>'.format(
                    _fmt(x), _fmt(bar_y), _fmt(seg_w), _fmt(bar_h)
                )
            )

    # outline
    parts.append(
        '<rect x="{}" y="{}" width="{}" height="{}" '
        'fill="none" stroke="#000000" stroke-width="{}"/>'.format(
            _fmt(bar_x), _fmt(bar_y), _fmt(bar_w), _fmt(bar_h), _fmt(stroke_w)
        )
    )

    # ticks
    tick_end = bar_y + bar_h + u(tick_len)
    for i in range(divisions + 1):
        x = bar_x + i * seg_w
        parts.append(
            '<line x1="{}" y1="{}" x2="{}" y2="{}" '
            'stroke="#000000" stroke-width="{}"/>'.format(
                _fmt(x), _fmt(bar_y + bar_h), _fmt(x), _fmt(tick_end), _fmt(tick_w)
            )
        )

    # tick labels
    label_y = u(label_baseline)
    font_label = u(label_font)
    for i, text in enumerate(labels):
        x = bar_x + i * seg_w
        parts.append(
            '<text x="{}" y="{}" font-size="{}" text-anchor="middle" '
            'fill="#000000" stroke="none">{}</text>'.format(
                _fmt(x), _fmt(label_y), _fmt(font_label), text
            )
        )

    # scale ratio text
    if show_ratio:
        parts.append(
            '<text x="{}" y="{}" font-size="{}" text-anchor="middle" '
            'fill="#000000" stroke="none">{}</text>'.format(
                _fmt(bar_x + bar_w / 2.0),
                _fmt(u(ratio_baseline)),
                _fmt(u(ratio_font)),
                ratio_text,
            )
        )

    parts.append("</g>")
    parts.append("</svg>")

    return {
        "svg": "".join(parts),
        "scale": scale,
        "ratio": ratio,
        "real_length": real_length,
        "paper_width": total_paper_w,
        "paper_height": total_paper_h,
        "unit": unit,
        "divisions": divisions,
    }


class ScaleBarProxy:
    """FeaturePython proxy for a live TechDraw scale bar symbol."""

    Type = PROXY_TYPE

    def execute(self, obj):
        ensure_properties(obj)
        page = None
        try:
            page = obj.findParentPage()
        except Exception:
            page = None
        if page is None:
            return
        info = compute_scale_bar(obj, page)
        obj.Symbol = info["svg"]

    def onDocumentRestored(self, obj):
        ensure_properties(obj)


# ============================================================================
# Macro actions
# ============================================================================

def _warn(message):
    """Show an error to the user (dialog in the GUI, console otherwise)."""
    if getattr(App, "GuiUp", False):
        try:
            try:
                from PySide6 import QtWidgets  # FreeCAD 1.1 / 26.x (Qt 6)
            except ImportError:
                try:
                    from PySide2 import QtWidgets
                except ImportError:
                    from PySide import QtWidgets
            QtWidgets.QMessageBox.warning(None, TITLE, message)
            return
        except Exception:
            pass
    App.Console.PrintError(message + "\n")


def _is_page(obj):
    return (
        obj is not None
        and hasattr(obj, "isDerivedFrom")
        and obj.isDerivedFrom("TechDraw::DrawPage")
    )


def _active_page(doc):
    """Return (page, error_message) for the active TechDraw page."""
    try:
        import FreeCADGui as Gui
    except ImportError:
        Gui = None

    if getattr(App, "GuiUp", False) and Gui is not None:
        active_view = None
        try:
            if getattr(Gui, "ActiveDocument", None) is not None:
                active_view = Gui.ActiveDocument.ActiveView
        except Exception:
            active_view = None

        # 1. The page MDI window is the active view.
        if active_view is not None:
            get_page = getattr(active_view, "getPage", None)
            if callable(get_page):
                try:
                    page = get_page()
                except Exception:
                    page = None
                if _is_page(page):
                    return page, None

        # 2. A page is selected in the tree.
        try:
            selection = Gui.Selection.getSelection()
        except Exception:
            selection = []

        selected_pages = [obj for obj in selection if _is_page(obj)]
        if len(selected_pages) == 1:
            return selected_pages[0], None

        # 3. A view on a page is selected.
        for obj in selection:
            find_parent = getattr(obj, "findParentPage", None)
            if callable(find_parent):
                try:
                    page = find_parent()
                except Exception:
                    page = None
                if _is_page(page):
                    return page, None

    # 4. Only one page in the document.
    pages = [obj for obj in doc.Objects if _is_page(obj)]
    if len(pages) == 1:
        return pages[0], None
    if not pages:
        return None, "No TechDraw page found in the active document."

    return (
        None,
        "Multiple TechDraw pages found.\n\n"
        "Open/activate the target TechDraw page or select its page object in "
        "the tree, then run the macro again.",
    )


def _page_size(page):
    """Return (width, height) of *page* in mm, with a safe fallback."""
    try:
        width = float(page.PageWidth)
        height = float(page.PageHeight)
        if width > 0 and height > 0:
            return width, height
    except Exception:
        pass
    return 297.0, 210.0


def create_scale_bar():
    """Add a live scale bar to the active TechDraw page."""
    doc = App.ActiveDocument
    if doc is None:
        _warn("No active document.")
        return None

    page, error = _active_page(doc)
    if page is None:
        _warn(error)
        return None

    # Create the object in the page's document (which may differ from the
    # active document if several documents are open).
    doc = page.Document

    created = None
    try:
        doc.openTransaction(TITLE)
        try:
            obj = doc.addObject("TechDraw::DrawViewSymbolPython", "ScaleBar")
            ensure_properties(obj)
            obj.Label = "ScaleBar"
            obj.Proxy = ScaleBarProxy()

            page.addView(obj)
            obj.ScaleType = "Page"

            info = compute_scale_bar(obj, page)
            page_w, page_h = _page_size(page)
            paper_w = info["paper_width"]
            paper_h = info["paper_height"]
            # Place near the bottom-left corner of the page (inside the border);
            # the view can be dragged anywhere afterwards.
            obj.X = min(max(MARGIN_MM + paper_w / 2.0, 0.0), page_w)
            obj.Y = min(max(MARGIN_MM + paper_h / 2.0, 0.0), page_h)

            doc.recompute()
            created = obj
            doc.commitTransaction()
        except Exception:
            doc.abortTransaction()
            raise
    except Exception as exc:
        _warn("Failed to create the scale bar:\n{}".format(exc))
        return None

    try:
        if getattr(obj, "ViewObject", None) is not None:
            if hasattr(obj.ViewObject, "LegacyScaling"):
                obj.ViewObject.LegacyScaling = False
            import FreeCADGui as Gui

            Gui.Selection.clearSelection()
            Gui.Selection.addSelection(obj)
    except Exception:
        pass

    factor = UNIT_FACTORS.get(info["unit"], 1.0)
    total_display = info["real_length"] / factor
    App.Console.PrintMessage(
        "Created scale bar on page '{}': scale {}, bar 0-{} {} "
        "({} divisions, {} mm on paper)\n".format(
            page.Label,
            info["ratio"],
            format(total_display, "g"),
            info["unit"],
            info["divisions"],
            format(info["paper_width"], ".1f"),
        )
    )
    return created


if __name__ == "__main__":
    create_scale_bar()
