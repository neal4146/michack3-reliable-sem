"""Region card: one landscape PNG per SEM region showing what was imaged, what the model
segmented, the carbide area fraction and the accept / request / abstain decision with its
reason.

Plain data in, file out: the card takes the decision log as a list of Step rows and the
views' images and probability maps; it does not import the policy or the reliability model.
The fused map and mask come from ours.fuse on the final state's maps. reference_fraction and
label are for evaluation cards only; without them the card shows nothing that needs a label.
The predicted error is shown as the risk model gives it, a point estimate of the error (not
a bound). The view tiles are the arm's views (default: the preregistered order).

numpy, matplotlib (Agg canvas, no pyplot) and OpenCV only.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import to_rgb
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from matplotlib.patheffects import Normal, Stroke

from ours import fuse

ORDER = ("bse_low", "se_low", "bse_high")  # default arm: the preregistered acquisition order
CROP_NOTE = "Area fraction of this crop, not a bulk volume fraction."

WIDTH, HEIGHT, DPI = 1600, 1000, 100  # pixels; all positions below are pixels from the top left
MARGIN, GAP, GROUP_GAP, TILE_MAX = 40, 20, 60, 300
REGION_Y, BOX_Y, NUM1_Y, NUM2_Y, REASON_Y, EVAL_Y = 30, 104, 74, 116, 152, 194
GROUP_Y, TILE_TOP, TABLE_TOP, FOOTER_Y = 238, 300, 686, 940
DISPLAY_PX = 512  # images and maps are drawn at most this many pixels across

# Okabe-Ito colours (colour-blind safe); every colour-coded item is also written in words.
DECISION_FILL = {"accept": "#0072B2", "request": "#E69F00", "abstain": "#D55E00"}
DECISION_INK = {"accept": "white", "request": "black", "abstain": "white"}
MASK_COLOUR, LABEL_COLOUR = "#F0E442", "#56B4E9"  # yellow thin line, sky-blue wide band
DISAGREE = {"not covered": "#FFFFFF", "neither": "#EBEBEB", "both": "#4D4D4D",
            "BSE only": "#0072B2", "SE only": "#E69F00"}  # codes 0..4 of disagreement()
INK, SOFT, GREY_TILE, GREY_TEXT = "#1A1A1A", "#555555", "#E6E6E6", "#8C8C8C"
HALO = [Stroke(linewidth=2.8, foreground="black"), Normal()]
BAND = dict(lw=5.5, halo=False, alpha=0.85)  # the label: a wide band under the thin mask line


@dataclass
class Step:
    """One row of the decision log."""

    state: tuple  # views acquired so far, e.g. ("bse_low", "se_low")
    fraction: float  # estimate at this state (0..1)
    predicted_error_pp: float
    decision: str  # "accept", "request <view>" or "abstain"
    reason: str  # plain words
    cost_units: float  # cost so far, low-view units


# ------------------------------------------------------------------ helpers


def _finite(x) -> bool:
    try:
        return bool(np.isfinite(float(x)))
    except (TypeError, ValueError):
        return False


def _pct(fraction) -> str:
    return f"{100 * float(fraction):.1f} %" if _finite(fraction) else "n/a"


def _pp(value) -> str:
    return f"{float(value):.1f} pp" if _finite(value) else "n/a"


def _kind(decision: str) -> str:
    words = str(decision).split()
    return words[0].lower() if words and words[0].lower() in DECISION_FILL else "other"


def _detector(view: str) -> str:
    return view.split("_")[0]


def _binary(a) -> np.ndarray:
    """bool, bool-like 0/1 (or 0/255) masks and probability maps: carbide where > 0.5."""
    return np.asarray(a, dtype=np.float32) > 0.5


def _display(image) -> np.ndarray:
    """New float array in [0, 1]: any dtype, stretched between its 0.5th and 99.5th percentiles."""
    a = np.asarray(image, dtype=np.float64)
    if a.ndim != 2:
        raise ValueError(f"an image must be 2-D, got shape {a.shape}")
    finite = a[np.isfinite(a)]
    if finite.size == 0:
        return np.zeros(a.shape)
    lo, hi = np.percentile(finite, [0.5, 99.5])
    if hi <= lo:
        return np.full(a.shape, 0.5)
    return np.clip((np.nan_to_num(a, nan=lo) - lo) / (hi - lo), 0.0, 1.0)


def _small(a, n: int = DISPLAY_PX) -> np.ndarray:
    """Area-averaged float32 copy at most n pixels across (2-D or H x W x 3)."""
    a = np.asarray(a, dtype=np.float32)
    h, w = a.shape[:2]
    s = n / max(h, w)
    if s >= 1:
        return a.copy()
    return cv2.resize(a, (max(1, round(w * s)), max(1, round(h * s))), interpolation=cv2.INTER_AREA)


def step_costs(steps) -> dict:
    """view -> its cost: the rise in cost_units at the step where it first appears (only where
    a step adds exactly one view)."""
    costs, before, seen = {}, 0.0, ()
    for s in steps:
        new = [v for v in s.state if v not in seen]
        if len(new) == 1 and _finite(s.cost_units):
            costs[new[0]] = float(s.cost_units) - before
        before, seen = float(s.cost_units), tuple(s.state)
    return costs


def disagreement(maps) -> tuple[np.ndarray, float, bool]:
    """Codes on the bse_low grid after the fusion's alignment (a view whose alignment failed
    stays unshifted): 0 not covered by both detectors, 1 neither says carbide, 2 both, 3 BSE
    only, 4 SE only. A detector's mask = (mean of its aligned maps over the views covering the
    pixel) > 0.5. Also returns the share of doubly covered pixels where the masks differ and
    whether every alignment passed."""
    a = fuse.align_views(maps)
    masks, counts = {}, {}
    for d in ("bse", "se"):
        rows = [i for i, v in enumerate(a.views) if _detector(v) == d]
        total = a.stack[rows].astype(np.float64).sum(axis=0)
        n = a.covered[rows].sum(axis=0)
        masks[d] = np.divide(total, n, out=np.zeros_like(total), where=n > 0) > fuse.THRESHOLD
        counts[d] = n
    both = (counts["bse"] > 0) & (counts["se"] > 0)
    b, s = masks["bse"], masks["se"]
    codes = np.select([~both, b & s, b & ~s, ~b & s], [0, 2, 3, 4], default=1).astype(np.uint8)
    share = float(np.mean(b[both] != s[both])) if both.any() else float("nan")
    return codes, share, a.all_ok


# --------------------------------------------------------------- drawing


def _text(fig, x, y, s, size, **kw):
    kw.setdefault("color", INK)
    return fig.text(x / WIDTH, 1 - y / HEIGHT, s, fontsize=size, parse_math=False, **kw)


def _axes(fig, x, y, w, h, label):
    return fig.add_axes((x / WIDTH, 1 - (y + h) / HEIGHT, w / WIDTH, h / HEIGHT), label=label)


def _bare(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#BBBBBB")
        spine.set_linewidth(0.8)


def _width(s, size, renderer, weight="normal") -> float:
    return renderer.get_text_width_height_descent(s, FontProperties(size=size, weight=weight), ismath=False)[0]


def _wrap(text, max_px, size, renderer, max_lines=1, weight="normal") -> list[str]:
    """Greedy word wrap to max_px; the last kept line ends in an ellipsis if text was cut."""
    lines, current = [], ""
    for word in str(text).split():
        trial = f"{current} {word}".strip()
        if current and _width(trial, size, renderer, weight) > max_px:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and _width(last + " …", size, renderer, weight) > max_px:
            last = last[:-1]
        lines[-1] = last.rstrip() + " …"
    return lines or [""]


def _show(ax, a, shape, **kw):
    h, w = shape
    im = ax.imshow(_small(a), extent=(-0.5, w - 0.5, h - 0.5, -0.5), interpolation="antialiased", **kw)
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)
    return im


def _outline(ax, mask, shape, colour, lw=1.1, halo=True, alpha=1.0):
    small = _small(_binary(mask))
    if not small.min() < 0.5 < small.max():
        return
    h, w = shape
    sh, sw = small.shape
    x = (np.arange(sw) + 0.5) * w / sw - 0.5
    y = (np.arange(sh) + 0.5) * h / sh - 0.5
    cs = ax.contour(x, y, small, levels=[0.5], colors=[colour], linewidths=lw, alpha=alpha)
    if halo:
        cs.set_path_effects(HALO)
    ax.set_xlim(-0.5, w - 0.5)
    ax.set_ylim(h - 0.5, -0.5)


def _scale_bar(ax, shape, pixel_size_um: float):
    h, w = shape
    target = 0.2 * w * pixel_size_um
    k = 10.0 ** np.floor(np.log10(target))
    length = max(m * k for m in (1, 2, 5) if m * k <= target * (1 + 1e-9))
    px, x0, y0, thick = length / pixel_size_um, 0.05 * w, 0.94 * h, max(2.0, 0.014 * h)
    ax.add_patch(Rectangle((x0, y0 - thick), px, thick, fc="white", ec="black", lw=1))
    ax.text(x0 + px / 2, y0 - thick - 0.012 * h, f"{length:g} µm", ha="center", va="bottom", fontsize=13,
            weight="bold", color="white", path_effects=HALO)


def _verdict(kind: str, error_pp: float, tolerance_pp: float) -> str:
    within = error_pp <= tolerance_pp
    did = {"accept": "accepted", "abstain": "abstained", "request": "requested another view"}.get(kind, kind)
    right = within if kind == "accept" else not within
    where = "within" if within else "outside"
    return f"{'right' if right else 'wrong'} decision: {did}, actual error {where} tolerance"


def _header(fig, renderer, roi, last, tolerance_pp, reference_fraction, evaluation):
    kind = _kind(last.decision)
    _text(fig, MARGIN, REGION_Y, f"region {roi}", 20, weight="bold", va="center")
    if evaluation:
        _text(fig, WIDTH - MARGIN, REGION_Y, "evaluation card: reference shown", 14, ha="right", va="center",
              bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=INK, ls="--", lw=1.2))
    words = str(last.decision).split()
    big = " ".join([words[0].upper()] + words[1:]) if words else "NO DECISION"
    pad = 0.25 * 46 * DPI / 72
    t = _text(fig, MARGIN + pad, BOX_Y, big, 46, weight="bold", va="center", color=DECISION_INK.get(kind, "white"),
              bbox=dict(boxstyle="square,pad=0.25", fc=DECISION_FILL.get(kind, SOFT), ec="none"))
    x = t.get_window_extent(renderer).x1 + pad + 36
    _text(fig, x, NUM1_Y, f"carbide area fraction {_pct(last.fraction)}", 32, weight="bold", va="center",
          color=INK if kind == "accept" else SOFT)
    e = last.predicted_error_pp
    if _finite(e):
        side = "within" if float(e) <= tolerance_pp else "above"
        line = f"predicted error {_pp(e)}, {side} the {tolerance_pp:.1f} pp tolerance"  # a point estimate
    else:
        line = f"predicted error n/a; tolerance {tolerance_pp:.1f} pp"
    _text(fig, x, NUM2_Y, line, 19, va="center")
    reason = _wrap(f"reason: {last.reason}", WIDTH - MARGIN - x, 15, renderer)[0]
    _text(fig, x, REASON_Y, reason, 15, va="center", color=SOFT)
    if reference_fraction is not None:
        error = abs(float(last.fraction) - float(reference_fraction)) * 100
        _text(fig, MARGIN, EVAL_Y, f"reference {_pct(reference_fraction)}    ·    actual error {_pp(error)}    ·    "
              f"{_verdict(kind, error, tolerance_pp)}", 16, va="center")


def _caption(fig, renderer, x, y, text, width, size=13, lines=2):
    for i, line in enumerate(_wrap(text, width, size, renderer, lines)):
        _text(fig, x, y + i * 20, line, size, va="top", color=SOFT)


def _titles(fig, renderer, x, width, title, sub="", active=True):
    """The two lines above a tile, each cut to the tile's width."""
    colour = INK if active else GREY_TEXT
    _text(fig, x, TILE_TOP - 36, _wrap(title, width, 15, renderer, 1, "bold" if active else "normal")[0], 15,
          weight="bold" if active else "normal", va="center", color=colour)
    if sub:
        _text(fig, x, TILE_TOP - 13, _wrap(sub, width, 13, renderer)[0], 13, va="center", color=colour)


