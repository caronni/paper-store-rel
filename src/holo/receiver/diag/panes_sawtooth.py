"""Pane A's sawtooth marks and text (DIAG-DESIGN §3A): a `--sawtooth`
file's lines and joints drawn over the capture from its `StepsMeasured`
event, and the text lines under the pane.

Split out of `panes.py` for the 1000-line cap, as `fields_pane.py` is;
`panes.py` imports this module inside its calls, since this one reads
the shared palette and glyph cache from it at module level.
"""
from __future__ import annotations

import math

from typing import TYPE_CHECKING

import numpy as np
from PIL import Image, ImageDraw

from ..data import CaptureSteps
from .panes import (BLUE, CAPTURE_PANE_WIDTH, CAPTURE_TEXT_SIZE,
                    CAPTURE_TEXT_X, MUTED, TEXT, glyph)

if TYPE_CHECKING:
    from .model import DiagModel

#: A sawtooth file's marks on pane A (DIAG-DESIGN §3A): the print's lines
#: in the ruled evidence BLUE, the scanner's joints in a magenta of
#: their own (no other mark uses it; it is not the contradiction red).
#: Thin strokes, no casing, never a fill: the scrap's fills stay the
#: certificates'.  By default each line is a tick at each of its two ends,
#: drawn along its own first and last stretch from the end inward, at most
#: `STEPS_TICK_PX` and at most `STEPS_TICK_SHARE` of the line's own length
#: on the pane (so a short line's middle stays undrawn and the default
#: never covers a line the switch draws thinner), and each joint a tick at
#: both edges of the capture; behind the pane's switch
#: the full lines and joints are drawn under the ticks.  A repeated line
#: and a doubled joint are dashed, a dropped line and a lost joint solid.
STEPS_LINE = BLUE
STEPS_JOINT = (180, 0, 140)
STEPS_TICK_PX = 14.0
STEPS_TICK_SHARE = 0.25
STEPS_TICK_WIDTH = 2
STEPS_FULL_WIDTH = 1
STEPS_DASH = (4.0, 3.0)
#: An axis's text line shows at most this many regions' cell sizes and
#: counts the rest (a confetti capture has dozens of regions).
STEPS_CELLS_SHOWN = 3
#: The room a text line under the pane has, pane px: the pane's width less
#: the rows' left inset on both sides.  A line longer than this at the
#: rows' font is cut, measured by the glyphs the pane draws.
STEPS_TEXT_ROOM_PX = CAPTURE_PANE_WIDTH - 2 * CAPTURE_TEXT_X
STEPS_ELLIPSIS = "..."


def _steps_pattern(sign: object) -> tuple[float, float] | None:
    """A repeated line or a doubled joint (-1) dashed, else solid."""
    return STEPS_DASH if sign == -1 else None


def _stroke(draw: ImageDraw.ImageDraw,
            points: tuple[tuple[float, float], ...],
            colour: tuple[int, int, int], width: int,
            pattern: tuple[float, float] | None) -> None:
    if len(points) < 2:
        return
    if pattern is None:
        draw.line(points, fill=colour, width=width)
        return
    on, off = pattern
    period = on + off
    phase = 0.0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        length = math.hypot(x1 - x0, y1 - y0)
        if length <= 0.0:
            continue
        done = 0.0
        while done < length:
            within = (phase + done) % period
            run = min((on if within < on else period) - within,
                      length - done)
            if within < on:
                a, b = done / length, (done + run) / length
                draw.line(((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a),
                           (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)),
                          fill=colour, width=width)
            done += max(run, 1e-6)
        phase = (phase + length) % period


def _steps_pane_xy(points_yx: object, scale: float
                   ) -> tuple[tuple[float, float], ...]:
    """A line's (y, x) native px by centre onto the pane: THE transform
    the masks and windows use (native px edge times `scale`), the centre
    of px i lying at edge i + 1/2; points under a pane px from the last
    one kept are dropped, the last point always kept."""
    yx = np.asarray(points_yx, np.float64).reshape(-1, 2)
    if not yx.shape[0]:
        return ()
    xy = (yx[:, ::-1] + 0.5) * float(scale)
    kept = [xy[0]]
    for point in xy[1:-1]:
        if abs(point[0] - kept[-1][0]) + abs(point[1] - kept[-1][1]) >= 1.0:
            kept.append(point)
    if xy.shape[0] > 1:
        kept.append(xy[-1])
    return tuple((float(x), float(y)) for x, y in kept)


