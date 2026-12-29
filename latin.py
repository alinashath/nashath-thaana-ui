"""Clean redraw of numbers, English letters and symbols for Nashath Thaana UI.

Each glyph is the centre line of a pen. The pen has a round tip, like the Thaana
letters, and one thickness per weight, so both weights share one skeleton.

Path commands:  M x y   L x y   C x1 y1 x2 y2 x y   Z
                A x y h|v   a quarter curve that leaves horizontally / vertically
                D x y       a dot
                H x y ...   a smooth curve through all the points (HZ: closed loop)
                P n         pen this many units thicker, for the filled heads of letters
                W k         pen thickness from here on, as a share of the normal pen
Heights (centre line): baseline 31, x-height 484, capitals 689; rounds go 7 further.
"""
import math
import numpy as np
from fontTools.pens.ttGlyphPen import TTGlyphPen

K = .575      # roundness of quarter curves (.552 = true ellipse, more = squarer)
DOT = 1.42    # dot size compared with the pen

def lean(path, k):
    """Slope a path to the right, like the Thaana letters."""
    t, out, i = path.split(), [], 0
    n = {"M": 1, "L": 1, "D": 1, "C": 3, "A": 1}
    while i < len(t):
        c = t[i]; out.append(c); i += 1
        if c == "W": out.append(t[i]); i += 1; continue
        for _ in range(n[c]):
            x, y = float(t[i]), float(t[i+1]); i += 2; out += [f"{x + k*y:.1f}", f"{y:g}"]
        if c == "A": out.append(t[i]); i += 1
    return " ".join(out)

def loop(x, y, rx, ry):
    return f"M {x-rx} {y} A {x} {y+ry} v A {x+rx} {y} h A {x} {y-ry} v A {x-rx} {y} h Z "

BOWL = loop(200, 257.5, 200, 233.5)
S = "M 400 560 C 375 645 300 696 210 696 A 20 530 h C 20 425 110 395 215 368 C 330 338 425 305 425 195 A 215 24 v C 110 24 30 75 0 170 "
def comma(x, y, turn=1):
    """A dot with a tail; turn=-1 gives the version rotated half a turn."""
    p = lambda a, b: f"{x + turn*a} {y + turn*b}"
    return f"D {x} {y} M {p(13, 2)} C {p(16, -55)} {p(0, -100)} {p(-34, -138)} "