def _tiles(fig, renderer, final, shape, images, maps, fusion, truth, costs, last, pixel_size_um, order=ORDER):
    slots = list(final) + [v for v in order if v not in final]
    n = len(slots)
    m = max(n, len(ORDER))  # fewer view tiles keep the tile size and the place of the segmentation group
    tile = min(TILE_MAX, (WIDTH - 2 * MARGIN - m * GAP - GROUP_GAP) / (m + 2))
    bottom = TILE_TOP + tile
    fused = fusion.fused_map is not None
    shown = fusion.fused_map if fused else np.asarray(maps[fuse.REFERENCE], dtype=np.float64)
    mask = shown > fuse.THRESHOLD

    def view_mask(view):
        if not fused:  # no fused mask: each view's own mask, the masks behind the fraction mean
            return np.asarray(maps[view], dtype=np.float32) > fuse.THRESHOLD
        if view == fuse.REFERENCE:
            return mask
        s = fusion.shifts[view]
        return fuse.shift_onto(mask, -s.dy, -s.dx)[0] > 0.5

    heading = _text(fig, MARGIN, GROUP_Y, "Views, in acquisition order", 15, weight="bold", va="center")
    outline = {"pixel": "fused mask edge (p > 0.5)", "single": "mask edge (p > 0.5)",
               "fraction_mean": "each view's own mask edge"}[fusion.mode]
    handles = [Line2D([], [], color=MASK_COLOUR, lw=1.6, path_effects=HALO, label=outline)]
    if truth is not None:
        handles.append(Line2D([], [], color=LABEL_COLOUR, lw=6, alpha=BAND["alpha"], label="label edge (wide band)"))
    fig.legend(handles=handles, loc="center left", frameon=False, fontsize=13, ncols=len(handles),
               bbox_to_anchor=((heading.get_window_extent(renderer).x1 + 20) / WIDTH, 1 - GROUP_Y / HEIGHT),
               borderaxespad=0, handlelength=2.0, columnspacing=1.5)

    for i, view in enumerate(slots):
        x = MARGIN + i * (tile + GAP)
        ax = _axes(fig, x, TILE_TOP, tile, tile, f"tile {view}")
        _bare(ax)
        cost = costs.get(view)
        if view not in final:
            ax.set_facecolor(GREY_TILE)
            _titles(fig, renderer, x, tile, view, "" if cost is None else f"would cost {cost:.1f} units", False)
            requested = _kind(last.decision) == "request" and str(last.decision).split()[1:] == [view]
            ax.text(0.5, 0.5, "requested next,\nnot acquired" if requested else "not acquired",
                    transform=ax.transAxes, ha="center", va="center", fontsize=17, color=GREY_TEXT)
            continue
        _titles(fig, renderer, x, tile, f"{i + 1}. {view}", "cost not logged" if cost is None else f"cost {cost:.1f} units")
        _show(ax, _display(images[view]), shape, cmap="gray", vmin=0, vmax=1)
        if truth is not None and view == fuse.REFERENCE:
            _outline(ax, truth, shape, LABEL_COLOUR, **BAND)
        _outline(ax, view_mask(view), shape, MASK_COLOUR)
        if i == 0 and pixel_size_um:
            _scale_bar(ax, shape, float(pixel_size_um))
        if fusion.mode == "fraction_mean":
            note = f"own mask {_pct(fusion.per_view_fractions[view])}"
            if view != fuse.REFERENCE:
                note += f"; not aligned ({fusion.shifts[view].reason})"
        elif fusion.mode == "pixel" and view != fuse.REFERENCE:
            s = fusion.shifts[view]
            note = f"aligned: shift {s.dy:+d}, {s.dx:+d} px"
        else:
            note = ""
        _caption(fig, renderer, x, bottom + 8, note, tile)

    x = WIDTH - MARGIN - 2 * tile - GAP  # right-aligned: the same place as after three view tiles
    _text(fig, x, GROUP_Y, "Segmentation", 15, weight="bold", va="center")
    ax = _axes(fig, x, TILE_TOP, tile, tile, "tile fused")
    _bare(ax)
    title, sub = {"pixel": ("fused probability", f"mean of the {len(final)} aligned views"),
                  "single": ("probability map", "one view, nothing to fuse"),
                  "fraction_mean": (f"{fuse.REFERENCE} probability", "no fused map: alignment failed")}[fusion.mode]
    _titles(fig, renderer, x, tile, title, sub)
    im = _show(ax, shown, shape, cmap="cividis", vmin=0, vmax=1)
    _outline(ax, mask, shape, "white", lw=1.0, halo=False)
    cax = _axes(fig, x, bottom + 8, tile, 11, "colour bar")
    fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[0, 0.5, 1])
    cax.tick_params(labelsize=12, length=3, pad=2)
    notes = ["white line: mask edge (p = 0.5)"] if fused else [f"white line: {fuse.REFERENCE} mask edge",
                                                              "estimate = mean of own masks"]
    for i, note in enumerate(notes):
        _caption(fig, renderer, x, bottom + 44 + i * 20, note, tile, size=12, lines=1)

    x += tile + GAP
    ax = _axes(fig, x, TILE_TOP, tile, tile, "tile disagreement")
    _bare(ax)
    if not {_detector(v) for v in final} >= {"bse", "se"}:
        ax.set_facecolor(GREY_TILE)
        _titles(fig, renderer, x, tile, "detector disagreement", active=False)
        ax.text(0.5, 0.5, "needs a BSE\nand an SE view", transform=ax.transAxes, ha="center", va="center",
                fontsize=17, color=GREY_TEXT)
        return
    codes, share, all_ok = disagreement({v: maps[v] for v in final})
    palette = np.array([to_rgb(c) for c in DISAGREE.values()], dtype=np.float32)
    _show(ax, palette[codes], shape)
    _titles(fig, renderer, x, tile, "detector disagreement", f"masks differ on {_pct(share)}")
    patches = [Patch(fc=DISAGREE[k], ec="#999999", label=k) for k in ("BSE only", "SE only", "both", "neither")]
    fig.legend(handles=patches, loc="upper left", bbox_to_anchor=(x / WIDTH, 1 - (bottom + 4) / HEIGHT), ncols=2,
               frameon=False, fontsize=12, title="carbide in" + ("" if all_ok else " (maps not aligned)"),
               title_fontsize=12, alignment="left", borderaxespad=0, handlelength=1.4, columnspacing=1.2,
               labelspacing=0.3)