def _steps_length(xy: tuple[tuple[float, float], ...]) -> float:
    """A polyline's length, pane px."""
    return float(sum(math.hypot(x1 - x0, y1 - y0)
                     for (x0, y0), (x1, y1) in zip(xy, xy[1:])))


def _steps_head(xy: tuple[tuple[float, float], ...], length: float
                ) -> tuple[tuple[float, float], ...]:
    """The first `length` pane px of the polyline `xy`, from its first
    point along its own stretch (the whole polyline where it is
    shorter)."""
    head = list(xy[:1])
    left = float(length)
    for (x0, y0), (x1, y1) in zip(xy, xy[1:]):
        step = math.hypot(x1 - x0, y1 - y0)
        if step >= left:
            if step > 0.0:
                head.append((x0 + (x1 - x0) * left / step,
                             y0 + (y1 - y0) * left / step))
            return tuple(head)
        head.append((x1, y1))
        left -= step
    return tuple(head)


def _joint_strokes(axis: object, at: float, width: float, height: float,
                   full: bool) -> tuple[tuple[tuple[float, float], ...], ...]:
    """A joint at pane row (rows) or column (cols) `at`: a tick inward from
    each edge of the capture, `width` by `height` pane px; with `full` the
    stroke across it first."""
    if axis == "rows":
        strokes = (((0.0, at), (STEPS_TICK_PX, at)),
                   ((width, at), (width - STEPS_TICK_PX, at)))
        across = ((0.0, at), (width, at))
    else:
        strokes = (((at, 0.0), (at, STEPS_TICK_PX)),
                   ((at, height), (at, height - STEPS_TICK_PX)))
        across = ((at, 0.0), (at, height))
    return ((across,) if full else ()) + strokes


def paint_steps(image: Image.Image, event: object, scale: float,
                width: float, height: float, full: bool = False
                ) -> str | None:
    """A sawtooth file's lines and joints over the capture (DIAG-DESIGN
    §3A), the capture `width` by `height` pane px: each joint a tick at
    both edges of the capture (rows: at its scan row, cols: at its scan
    column), each line a tick at each end along its own first and last
    stretch (`STEPS_TICK_PX`, at most `STEPS_TICK_SHARE` of the line's
    length on the pane); with `full` the whole joints and lines under
    them, one pane px wide.  Guarded: an event it cannot read leaves what
    it drew and returns the error's type name for the text line; None
    when it drew everything."""
    if event is None:
        return None
    try:
        draw = ImageDraw.Draw(image)
        for mark in (event.rows, event.cols):
            for position, size in mark.joints:
                at = (float(position) + 0.5) * float(scale)
                pattern = _steps_pattern(-1 if float(size) < 0.0 else 1)
                strokes = _joint_strokes(mark.axis, at, float(width),
                                         float(height), full)
                for number, ends in enumerate(strokes):
                    _stroke(draw, ends, STEPS_JOINT,
                            STEPS_FULL_WIDTH if full and number == 0
                            else STEPS_TICK_WIDTH, pattern)
            for points, sign in zip(mark.lines_yx, mark.line_sign,
                                    strict=True):
                xy = _steps_pane_xy(points, scale)
                pattern = _steps_pattern(sign)
                if full:
                    _stroke(draw, xy, STEPS_LINE, STEPS_FULL_WIDTH, pattern)
                tick = min(STEPS_TICK_PX,
                           STEPS_TICK_SHARE * _steps_length(xy))
                for end in (xy, xy[::-1]):
                    _stroke(draw, _steps_head(end, tick),
                            STEPS_LINE, STEPS_TICK_WIDTH, pattern)
    except Exception as exc:
        return type(exc).__name__
    return None