SHAPES = {
 "0": loop(192, 360, 192, 336),
 "1": "M 0 555 L 150 689 L 150 31",
 "2": "M 4 520 C 18 630 85 696 182 696 A 354 528 h C 354 390 215 275 0 31 L 372 31",
 "3": "M 8 572 C 35 650 95 696 176 696 A 344 538 h A 176 376 v L 130 376 M 176 376 A 374 200 h A 182 24 v C 85 24 20 78 0 165",
 "4": "M 292 31 L 292 689 L 0 200 L 400 200",
 "5": "M 338 689 L 58 689 L 30 366 C 72 418 125 446 186 446 A 374 236 h A 180 24 v C 90 24 26 72 0 150",
 "6": "M 340 598 C 312 660 262 696 200 696 C 70 696 0 545 0 236 " + loop(188, 236, 188, 212),
 "7": "M 0 689 L 366 689 L 108 31",
 "8": loop(186, 540, 160, 156) + loop(186, 206, 186, 182),
 "9": "M 36 122 C 64 60 114 24 176 24 C 306 24 376 175 376 484 " + loop(188, 484, 188, 212),
 "A": "M 0 31 L 268 689 L 536 31 M 83 235 L 453 235",
 "B": "M 0 31 L 0 689 L 225 689 A 392 531 h A 225 373 v L 0 373 M 225 373 L 245 373 A 428 202 h A 245 31 v L 0 31",
 "C": "M 540 548 C 495 642 405 696 296 696 A 0 360 h A 296 24 v C 405 24 495 78 540 172",
 "D": "M 0 31 L 0 689 L 190 689 A 500 360 h A 190 31 v L 0 31",
 "E": "M 392 689 L 0 689 L 0 31 L 400 31 M 0 369 L 352 369",
 "F": "M 388 689 L 0 689 L 0 31 M 0 352 L 338 352",
 "G": "M 542 555 C 497 644 405 696 296 696 A 0 360 h A 296 24 v C 460 24 568 140 568 335 L 338 335",
 "H": "M 0 31 L 0 689 M 460 31 L 460 689 M 0 369 L 460 369",
 "I": "M 0 31 L 0 689",
 "J": "M 292 689 L 292 200 A 145 24 v C 65 24 12 75 0 160",
 "K": "M 0 31 L 0 689 M 412 689 L 0 268 M 146 417 L 432 31",
 "L": "M 0 689 L 0 31 L 372 31",
 "M": "M 0 31 L 0 689 L 292 96 L 584 689 L 584 31",
 "N": "M 0 31 L 0 689 L 470 31 L 470 689",
 "O": loop(306, 360, 306, 336),
 "P": "M 0 31 L 0 689 L 222 689 A 412 503 h A 222 317 v L 0 317",
 "Q": loop(306, 360, 306, 336) + "M 392 214 L 592 10",
 "R": "M 0 31 L 0 689 L 222 689 A 412 503 h A 222 317 v L 0 317 M 222 317 L 428 31",
 "S": S,
 "T": "M 0 689 L 484 689 M 242 689 L 242 31",
 "U": "M 0 689 L 0 254 A 230 24 v A 460 254 h L 460 689",
 "V": "M 0 689 L 262 31 L 524 689",
 "W": "M 0 689 L 192 31 L 384 689 L 576 31 L 768 689",
 "X": "M 10 689 L 456 31 M 446 689 L 0 31",
 "Y": "M 0 689 L 242 336 L 484 689 M 242 336 L 242 31",
 "Z": "M 10 689 L 432 689 L 0 31 L 442 31",
 "a": BOWL + "M 400 484 L 400 31",
 "b": BOWL + "M 0 689 L 0 31",
 "c": "M 354 385 C 325 452 270 491 200 491 A 0 257.5 h A 200 24 v C 270 24 325 63 354 130",
 "d": BOWL + "M 400 689 L 400 31",
 "e": "M 2 262 L 394 262 A 198 491 v A 0 257.5 h A 198 24 v C 278 24 340 60 374 122",
 "f": "M 256 694 C 145 706 94 655 94 555 L 94 31 M 0 484 L 226 484",
 "g": BOWL + "M 400 484 L 400 18 A 200 -178 v C 118 -178 55 -146 22 -88",
 "h": "M 0 689 L 0 31 M 0 296 A 184 491 v A 358 306 h L 358 31",
 "i": "M 0 484 L 0 31 D 0 662",
 "j": "M 118 484 L 118 -52 C 118 -138 78 -182 0 -176 D 118 662",
 "k": "M 0 689 L 0 31 M 318 484 L 0 203 M 122 311 L 338 31",
 "l": "M 0 689 L 0 136 C 0 66 32 31 100 31",
 "m": "M 0 484 L 0 31 M 0 304 A 162 491 v A 312 324 h L 312 31 M 312 304 A 474 491 v A 624 324 h L 624 31",
 "n": "M 0 484 L 0 31 M 0 296 A 184 491 v A 358 306 h L 358 31",
 "o": loop(210, 257.5, 210, 233.5),
 "p": BOWL + "M 0 484 L 0 -178",
 "q": BOWL + "M 400 484 L 400 -178",
 "r": "M 0 484 L 0 31 M 0 268 C 0 412 78 500 212 487",
 "s": "M 308 398 C 288 456 238 491 168 491 A 16 372 h C 16 300 85 281 165 263 C 250 244 328 222 328 146 A 166 24 v C 84 24 24 62 0 128",
 "t": "M 104 640 L 104 142 C 104 66 140 26 224 32 M 0 484 L 220 484",
 "u": "M 0 484 L 0 209 A 174 24 v A 358 219 h M 358 484 L 358 31",
 "v": "M 0 484 L 192 31 L 384 484",
 "w": "M 0 484 L 150 31 L 300 484 L 450 31 L 600 484",
 "x": "M 6 484 L 346 31 M 340 484 L 0 31",
 "y": "M 0 484 L 195 31 M 390 484 L 150 -74 C 118 -148 72 -182 0 -176",
 "z": "M 6 484 L 344 484 L 0 31 L 352 31",
 "!": "M 0 689 L 0 230 D 0 44", '"': "M 0 689 L 0 478 M 122 689 L 122 478", "'": "M 0 689 L 0 478",
 "#": "M 176 660 L 96 60 M 372 660 L 292 60 M 34 462 L 446 462 M 0 258 L 412 258",
 "$": S + "M 212 786 L 212 -66",
 "%": loop(112, 540, 112, 156) + loop(528, 180, 112, 156) + "M 512 689 L 128 31",
 "&": "M 500 31 L 126 478 C 98 512 84 545 84 578 A 206 696 v A 326 582 h C 326 492 240 440 160 392 C 58 330 0 280 0 196 A 186 24 v C 332 24 442 130 456 292",
 "(": "M 128 752 C 44 632 0 480 0 265 C 0 50 44 -102 128 -222", ")": "M 0 752 C 84 632 128 480 128 265 C 128 50 84 -102 0 -222",
 "*": " ".join(f"M 0 560 L {140*math.sin(a*math.tau/5):.1f} {560+140*math.cos(a*math.tau/5):.1f}" for a in range(5)),
 "+": "M 0 340 L 420 340 M 210 550 L 210 130", "-": "M 0 284 L 232 284", ".": "D 0 44", ",": comma(0, 44),
 "/": "M 0 -20 L 262 740", "\\": "M 0 740 L 262 -20", ":": "D 0 44 D 0 442", ";": comma(0, 44) + "D 0 442",
 "<": "M 392 546 L 0 340 L 392 134", ">": "M 0 546 L 392 340 L 0 134", "=": "M 0 442 L 420 442 M 0 238 L 420 238",
 "?": "M 0 548 C 14 640 82 696 176 696 A 346 540 h C 346 400 170 392 170 230 D 170 44",
 "\u061f": "M 346 548 C 332 640 264 696 170 696 A 0 540 h C 0 400 176 392 176 230 D 176 44",
 "\u060c": comma(0, 276, -1),
 "@": loop(318, 308, 130, 146) + "M 448 454 L 448 250 C 448 188 476 154 526 154 C 616 154 670 230 670 330 A 340 664 v A 0 300 h A 332 -66 v C 420 -66 494 -42 552 2",
 "[": "M 132 740 L 0 740 L 0 -210 L 132 -210", "]": "M 0 740 L 132 740 L 132 -210 L 0 -210",
 "^": "M 0 446 L 164 689 L 328 446", "_": "M 0 -110 L 500 -110", "`": "M 0 712 L 104 596", "|": "M 0 740 L 0 -210",
 "{": "M 164 740 C 100 740 76 705 76 640 L 76 372 C 76 302 50 265 0 265 C 50 265 76 228 76 158 L 76 -110 C 76 -175 100 -210 164 -210",
 "}": "M 0 740 C 64 740 88 705 88 640 L 88 372 C 88 302 114 265 164 265 C 114 265 88 228 88 158 L 88 -110 C 88 -175 64 -210 0 -210",
 "~": "M 0 300 C 30 370 80 400 140 385 C 215 366 245 312 320 295 C 380 282 425 320 452 386",
 "\u2018": comma(0, 560, -1), "\u2019": comma(0, 660), "\u201c": comma(0, 560, -1) + comma(150, 560, -1), "\u201d": comma(0, 660) + comma(150, 660),
}