def _state_lines(state, max_px, renderer, size=14, max_lines=2) -> list[str]:
    """The views of a state joined by ' + ', broken only between views (a continued line starts
    with '+'), so no view name is split; plain word wrap if that does not fit."""
    lines, current = [], ""
    for v in state:
        trial = f"{current} + {v}" if current else v
        if current and _width(trial, size, renderer) > max_px:
            lines.append(current)
            current = f"+ {v}"
        else:
            current = trial
    lines.append(current)
    if len(lines) > max_lines or any(_width(x, size, renderer) > max_px for x in lines):
        return _wrap(" + ".join(state), max_px, size, renderer, max_lines)
    return lines


def _log(fig, renderer, steps, reference_fraction):
    cols = [("step", 55), ("views acquired", 225), ("fraction", 100), ("predicted error", 165)]
    if reference_fraction is not None:
        cols.append(("actual error", 135))
    cols += [("decision", 205), ("reason", 0), ("cost so far", 120)]
    full = WIDTH - 2 * MARGIN
    widths = [w or full - sum(c[1] for c in cols) for _, w in cols]
    xs = np.cumsum([0] + widths[:-1])
    jd = [c[0] for c in cols].index("decision")
    _text(fig, MARGIN, TABLE_TOP, "Decision log", 15, weight="bold", va="center")
    height = FOOTER_Y - 20 - (TABLE_TOP + 16)
    ax = _axes(fig, MARGIN, TABLE_TOP + 16, full, height, "decision log")
    ax.set_xlim(0, full)
    ax.set_ylim(height, 0)
    ax.set_axis_off()
    for (name, _), x in zip(cols, xs):
        ax.text(x + 6, 13, name, fontsize=13, weight="bold", color=SOFT, va="center")
    ax.plot([0, full], [28, 28], color="#999999", lw=1)
    y, line = 30, 25
    for k, s in enumerate(steps, 1):
        cells = [str(k), " + ".join(s.state), _pct(s.fraction), _pp(s.predicted_error_pp)]
        if reference_fraction is not None:
            cells.append(_pp(abs(float(s.fraction) - float(reference_fraction)) * 100)
                         if _finite(s.fraction) else "n/a")
        cells += [str(s.decision), str(s.reason), f"{float(s.cost_units):.1f}" if _finite(s.cost_units) else "n/a"]
        wrapped = [_state_lines(s.state, w - 12, renderer) if j == 1
                   else _wrap(c, w - 12, 14, renderer, 2, "bold" if j == jd else "normal")
                   for j, (c, w) in enumerate(zip(cells, widths))]
        row = max(len(w) for w in wrapped) * line + 10
        if k % 2 == 0:
            ax.add_patch(Rectangle((0, y), full, row, fc="#F3F3F3", ec="none"))
        ax.add_patch(Rectangle((xs[jd] + 2, y + 3), widths[jd] - 4, row - 6,
                               fc=DECISION_FILL.get(_kind(s.decision), "#BBBBBB"), alpha=0.3, ec="none"))
        for j, lines in enumerate(wrapped):
            for i, text in enumerate(lines):
                ax.text(xs[j] + 6, y + 5 + i * line, text, fontsize=14, va="top", parse_math=False,
                        weight="bold" if j == jd else "normal", color=INK)
        y += row


