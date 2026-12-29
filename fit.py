"""Optical fitting for Nashath Thaana UI: vowel anchors, sidebearings, kerning.

Everything is measured from the outlines. x grows to the right, as in the font.
In a Thaana word the FIRST letter is the RIGHT one: a pair is (A, B) with A on
the right and B to its left.
"""
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment

LETTERS = [f"uni{c:04X}" for c in (*range(0x780, 0x7A6), 0x7B1)]
TOP = ["uni07A6", "uni07A7", "uni07AA", "uni07AB", "uni07AC", "uni07AD", "uni07AE", "uni07AF", "uni07B0"]
BOTTOM = ["uni07A8", "uni07A9"]
MARKS = TOP + BOTTOM

STEP, Y0, Y1 = 10, -480, 960
ROWS = (Y1 - Y0) // STEP
NONE = 1e5


def segments(font, name):
    pen = DecomposingRecordingPen(font.getGlyphSet())
    font.getGlyphSet()[name].draw(pen)
    out, start, cur = [], None, None
    def line(p):
        nonlocal cur
        out.append((*cur, *p)); cur = p
    for op, a in pen.value:
        if op == "moveTo": start = cur = a[0]
        elif op == "lineTo": line(a[0])
        elif op == "qCurveTo":
            if a[-1] is None:
                pts = a[:-1]
                s = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2)
                start = cur = s
                a = (*pts, s)
            for c, e in decomposeQuadraticSegment(a) if len(a) > 1 else []:
                p0 = cur
                for t in np.linspace(0, 1, 6)[1:]:
                    line(tuple((1-t)**2*p0[i] + 2*t*(1-t)*c[i] + t*t*e[i] for i in (0, 1)))
            if len(a) == 1: line(a[0])
        elif op == "closePath" and cur != start: line(start)
    return np.array(out, float).reshape(-1, 4)


def profile(seg, dx=0, dy=0, pad=0):
    """Left and right ink edge in each row; pad thickens the ink vertically."""
    L, R = np.full(ROWS, NONE), np.full(ROWS, -NONE)
    s = seg + np.array([dx, dy, dx, dy]); d = s[:, 2:] - s[:, :2]
    n = np.maximum(2, (np.hypot(*d.T) / 4).astype(int) + 2)
    i = np.repeat(np.arange(len(s)), n); t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)) / (n[i] - 1)
    xs, ys = s[i, 0] + t * d[i, 0], s[i, 1] + t * d[i, 1]
    for o in ((0,) if not pad else np.arange(-pad, pad+1, STEP)):
        row = np.clip(((ys + o - Y0) // STEP).astype(int), 0, ROWS-1)
        np.minimum.at(L, row, xs); np.maximum.at(R, row, xs)
    return L, R


def bounds(seg):
    return min(seg[:, 0].min(), seg[:, 2].min()), min(seg[:, 1].min(), seg[:, 3].min()), \
           max(seg[:, 0].max(), seg[:, 2].max()), max(seg[:, 1].max(), seg[:, 3].max())


_dy2 = (np.arange(ROWS)[:, None] - np.arange(ROWS)[None, :]) ** 2 * STEP ** 2


def hgap(PA, PB):
    """Smallest horizontal gap at zero distance between origins."""
    return (PA[0] - PB[1]).min()


def edist(PA, PB, d):
    a, b = np.where(PA[0] < NONE)[0], np.where(PB[1] > -NONE)[0]
    h = d + PA[0][a][:, None] - PB[1][b][None, :]
    return np.sqrt(np.maximum(h, 0) ** 2 + _dy2[np.ix_(a, b)]).min()


def pressure(PA, PB, d):
    """How crowded two letters feel: near strokes count much more than far ones."""
    a, b = np.where(PA[0] < NONE)[0], np.where(PB[1] > -NONE)[0]
    h = np.maximum(d + PA[0][a][:, None] - PB[1][b][None, :], 20)
    return (1 / (h ** 2 + _dy2[np.ix_(a, b)]) ** 1.25).sum()


def solve(PA, PB, target, floor):
    """Origin distance that gives the target crowding, never closer than floor."""
    lo, hi = -200.0, 1848.0
    for _ in range(14):          # to an eighth of a unit
        m = (lo + hi) / 2
        if pressure(PA, PB, m) > target or edist(PA, PB, m) < floor: lo = m
        else: hi = m
    return hi


_stem = profile(np.array([[0, 20, 0, 330]], float)); _gaps = np.arange(20, 900, 10)
_table = -np.log([pressure(_stem, _stem, g) for g in _gaps])


def optical(p):
    """Crowding as a distance: the gap between two plain upright strokes that feels the same."""
    return np.interp(-np.log(p), _table, _gaps)


def crowding(gap):
    return pressure(_stem, _stem, gap)