# Symbols the original did not have.
ARROW = "M 0 340 L 560 340 "
EXTRA = {
 "\u00d7": ("multiply", "M 0 490 L 300 190 M 300 490 L 0 190"), "\u00f7": ("divide", "M 0 340 L 420 340 D 210 560 D 210 120"),
 "\u2212": ("minus", "M 0 340 L 420 340"), "\u00b1": ("plusminus", "M 0 400 L 420 400 M 210 600 L 210 200 M 0 60 L 420 60"),
 "\u2260": ("notequal", "M 0 442 L 420 442 M 0 238 L 420 238 M 310 600 L 110 80"),
 "\u2264": ("lessequal", "M 392 600 L 0 410 L 392 220 M 0 60 L 392 60"), "\u2265": ("greaterequal", "M 0 600 L 392 410 L 0 220 M 0 60 L 392 60"),
 "\u2248": ("approxequal", "".join(f"M 0 {y} C 30 {y+70} 80 {y+100} 140 {y+85} C 215 {y+66} 245 {y+12} 320 {y-5} C 380 {y-18} 425 {y+20} 452 {y+86} " for y in (400, 170))),
 "\u2013": ("endash", "M 0 284 L 376 284"), "\u2014": ("emdash", "M 0 284 L 664 284"),
 "\u2022": ("bullet", "W 2.1 D 0 284"), "\u00b0": ("degree", "W .85 " + loop(82, 600, 82, 82)),
 "\u2039": ("guilsinglleft", "M 130 440 L 0 284 L 130 128"), "\u203a": ("guilsinglright", "M 0 440 L 130 284 L 0 128"),
 "\u00ab": ("guillemotleft", "M 130 440 L 0 284 L 130 128 M 310 440 L 180 284 L 310 128"),
 "\u00bb": ("guillemotright", "M 0 440 L 130 284 L 0 128 M 180 440 L 310 284 L 180 128"),
 "\u2192": ("arrowright", ARROW + "M 370 530 L 560 340 L 370 150"), "\u2190": ("arrowleft", ARROW + "M 190 530 L 0 340 L 190 150"),
 "\u2194": ("arrowboth", "M 0 340 L 680 340 M 500 520 L 680 340 L 500 160 M 180 520 L 0 340 L 180 160"),
 "\u2191": ("arrowup", "M 190 60 L 190 620 M 0 430 L 190 620 L 380 430"), "\u2193": ("arrowdown", "M 190 620 L 190 60 M 0 250 L 190 60 L 380 250"),
 "\u2713": ("checkmark", "M 0 330 L 170 130 L 490 590"), "\u2717": ("ballotx", "M 0 570 L 420 130 M 400 590 L 20 110"),
 "\u20ac": ("Euro", "M 520 590 C 480 660 415 696 345 696 A 90 360 h A 345 24 v C 415 24 480 60 520 130 M 0 430 L 400 430 M 0 290 L 380 290"),
 "\u00a3": ("sterling", "M 400 560 C 385 645 330 696 255 696 A 110 540 h C 110 440 150 380 150 260 C 150 140 100 60 0 31 L 420 31 M 0 350 L 320 350"),
 "\u00a5": ("yen", "M 0 689 L 230 350 L 460 689 M 230 350 L 230 31 M 50 330 L 410 330 M 50 180 L 410 180"),
 "\u00a2": ("cent", "M 354 385 C 325 452 270 491 200 491 A 0 257.5 h A 200 24 v C 270 24 325 63 354 130 M 200 610 L 200 -95"),
 "\u00a9": ("copyright", "W .8 " + loop(345, 360, 345, 345) + "M 470 470 C 445 520 400 545 350 545 A 170 360 h A 350 175 v C 400 175 445 200 470 250"),
 "\u00ae": ("registered", "W .8 " + loop(345, 360, 345, 345) + "M 240 180 L 240 540 L 350 540 A 455 445 h A 350 350 v L 240 350 M 350 350 L 460 180"),
 "\u2122": ("trademark", "W .75 M 0 689 L 230 689 M 115 689 L 115 400 M 320 400 L 320 689 L 430 500 L 540 689 L 540 400"),
 "\u2032": ("minute", "M 64 700 L 0 510"), "\u2033": ("second", "M 64 700 L 0 510 M 194 700 L 130 510"), "\u00b4": ("acute", "M 104 712 L 0 596"),
 "\u066a": ("uni066A", "M 400 689 L 60 31 D 90 560 D 370 160"),
 "\u00e9": ("eacute", SHAPES["e"] + " M 160 610 L 262 724"), "\u00e8": ("egrave", SHAPES["e"] + " M 236 610 L 134 724"),
 "\u061b": ("uni061B", comma(0, 318, -1) + "D 8 44"),
 # Allah ligature, upright, built like the standard form: tall alif, two equal lams, heh with its
 # own short stem; shadda and small alif stand above the middle lam.
 "\ufdf2": ("uniFDF2", "M 806 730 L 806 31 "
             "M 642 496 L 642 142 A 536 26 v A 430 142 h M 430 496 L 430 142 A 326 26 v A 222 142 h L 222 396 "
             "C 92 396 0 336 0 244 A 90 150 v C 160 150 222 204 222 286 "
             "W .64 M 324 704 A 377 628 v A 430 690 h M 430 690 A 483 628 v A 538 714 h M 430 798 L 430 864"),
}