def _footer(fig, renderer, steps, fusion, notes):
    total = steps[-1].cost_units
    t = _text(fig, MARGIN, FOOTER_Y, f"total cost {float(total):.1f} low-view units" if _finite(total)
              else "total cost n/a", 15, weight="bold", va="center")
    _text(fig, t.get_window_extent(renderer).x1 + 10, FOOTER_Y, "(cost proxy: dwell time × pixels)", 13,
          va="center", color=SOFT)
    _text(fig, WIDTH - MARGIN, FOOTER_Y, CROP_NOTE, 15, ha="right", va="center")
    logged = steps[-1].fraction
    if _finite(logged) and abs(float(logged) - fusion.fraction) > 5e-4:  # more than 0.05 pp apart
        notes = (f"The logged fraction {_pct(logged)} differs from the fusion of the maps shown "
                 f"({_pct(fusion.fraction)}). " + str(notes or "")).strip()
    if notes:
        for i, line in enumerate(_wrap(notes, WIDTH - 2 * MARGIN, 13, renderer, 2)):
            _text(fig, MARGIN, FOOTER_Y + 27 + i * 20, line, 13, va="center", color=SOFT)


# ------------------------------------------------------------------ public


def card_figure(*, roi: str, images: dict, maps: dict, steps: list, tolerance_pp: float = 5.0,
                reference_fraction: float | None = None, label: np.ndarray | None = None,
                pixel_size_um: float | None = None, notes: str = "", view_costs: dict | None = None,
                arm: tuple | None = None) -> Figure:
    """The card as a matplotlib Figure (Agg canvas attached), for render_card or inspection.

    The final state is steps[-1].state; it must start with bse_low and every view in it needs
    an image and a map of one 2-D shape. arm (optional): the ordered views the rule could
    acquire; only they get tiles, and the final state must be a prefix of it. Without it the
    tiles are the preregistered order ORDER (and any other view of the final state). Views of
    the arm not in the final state are drawn as greyed tiles. view_costs (optional, low-view
    units) labels those tiles with what they would have cost; acquired views' costs come from
    the rise in cost_units in the log. label is taken to be on the bse_low grid (nonzero =
    carbide)."""
    if not steps:
        raise ValueError("steps is empty: the card needs at least one row of the decision log")
    final = tuple(steps[-1].state)
    if not final or final[0] != fuse.REFERENCE:
        raise ValueError(f"the final state {final} must start with {fuse.REFERENCE}")
    order = ORDER if arm is None else tuple(arm)
    if arm is not None and (len(set(order)) != len(order) or order[:len(final)] != final):
        raise ValueError(f"the final state {final} must be a prefix of the arm {order} (no repeated views)")
    missing = [v for v in final if v not in images or v not in maps]
    if missing:
        raise ValueError(f"no image or map for acquired view(s) {missing}")
    shape = np.shape(maps[fuse.REFERENCE])
    shapes = {v: (np.shape(images[v]), np.shape(maps[v])) for v in final}
    if len(shape) != 2 or any(s != (shape, shape) for s in shapes.values()):
        raise ValueError(f"images and maps must be 2-D and one shape: {shapes}")
    if label is not None and np.shape(label) != shape:
        raise ValueError(f"label shape {np.shape(label)} differs from the maps' {shape}")

    fusion = fuse.fuse_views({v: maps[v] for v in final})
    truth = None if label is None else _binary(label)
    costs = {**(view_costs or {}), **step_costs(steps)}
    fig = Figure(figsize=(WIDTH / DPI, HEIGHT / DPI), dpi=DPI, facecolor="white")
    renderer = FigureCanvasAgg(fig).get_renderer()
    _header(fig, renderer, roi, steps[-1], tolerance_pp, reference_fraction,
            reference_fraction is not None or label is not None)
    _tiles(fig, renderer, final, shape, images, maps, fusion, truth, costs, steps[-1], pixel_size_um, order)
    _log(fig, renderer, steps, reference_fraction)
    _footer(fig, renderer, steps, fusion, notes)
    return fig