def _steps_cells(mark: object) -> str:
    """The cell sizes the file gives an axis, at most `STEPS_CELLS_SHOWN`
    regions' and the rest counted; 'cell as declared' where it gives
    none (the window fit then looks for the declared cell)."""
    cells = [float(region[5]) for region in mark.regions
             if region[5] is not None and math.isfinite(float(region[5]))]
    if not cells:
        return "cell as declared"
    shown = "/".join(f"{cell:.3f}" for cell in cells[:STEPS_CELLS_SHOWN])
    if len(cells) > STEPS_CELLS_SHOWN:
        shown += f" (+{len(cells) - STEPS_CELLS_SHOWN} regions)"
    return f"cell {shown} px"


def _steps_axis_text(mark: object) -> str:
    """An axis's counts and cells, and how many regions the file left out
    of it with the first one's reason; an axis no region measured is its
    reason alone.  Reasons are whole here: the line is cut to the pane's
    width where it is drawn, and report.json carries them whole."""
    if not mark.measured:
        return f"{mark.axis}: {str(mark.reason) or 'not measured'}"
    text = (f"{mark.axis}: {len(mark.lines_yx)} lines, "
            f"{len(mark.joints)} joints, {_steps_cells(mark)}")
    left_out = [region for region in mark.regions if not region[1]]
    if left_out:
        index, reason = int(left_out[0][0]), str(left_out[0][2])
        first = f"region {index}: {reason}" if reason else f"region {index}"
        text += (f", {len(left_out)} regions not measured "
                 f"({first})")
    return text


def _steps_fit(text: str, size: int = CAPTURE_TEXT_SIZE,
               room_px: int = STEPS_TEXT_ROOM_PX) -> str:
    """`text` as it fits `room_px` pane px at the rows' font `size`, by
    the glyphs the pane draws (`panes.glyph`, its offset and its mask's
    width): whole where it fits, else its longest head that fits with
    `STEPS_ELLIPSIS` after it."""
    def width(value: str) -> int:
        mask, offset = glyph(size, value)
        return int(offset[0]) + int(mask.size[0])

    if width(text) <= room_px:
        return text
    low, high = 0, len(text)
    while low < high:
        mid = (low + high + 1) // 2
        if width(text[:mid].rstrip() + STEPS_ELLIPSIS) <= room_px:
            low = mid
        else:
            high = mid - 1
    return text[:low].rstrip() + STEPS_ELLIPSIS


def _steps_resumed(model: DiagModel) -> str | None:
    """What the replayed snapshot says of line lists, for a capture with
    no file's event: None where it holds no `CaptureSteps`.  The replay
    event counts facts by type and names no capture, so where it holds
    one for each of the run's captures the lines are said in force, and
    otherwise only how many of the run's captures have one."""
    replayed = () if model.replayed is None else model.replayed.facts
    held = sum(int(count) for name, count in replayed
               if name == CaptureSteps.__name__)
    if held <= 0:
        return None
    captures = (int(model.run.n_captures) if model.run is not None
                else len(model.ordinals))
    if held == captures:
        return "the resumed snapshot's lines are in force, not drawn"
    return (f"the resumed snapshot holds line lists for {held} of "
            f"{captures} captures, not drawn")


def _steps_text(event: object, failure: str | None,
                resumed: str | None = None
                ) -> list[tuple[str, tuple[int, int, int]]]:
    """Pane A's sawtooth lines (DIAG-DESIGN §3A): one for each axis of a
    file's event, each cut to the pane's width; one where no file's event
    stands (`resumed` the replayed snapshot's words, `_steps_resumed`) or
    where the event cannot be read."""
    if event is None:
        if resumed is not None:
            return [(_steps_fit(f"sawtooth  no file; {resumed}"), MUTED)]
        return [("sawtooth  no file", MUTED)]
    if failure is None:
        try:
            return [(_steps_fit("sawtooth  " + _steps_axis_text(mark)), TEXT)
                    for mark in (event.rows, event.cols)]
        except Exception as exc:
            failure = type(exc).__name__
    return [(_steps_fit(f"sawtooth  unreadable ({failure})"), MUTED)]


def steps_text_lines(model: DiagModel, capture_id: str,
                     failure: str | None = None
                     ) -> list[tuple[str, tuple[int, int, int]]]:
    """The capture's sawtooth lines under pane A; `failure` what
    `paint_steps` returned for the same event."""
    return _steps_text(model.steps.get(capture_id), failure,
                       _steps_resumed(model))