def hobby(pts, closed=False):
    """The smooth curve a pen makes through points (Hobby's method), as cubics."""
    z = np.array([complex(*p) for p in pts]); n = len(z)
    if n == 2 and not closed:
        d = z[1] - z[0]; return [tuple((c.real, c.imag) for c in (z[0], z[0]+d/3, z[0]+2*d/3, z[1]))]
    d = np.roll(z, -1) - z if closed else z[1:] - z[:-1]
    L = np.abs(d); m = len(d); A = np.zeros((n, n)); B = np.zeros(n)
    psi = np.zeros(n)
    for i in range(n) if closed else range(1, n-1): psi[i] = np.angle(d[i % m] / d[i-1])
    for i in range(n):
        if not closed and i in (0, n-1):
            A[i, i] = 1; A[i, 1 if i == 0 else n-2] = 1
            B[i] = -psi[1] if i == 0 else 0
            continue
        h, k = 1 / L[i-1], 1 / L[i % m]; j = (i+1) % n
        A[i, i-1] += h; A[i, i] += 2*(h + k); A[i, j] += k
        B[i] = -2*h*psi[i] - k*psi[j]
    th = np.linalg.solve(A, B); out = []
    rho = lambda a, b: (2 + 2**.5 * (math.sin(a) - math.sin(b)/16) * (math.sin(b) - math.sin(a)/16) * (math.cos(a) - math.cos(b))) / \
                       (3 * (1 + .5*(5**.5 - 1)*math.cos(a) + .5*(3 - 5**.5)*math.cos(b)))
    for i in range(m):
        j = (i+1) % n; t, ph = th[i], -psi[j] - th[j]
        c1 = z[i] + d[i] * np.exp(1j*t) * min(rho(t, ph), .8); c2 = z[j] - d[i] * np.exp(-1j*ph) * min(rho(ph, t), .8)
        out.append(tuple((c.real, c.imag) for c in (z[i], c1, c2, z[j])))
    return out