def render_card(path, *, roi: str, images: dict, maps: dict, steps: list, tolerance_pp: float = 5.0,
                reference_fraction: float | None = None, label: np.ndarray | None = None,
                pixel_size_um: float | None = None, notes: str = "", view_costs: dict | None = None,
                arm: tuple | None = None) -> None:
    """Write the region card as a 1600 x 1000 px PNG (see card_figure)."""
    fig = card_figure(roi=roi, images=images, maps=maps, steps=steps, tolerance_pp=tolerance_pp,
                      reference_fraction=reference_fraction, label=label, pixel_size_um=pixel_size_um,
                      notes=notes, view_costs=view_costs, arm=arm)
    fig.savefig(path, dpi=DPI, facecolor="white")


def render_overlay(path, image, mask, *, label=None) -> None:
    """PNG of the image at its own pixel size with the outline of mask (yellow) and, if given,
    of label (sky blue), above a one-line white key. mask and label: > 0.5 = carbide."""
    gray = np.round(_display(image) * 255).astype(np.uint8)
    h, w = gray.shape
    for name, m in (("mask", mask), ("label", label)):
        if m is not None and np.shape(m) != (h, w):
            raise ValueError(f"{name} shape {np.shape(m)} differs from the image's {(h, w)}")
    bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    t = max(1, round(max(h, w) / 512))
    entries = [("mask (p > 0.5)", mask, MASK_COLOUR)] + ([("label", label, LABEL_COLOUR)] if label is not None else [])
    colours = {name: tuple(round(255 * c) for c in to_rgb(hexa)[::-1]) for name, _, hexa in entries}  # BGR
    contours = {name: cv2.findContours(_binary(m).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]
                for name, m, _ in entries}
    for name in contours:
        cv2.drawContours(bgr, contours[name], -1, (0, 0, 0), t + 2)
    for name in reversed(list(contours)):  # the mask's line on top where both coincide
        cv2.drawContours(bgr, contours[name], -1, colours[name], t)
    kh = max(18, round(0.035 * h))
    key = np.full((kh, w, 3), 255, np.uint8)
    font, scale, x = cv2.FONT_HERSHEY_SIMPLEX, kh / 34, 6
    for name, _, _ in entries:
        cv2.line(key, (x, kh // 2), (x + kh, kh // 2), (0, 0, 0), t + 2)
        cv2.line(key, (x, kh // 2), (x + kh, kh // 2), colours[name], t)
        x += kh + 6
        cv2.putText(key, name, (x, kh // 2 + round(kh * 0.22)), font, scale, (0, 0, 0), 1, cv2.LINE_AA)
        x += cv2.getTextSize(name, font, scale, 1)[0][0] + 3 * kh // 2
    ok, buf = cv2.imencode(".png", np.vstack([key, bgr]))
    if not ok:
        raise OSError(f"could not encode {path}")
    Path(path).write_bytes(buf.tobytes())