FAIR = 6       # how far evening out may move a curve, in font units

def even_out(pts, closed=False):
    """Take the small wavers out of a curve, as a steady hand would, staying within FAIR of it."""
    if len(pts) < 4: return pts
    P = np.array([[(1-t)**3*a[k]+3*t*(1-t)**2*b[k]+3*t*t*(1-t)*c[k]+t**3*d[k] for k in (0, 1)]
                  for a, b, c, d in hobby(pts, closed) for t in np.arange(24)/24] + ([] if closed else [pts[-1]]))
    Q = np.vstack([P, P[:1]]) if closed else P
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]; n = max(12, int(L[-1] / 9))
    u = np.linspace(0, L[-1], n + 1); Q = np.c_[np.interp(u, L, Q[:, 0]), np.interp(u, L, Q[:, 1])]
    if closed: Q = Q[:-1]
    m = len(Q); D = np.eye(m)
    if closed:
        for _ in range(3): D = np.roll(D, -1, 0) - D
        fixed = []
    else: D = np.diff(D, 3, axis=0); fixed = [0, m-1]
    W = np.eye(m)
    for i in fixed: W[i, i] = 1e9
    lo, hi = -2.0, 7.0; best = Q
    for _ in range(12):
        lam = (lo + hi) / 2; R = np.linalg.solve(W + 10**lam * D.T @ D, W @ Q)
        if np.hypot(*(R - Q).T).max() <= FAIR: lo, best = lam, R
        else: hi = lam
    step = max(1, round(m / max(4, round(L[-1] / 62)))) ; k = list(range(0, m, step))
    if not closed:
        if m-1 - k[-1] < step * .6 and len(k) > 1: k.pop()
        k.append(m-1)
    elif m - k[-1] < step * .6: k.pop()
    return [tuple(best[i]) for i in k]


def strokes(path):
    """Split a path into smooth strokes (lists of cubics) and dots. Each has a pen (share, extra)."""
    t = path.replace(",", " ").split(); i = 0; out, dots, cur, segs = [], [], None, []; w, p = 1, 0
    def flush(closed=False):
        nonlocal segs
        # A corner starts a new stroke; the round pen tip rounds the join.
        runs = [[]]
        for s in segs:
            if runs[-1] and turn(runs[-1][-1], s) > .14: runs.append([])
            runs[-1].append(s)
        for r in runs:
            if r: out.append((r, closed and len(runs) == 1, (w, p)))
        segs = []
    def num(n):
        nonlocal i
        v = [float(x) for x in t[i:i+n]]; i += n; return v
    while i < len(t):
        c = t[i]; i += 1
        if c == "M": flush(); cur = tuple(num(2))
        elif c == "D": flush(); dots.append((tuple(num(2)), (w, p)))
        elif c == "W": flush(); w = num(1)[0]
        elif c == "P": flush(); p = num(1)[0]
        elif c == "Z": flush(True)
        elif c in ("H", "HZ"):
            pts = []
            while i < len(t) and not t[i].isalpha(): pts.append(tuple(num(2)))
            if c == "HZ": flush(); segs = hobby(even_out(pts, True), True); flush(True); cur = pts[0]; continue
            if cur is not None and cur != pts[0]: flush()
            segs += hobby(even_out(pts)); cur = pts[-1]
        else:
            q = cur
            if c == "L":
                e = tuple(num(2)); s = (q, tuple(q[k]+(e[k]-q[k])/3 for k in (0, 1)), tuple(q[k]+(e[k]-q[k])*2/3 for k in (0, 1)), e)
            elif c == "C":
                v = num(6); e = (v[4], v[5]); s = (q, (v[0], v[1]), (v[2], v[3]), e)
            else:
                e = tuple(num(2)); d = t[i]; i += 1; ww, hh = e[0]-q[0], e[1]-q[1]
                s = (q, (q[0]+K*ww, q[1]), (e[0], e[1]-K*hh), e) if d == "h" else (q, (q[0], q[1]+K*hh), (e[0]-K*ww, e[1]), e)
            segs.append(s); cur = e
    flush()
    return out, dots


def ang(a, b): return math.atan2(b[1]-a[1], b[0]-a[0])
def diff(a, b): return (b - a + math.pi) % math.tau - math.pi
def turn(s, n): return abs(diff(ang(s[2], s[3]), ang(n[0], n[1])))


def nodes(run):
    """Points and directions along a stroke: few, and closer together where it bends more."""
    t = np.linspace(0, 1, 41)[:, None]; X, A, keep = [], [], [0]; n = 0
    for k, s in enumerate(run):
        p0, p1, p2, p3 = map(np.array, s)
        x = (1-t)**3*p0 + 3*t*(1-t)**2*p1 + 3*t*t*(1-t)*p2 + t**3*p3
        d = (1-t)**2*(p1-p0) + 2*t*(1-t)*(p2-p1) + t*t*(p3-p2); a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        if n: a += math.tau * round((A[-1][-1] - a[0]) / math.tau); x, a = x[1:], a[1:]
        X.append(x); A.append(a); n += len(x)
        flat = lambda q: abs(diff(ang(q[0], q[1]), ang(q[2], q[3]))) < .01
        if k + 1 < len(run) and flat(s) != flat(run[k+1]): keep.append(n - 1)      # where a straight part ends
    X, A = np.vstack(X), np.concatenate(A); keep.append(n - 1)
    # also where an S changes direction, unless the turn is too small to see
    top = 0; way = 0
    for j in range(1, n):
        if way == 0:
            if abs(A[j] - A[0]) > .03: way = 1 if A[j] > A[0] else -1; top = j
        elif (A[j] - A[top]) * way >= 0: top = j
        elif abs(A[j] - A[top]) > .03: keep.append(top); way = -way; top = j
    keep = sorted(set(keep))
    cost = np.r_[0, np.cumsum(np.abs(np.diff(A)) / math.radians(28) + np.hypot(*np.diff(X, axis=0).T) / 170)]
    at = []
    for a, b in zip(keep, keep[1:]):
        m = 1 if abs(A[b] - A[a]) < .01 else max(1, math.ceil(cost[b] - cost[a]))
        at += list(np.linspace(cost[a], cost[b], m + 1)[:-1])
    at.append(cost[-1])
    return [((x, y), d) for x, y, d in zip(np.interp(at, cost, X[:, 0]), np.interp(at, cost, X[:, 1]), np.interp(at, cost, A))]


def draw(path, r, wide=1, about=0):
    """Run a round pen of radius r along the path. The points depend only on the path, so every
    weight has the same points and they can blend: that is what makes the font variable.
    wide stretches the path sideways around x = about, to keep openings open in heavy weights."""
    pen = TTGlyphPen(None); runs, dots = strokes(path)
    P = lambda p: (float(p[0]), float(p[1]))        # build.py rounds, once, on the finer final grid
    def cross(a, da, b, db):
        """Where two edge directions meet: the control point between them."""
        den = math.sin(db - da); chord = math.atan2(b[1]-a[1], b[0]-a[0])
        bends = diff(da, chord) * diff(chord, db) > 0        # not an S between these two points
        if abs(den) < .02 or not bends: return ((a[0]+b[0])/2, (a[1]+b[1])/2)
        u = ((b[0]-a[0])*math.sin(db) - (b[1]-a[1])*math.cos(db)) / den
        return a[0] + u*math.cos(da), a[1] + u*math.sin(da)
    def contour(edge):
        edge[-1] = (edge[0][0], edge[-1][1])
        pen.moveTo(P(edge[0][0]))
        for (a, da), (b, db) in zip(edge, edge[1:]):
            if abs(diff(da, db)) < .01: pen.lineTo(P(b))
            else: pen.qCurveTo(P(cross(a, da, b, db)), P(b))
        pen.closePath()
    X = lambda x: about + (x - about) * wide
    def side(ns, s, r, back=False):
        e = [((X(x) - s*r*math.sin(d), y + s*r*math.cos(d)), d + (math.pi if back else 0)) for (x, y), d in ns]
        return e[::-1] if back else e
    def cap(c, d, rad, n=4, sweep=math.pi):
        return [((X(c[0])+rad*math.cos(d+math.pi/2-sweep*k/n), c[1]+rad*math.sin(d+math.pi/2-sweep*k/n)), d-sweep*k/n) for k in range(n+1)]
    for run, closed, (w, p) in runs:
        q = r*w + p; ns = nodes(run)
        if closed:
            contour(side(ns, 1, q)); contour(side(ns, -1, q, True))
        else:
            contour(side(ns, 1, q) + cap(ns[-1][0], ns[-1][1], q)[1:] + side(ns, -1, q, True)[1:] + cap(ns[0][0], ns[0][1]+math.pi, q)[1:])
    for c, (w, p) in dots: contour(cap(c, 0, (r*w + p)*DOT, 8, math.tau))
    g = pen.glyph(round=float)
    g.flags[0] |= 0x40      # strokes overlap on purpose
    return g


def redraw(font, r):
    cm = font.getBestCmap()
    for ch, path in SHAPES.items():
        g = cm[ord(ch)]; font["glyf"][g] = draw(path, r)
        gl = font["glyf"][g]; gl.recalcBounds(font["glyf"])
        font["hmtx"][g] = (round(gl.xMax + 61), gl.xMin)


ALLAH_ROOM = 205      # space between ﷲ and the letter before it

def add_symbols(font, r):
    order = font.getGlyphOrder() + [n for n, _ in EXTRA.values()]
    font.setGlyphOrder(order); font["glyf"].glyphOrder = order
    for ch, (n, path) in EXTRA.items():
        gl = font["glyf"].glyphs[n] = draw(path, r); gl.recalcBounds(font["glyf"])
        side = 46
        gl.coordinates.translate((side - gl.xMin, 0)); gl.recalcBounds(font["glyf"])
        font["hmtx"][n] = (gl.xMax + (ALLAH_ROOM if n == "uniFDF2" else side), gl.xMin)
        for t in font["cmap"].tables:
            if t.isUnicode(): t.cmap[ord(ch)] = n
    for t in font["cmap"].tables:
        if t.isUnicode(): t.cmap[0x279D] = "arrowright"
