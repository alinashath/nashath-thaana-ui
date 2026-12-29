"""Build Nashath Thaana UI: one variable font (Light to Bold) and a file per weight.

    python3 build.py        writes fonts/

thaana.py   letters and fili, as pen paths traced from the original drawings
latin.py    numbers, English, symbols, and the pen that draws every path
fit.py      measuring tools for spacing
original/   the fonts as they were; never changed
"""
from collections import defaultdict
from multiprocessing import Pool
from fontTools import subset, varLib
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib import instancer
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent
from fit import *
from latin import add_symbols, draw, redraw
from thaana import FILI_AT, FILI_MOVE, NAMES

# ---- Tuning -----------------------------------------------------------------
# Lists are Light, Regular, Bold; the weights between follow by themselves.
CROWDING   = (0.00078, 0.00093, 0.00165)   # letter spacing: higher = tighter
MIN_GAP    = (90, 88, 72)   # letters never get closer than this
MIN_BARE   = (30, 30, 30)   # the same, measured straight across
WIDEN      = .0022          # how much heavy weights stretch sideways
WORD_GAP   = 2.2       # gap between words, in letter gaps, as the eye sees them
SPACE      = 364       # starting word space (was 547); the build then sets it for each weight
LATIN_SPACE = 270      # word space in English
EDGE       = 24        # room at the start (right) of a line
FILI_AWAY  = 40        # extra air between letters and all fili
FILI_STEP  = 36        # where a letter needs more room, fili move by whole steps, so lines stay lines
MARK_CLEAR = (100, 98, 84)  # fili to its own letter
MARK_GAP   = (44, 44, 38)   # fili to a neighbouring fili or letter
WORD_MARKS = 150       # fili to a fili of the next word: enough to still see a space
ROOM_STEP  = 32        # extra room for clashing vowels comes in these steps
PUNCT = ["afii57388", "uni061B", "afii57407", "period", "colon", "exclam",
         "comma.thaa", "hyphen.thaa", "semicolon", "question", "parenleft", "parenright"]
HUG = {"afii57388": 1.7, "comma.thaa": 1.7, "uni061B": 1.5, "parenleft": 1.8, "parenright": 1.8, "period": 1.3, "colon": 1.3}   # how closely these follow a word
THAANA_MID = 220       # middle of the Thaana letters: commas and dashes sit here
PEN        = {"Light": 23, "Regular": 31, "Medium": 45.5, "SemiBold": 51, "Bold": 56}      # half the stroke width
# Unified for both weights, so changing weight never moves a line.
ASC, DESC, GAP = 905, -450, 90
FINE       = 2         # all numbers here are per 1000; the files use a grid this much finer, for smooth curves


def shift(font, g, dx=0, dy=0):
    gl = font["glyf"][g]
    if gl.numberOfContours > 0:
        gl.coordinates.translate((dx, dy)); gl.recalcBounds(font["glyf"])
    adv = font["hmtx"][g][0]
    font["hmtx"][g] = (adv, getattr(gl, "xMin", 0))


def set_bearings(font, g, l, r):
    gl = font["glyf"][g]
    shift(font, g, round(l) - gl.xMin)
    font["hmtx"][g] = (round(gl.xMax + r), gl.xMin)


def add_glyph(font, name, code, parts, adv):
    gl = Glyph(); gl.numberOfContours = -1 if parts else 0
    if parts:
        gl.components = []
        for base, x, y in parts:
            c = GlyphComponent(); c.glyphName, c.x, c.y, c.flags = base, round(x), round(y), 0x204
            gl.components.append(c)
    font.setGlyphOrder(font.getGlyphOrder() + [name])
    font["glyf"].glyphs[name] = gl; font["glyf"].glyphOrder = font.getGlyphOrder()
    if parts: gl.recalcBounds(font["glyf"])
    font["hmtx"][name] = (round(adv), getattr(gl, "xMin", 0))
    if code:
        for t in font["cmap"].tables:
            if t.isUnicode(): t.cmap[code] = name


def clean(font):
    for t in ("FFTM", "GSUB", "GPOS", "GDEF"):
        if t in font: del font[t]
    for t in font["cmap"].tables:
        for c in [c for c in t.cmap if 0xE000 <= c <= 0xF8FF]: del t.cmap[c]
    o = subset.Options(); o.glyph_names = True; o.name_IDs = ["*"]; o.notdef_outline = True; o.hinting = True
    s = subset.Subsetter(o); s.populate(unicodes=font.getBestCmap().keys()); s.subset(font)


def punctuation(font):
    gl, hm = font["glyf"], font["hmtx"]
    dot, com = gl["period"], gl["comma"]
    shift(font, "period", 0, gl["colon"].yMin - dot.yMin)
    a = gl["afii57388"]
    shift(font, "afii57388", 0, round(THAANA_MID - (a.yMin + a.yMax) / 2))
    shift(font, "comma", 0, gl["semicolon"].yMin - com.yMin)
    for g, l, r in (("period", 62, 62), ("comma", 72, 62), ("colon", 74, 74), ("semicolon", 66, 74), ("exclam", 84, 84),
                    ("afii57388", 62, 58), ("uni061B", 62, 58), ("afii57407", 56, 56), ("question", 56, 56), ("quotesingle", 60, 60),
                    ("quotedbl", 60, 60), ("quoteleft", 50, 50), ("quoteright", 50, 50), ("quotedblleft", 50, 50), ("quotedblright", 50, 50),
                    ("numbersign", 40, 40), ("dollar", 44, 44), ("percent", 46, 46), ("ampersand", 46, 30), ("asterisk", 40, 40), ("plus", 50, 50),
                    ("less", 50, 50), ("equal", 50, 50), ("greater", 50, 50), ("at", 52, 52), ("backslash", 24, 24), ("asciicircum", 40, 40),
                    ("underscore", 0, 0), ("grave", 60, 60), ("braceleft", 44, 44), ("bar", 90, 90), ("braceright", 44, 44), ("asciitilde", 46, 46), ("parenleft", 74, 44), ("parenright", 44, 74), ("bracketleft", 78, 50),
                    ("bracketright", 50, 78), ("hyphen", 48, 48), ("slash", 24, 24)):
        set_bearings(font, g, l, r)
    pw = hm["period"][0]
    add_glyph(font, "ellipsis", 0x2026, [("period", 0, 0), ("period", pw, 0), ("period", 2*pw, 0)], 3*pw)
    add_glyph(font, "periodcentered", 0xB7, [("period", 0, 215)], pw)
    for t in font["cmap"].tables:
        if t.isUnicode(): t.cmap.update({0xA0: "space", 0x2010: "hyphen", 0x2011: "hyphen"})
    # Versions for Thaana text, in the middle of the letters. English and numbers keep the normal ones.
    for g in ("comma", "hyphen", "endash", "emdash"):
        gl[g].recalcBounds(gl)
        add_glyph(font, g + ".thaa", None, [(g, 0, THAANA_MID - (gl[g].yMin + gl[g].yMax) / 2)], hm[g][0])
    hm["space"] = (SPACE, 0)
    cx0 = (gl["period"].xMin + gl["period"].xMax) / 2 - 50
    r = 175; dots = [("period", 200 + r*np.cos(a) - cx0, 190 + r*np.sin(a) - 44) for a in np.arange(10) * np.pi / 5]
    add_glyph(font, "uni25CC", 0x25CC, dots, 500)
    for c, n, w in ((0x2009, "thinspace", 160), (0x202F, "uni202F", 160)): add_glyph(font, n, c, [], w)
    for c, n in ((0x200C, "zwnj"), (0x200D, "zwj"), (0x200E, "lrm"), (0x200F, "rlm")): add_glyph(font, n, c, [], 0)


CENTRED = """@LOW = [comma hyphen endash emdash];  @MID = [comma.thaa hyphen.thaa endash.thaa emdash.thaa];
@NUM = [zero one two three four five six seven eight nine];
lookup centre { sub @LOW by @MID; } centre;
feature rtla { lookup centre; } rtla;        # every right-to-left run; "1,250" and English run left to right
feature calt { script thaa; language dflt;   # the same for apps without rtla
  ignore sub @NUM @LOW' @NUM; sub @LOW' lookup centre; } calt;
"""


def digits_and_latin(font):
    """Even sidebearings: the originals all had 61 on the right, whatever the shape."""
    names = "zero one two three four five six seven eight nine".split()
    def stem(h):
        ys = np.array([[0, 0, 0, h]], float); return profile(ys)
    def fit(g, h, gap, least=4):
        s = stem(h); t = pressure(s, s, gap)
        P = profile(segments(font, g)); gl = font["glyf"][g]
        # distance from a vertical stem on each side, minus half the stem gap
        left = solve(P, s, t, 60) + gl.xMin - gap/2
        right = solve(s, P, t, 60) - gl.xMax - gap/2
        set_bearings(font, g, max(left, least), max(right, least))
    for c in range(0x41, 0x5B): fit(chr(c), 720, 178)
    for c in range(0x61, 0x7B): fit(chr(c), 515, 140)
    for g in names: fit(g, 695, 172, 36)
    wide = max(font["hmtx"][g][0] for g in names)
    for g in names:
        w = font["hmtx"][g][0]
        add_glyph(font, g + ".tnum", None, [(g, (wide - w) / 2, 0)], wide)
    return "feature tnum { " + " ".join(f"sub {g} by {g}.tnum;" for g in names) + " } tnum;\n"


def latin_kerning(font):
    """AV, To, Ty and friends: only pairs that look clearly too open or tight."""
    glyphs = [chr(c) for c in (*range(0x41, 0x5B), *range(0x61, 0x7B))]
    P = {g: profile(segments(font, g)) for g in glyphs}
    P0 = lambda h: profile(np.array([[0, 0, 0, h]], float))
    T = {True: pressure(P0(720), P0(720), 178), False: pressure(P0(515), P0(515), 140)}
    out = []
    for a in glyphs:
        if a not in "AFKLPRTVWXYfkrtvwxyz": continue
        for b in glyphs:
            if a.islower() and b.isupper(): continue
            d = solve(P[b], P[a], (T[a.isupper()] * T[b.isupper()]) ** .5, 86)
            k = round(.8 * (d - font["hmtx"][a][0]))
            if k <= -12: out.append(f"  pos {a} {b} {max(k, -95)};")
    for a, b in [(a, b) for a in "BCDEGHMNOQSUabcdeghmnopqsu" for b in "TVWYAvwy"]:
        if a.islower() and b.isupper() and b == "A": continue
        d = solve(P[b], P[a], (T[a.isupper()] * T[b.isupper()]) ** .5, 86)
        k = round(.8 * (d - font["hmtx"][a][0]))
        if k <= -12: out.append(f"  pos {a} {b} {max(k, -95)};")
    out.append(f"  pos [{' '.join(glyphs)} zero one two three four five six seven eight nine] space {LATIN_SPACE - SPACE};")   # English needs less word space
    print(f"  English kerning pairs {len(out)}")
    return out


def redraw_thaana(font, r):
    """All letters and fili from their pen paths; heavy weights are stretched a little."""
    if "uni07B1" not in font["glyf"].glyphs: add_glyph(font, "uni07B1", 0x7B1, [], 0)
    wide = 1 + max(0, r - 31) * WIDEN
    at = {f"uni{ord(c):04X}": x for c, (x, _) in FILI_AT.items()}
    for g, path in NAMES.items():
        gl = font["glyf"][g] = draw(path, r, wide if g in LETTERS else 1, at.get(g, 0))
        gl.recalcBounds(font["glyf"])
        font["hmtx"][g] = (0, gl.xMin)


def mark_offsets(fonts):
    """(dx, dy) that puts each fili on each letter: one line for all, moved by whole steps only
    where a tall or deep letter needs it in any weight."""
    pts = [{g: segments(f, g)[:, :2] for g in LETTERS + MARKS} for f in fonts]; out = {}
    for c, at in FILI_AT.items():
        for mc, (dx, line) in FILI_MOVE.items():
            b, m = f"uni{ord(c):04X}", f"uni{ord(mc):04X}"; up = m in TOP
            x = at[not up] + dx - (pts[1][m][:, 0].min() + pts[1][m][:, 0].max()) / 2; line += FILI_AWAY if up else -FILI_AWAY; dy = line
            near = lambda i: np.hypot(*(pts[i][m][:, None] + [x, dy] - pts[i][b][None]).transpose(2, 0, 1)).min()
            while any(near(i) < MARK_CLEAR[i] for i in range(3)) and abs(dy - line) < 300: dy += FILI_STEP if up else -FILI_STEP
            out[b, m] = (round(x), dy, dy != line)
    return out


def distances(job):
    """Ideal distance between every pair of letters in one weight (the slow part)."""
    P, crowding, gap, k = job
    return [[solve(P[A], P[B], crowding * HUG.get(B, 1), gap) for B in LETTERS + PUNCT] for A in LETTERS[k::3]]


def word_distances(job):
    """The same across a word space."""
    P, crowd, n = job
    return np.array([[solve(P[A], P[B], crowd, 60) for B in LETTERS[:n]] for A in LETTERS[:n]])


def vowel_rules(N):
    """Turn the room each letter + fili + letter + fili needs into as few rules as possible."""
    rules = []
    for m1 in [None] + MARKS:
        for m2 in MARKS + [None]:
            if not m1 and not m2: continue
            top = np.maximum.reduce([N[k] for k in ((m1, m2), (m1, None), (None, m2)) if k in N])
            E = np.ceil(np.maximum(0, top) / ROOM_STEP).astype(int) * ROOM_STEP; E[top < 8] = 0
            groups = defaultdict(list)
            for i, A in enumerate(LETTERS): groups[tuple(E[i])].append(A)
            for row, As in groups.items():
                for v in sorted(set(row) - {0}): rules.append((As, m1, [B for B, e in zip(LETTERS, row) if e == v], m2, v))
    rules.sort(key=lambda q: -((q[1] is not None) + (q[3] is not None)))
    merged = defaultdict(list)      # same letters and room, different second fili: one rule
    for As, m1, Bs, m2, v in rules: merged[tuple(As), m1, tuple(Bs), v, m2 is None].append(m2)
    return merged


def thaana(fonts, pool, latin):
    """Spacing for all weights. Kerning, fili positions and letter origins are shared; only the
    width of each letter changes with weight, so the font stays small and nothing jumps."""
    base = LETTERS + PUNCT; n = len(LETTERS)
    P = [{b: profile(segments(f, b)) for b in base} for f in fonts]
    parts = pool.map(distances, [(P[w], CROWDING[w], MIN_GAP[w], k) for w in range(3) for k in range(3)], 1)
    D = np.zeros((3, n, len(base)))
    for i, part in enumerate(parts): D[i // 3, i % 3::3] = part
    core = D[1][:, :n]; r = np.median(core, 0); l = np.zeros(n)
    for _ in range(30):
        l = np.median(core - r, 1); r = np.median(core - l[:, None], 0)
    ink = lambda f, side: np.array([bounds(segments(f, b))[side] for b in LETTERS])
    c = np.min(r - ink(fonts[1], 2)) - EDGE      # no letter pokes out past the right edge of a line
    l, r = np.round(l + c), np.round(r - c)
    kern = defaultdict(dict)
    for i, A in enumerate(LETTERS):
        for j, B in enumerate(base):
            k = round((D[1][i, j] - l[i] - (r[j] if j < n else fonts[1]["hmtx"][B][0])) / 2) * 2
            if abs(k) >= 6: kern[A][B] = k
    K = np.array([[kern[A].get(B, 0) for B in LETTERS] for A in LETTERS])
    off = mark_offsets(fonts); N = {}
    widths, sides = [], []
    for w, f in enumerate(fonts):
        rw = r if w == 1 else np.round(np.median(D[w][:, :n] - l[:, None] - K, 0))
        raw = {m: segments(f, m) for m in MARKS}
        Q = {(b, None): profile(segments(f, b), pad=30) for b in LETTERS}
        # Never let bare letters come too close in a heavier or lighter weight.
        tight = np.array([[MIN_BARE[w] - hgap(Q[A, None], Q[B, None]) - l[i] - K[i, j] for j, B in enumerate(LETTERS)] for i, A in enumerate(LETTERS)])
        rw = np.maximum(rw, np.ceil(tight.max(0)))
        Q.update({(b, m): profile(raw[m], *off[b, m][:2], pad=30) for b in LETTERS for m in MARKS})
        L_ = {m: np.array([Q[b, m][0] for b in LETTERS]) for m in [None] + MARKS}; R_ = {m: np.array([Q[b, m][1] for b in LETTERS]) for m in [None] + MARKS}
        dist = l[:, None] + rw[None] + K
        for m1 in [None] + MARKS:
            for m2 in [None] + MARKS:
                if m1 or m2:
                    e = MARK_GAP[w] - (L_[m1][:, None] - R_[m2][None]).min(2) - dist
                    N[m1, m2] = np.maximum(N.get((m1, m2), -1e9), e)
        for i, b in enumerate(LETTERS):
            shift(f, b, int(l[i])); f["hmtx"][b] = (int(l[i] + rw[i]), f["glyf"][b].xMin)
        widths.append(rw); sides.append((L_, R_))
        print(f"  {STYLES[w]}: mean letter width {np.mean((l + rw)[:24]):.0f}")
    # Word spaces: the same optical gap between any two words, whatever letters they end and start with.
    U = 24      # the everyday letters
    aim = [WORD_GAP * np.mean([optical(pressure(P[w][A], P[w][B], l[i] + widths[w][j] + K[i, j]))
                               for i, A in enumerate(LETTERS[:U]) for j, B in enumerate(LETTERS[:U])]) for w in range(3)]
    gaps = pool.map(word_distances, [(P[w], crowding(aim[w]), n if w == 1 else U) for w in range(3)], 1)
    e = gaps[1] - l[:, None] - widths[1][None]
    first = np.median(e, 1) - np.median(e[:U, :U]); last = np.median(e - first[:, None], 0); last -= np.median(last[:U])
    last, first = (np.round(v / 2) * 2 for v in (last, first))      # 'first' is the letter before the space, 'last' the one after
    for w, f in enumerate(fonts):
        e = gaps[w][:U, :U] - l[:U, None] - widths[w][None, :U] - first[:U, None] - last[None, :U]
        f["hmtx"]["space"] = (round(np.median(e)), 0); print(f"  {STYLES[w]}: word space {f['hmtx']['space'][0]}")
    M = {}
    for w, f in enumerate(fonts):      # vowels that would meet across the space
        L_, R_ = sides[w]; dist = l[:, None] + widths[w][None] + first[:, None] + last[None] + f["hmtx"]["space"][0]
        for m1 in [None] + MARKS:
            for m2 in [None] + MARKS:
                if m1 or m2: M[m1, m2] = np.maximum(M.get((m1, m2), -1e9), WORD_MARKS - (L_[m1][:, None] - R_[m2][None]).min(2) - dist)
    merged, apart = vowel_rules(N), vowel_rules(M)
    levels = {k[3] for k in [*merged, *apart]}
    fea = [f"markClass {m} <anchor 0 0> @M{m[3:]};" for m in MARKS]
    fea += [f"lookup room{v} {{ pos [{' '.join(LETTERS)}] <{v} 0 {v} 0>; }} room{v};" for v in sorted(levels)]
    fea += ["feature kern {", " script DFLT; language dflt;", " lookup pairs { lookupflag IgnoreMarks;"]
    fea += [f"  pos {A} <{k} 0 {k} 0> {B};" for A, row in kern.items() for B, k in row.items()]
    fea += [f"  pos {A} <{k:.0f} 0 {k:.0f} 0> space;" for A, k in zip(LETTERS, first) if abs(k) >= 4]
    fea += [f"  pos space <{k:.0f} 0 {k:.0f} 0> {B};" for B, k in zip(LETTERS, last) if abs(k) >= 4]
    fea += [" } pairs;", " lookup english { lookupflag 0;"] + latin.get() + [" } english;", " lookup sentence { lookupflag 0;",
        f"  pos [A-Z a-z zero one two three four five six seven eight nine] [period comma colon semicolon question exclam percent parenright]' -130 space;", " } sentence;",
        " lookup vowels { lookupflag 0;"]
    for found, space in ((merged, ""), (apart, "space ")):
        for (As, m1, Bs, v, none), m2s in found.items():
            fea.append(f"  pos [{' '.join(As)}]' lookup room{v} {m1 or ''} {space}[{' '.join(Bs)}]{'' if none else ' [' + ' '.join(m2s) + ']'};")
    fea += [" } vowels;"] + [f" script {s}; language dflt; lookup pairs; lookup english; lookup sentence; lookup vowels;" for s in ("latn", "thaa")] + ["} kern;"]
    fea += ["feature mark {", " script DFLT; language dflt;", " lookup vowel_marks { lookupflag 0;"]
    for i, b in enumerate(LETTERS):
        fea.append(f"  pos base {b} " + " ".join(f"<anchor {off[b, m][0] + int(l[i])} {off[b, m][1]}> mark @M{m[3:]}" for m in MARKS) + ";")
    mid = lambda m: round(250 - sum(bounds(segments(fonts[1], m))[::2]) / 2)
    fea.append("  pos base uni25CC " + " ".join(f"<anchor {mid(m)} {off['uni0787', m][1]}> mark @M{m[3:]}" for m in MARKS) + ";")
    fea += [" } vowel_marks;"] + [f" script {s}; language dflt; lookup vowel_marks;" for s in ("latn", "thaa")] + ["} mark;"]
    print(f"  kerning pairs {sum(map(len, kern.values()))}, fili rules {len(merged)} in words + {len(apart)} between, most room {max(levels)}, moved fili {sum(o[2] for o in off.values())}")
    return "\n".join(fea)


REPO = "https://github.com/alinashath/nashath-thaana-ui"
COPYRIGHT = f"Copyright 2026 The Nashath Thaana UI Project Authors ({REPO})"
ABOUT = "A Thaana (Dhivehi) typeface for apps and websites, with matching English letters and numbers. Drawn by Ali Nashath."
SAMPLE = "އެންމެހައި އިންސާނުންވެސް އުފަންވަނީ، މިނިވަންކަމުގައި"
LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org"


def metadata(font, style, weight):
    h, o = font["hhea"], font["OS/2"]
    asc, desc, gap = ASC*FINE, DESC*FINE, GAP*FINE
    h.ascent, h.descent, h.lineGap = asc, desc, gap
    o.sTypoAscender, o.sTypoDescender, o.sTypoLineGap = asc, desc, gap
    o.usWinAscent, o.usWinDescent = 1000*FINE, 480*FINE
    o.version = 4; o.usWeightClass = weight
    bold = style == "Bold"; font["head"].macStyle = int(bold)      # Regular and Bold are a pair, so a B button finds the real Bold
    o.fsSelection = (0x20 if bold else 0x40) | 0x80                 # 0x80: the same line height on Windows as elsewhere
    o.achVendID = "NONE"                                           # no registered maker code
    o.panose.bFamilyType, o.panose.bSerifStyle, o.panose.bProportion = 2, 15, 0      # text, rounded, no fixed proportion
    o.panose.bWeight = {300: 3, 400: 5, 500: 6, 600: 7, 700: 8}[weight]
    g = font["glyf"]
    o.sxHeight, o.sCapHeight, o.usDefaultChar, o.usBreakChar, o.usMaxContext = g["x"].yMax, g["H"].yMax, 0, 32, 4
    o.recalcUnicodeRanges(font); o.recalcAvgCharWidth(font)
    font["gasp"].gaspRange = {0xFFFF: 0x000A}      # smooth at every size, no hinting
    font["head"].fontRevision = 2.1
    fam = "Nashath Thaana UI"; ps = "NashathThaanaUI-" + style; nm = font["name"]
    for n in [n for n in nm.names if n.platformID == 1 or n.nameID < 26]: nm.names.remove(n)
    pair = style in ("Regular", "Bold")      # old apps know only these two per family; the rest get their own family name
    names = {0: COPYRIGHT, 1: fam if pair else f"{fam} {style}", 2: style if pair else "Regular", 3: f"2.100;{ps}",
             4: f"{fam} {style}", 5: "Version 2.100", 6: ps, 8: "Ali Nashath", 9: "Ali Nashath", 10: ABOUT, 11: REPO,
             12: "https://github.com/alinashath", 13: LICENSE, 14: "https://openfontlicense.org", 19: SAMPLE}
    if not pair: names.update({16: fam, 17: style})
    if "fvar" in font:
        names[25] = "NashathThaanaUI"
        for v in font["fvar"].instances:
            v.postscriptNameID = nm.addMultilingualName({"en": "NashathThaanaUI-" + nm.getDebugName(v.subfamilyNameID)}, mac=False)
    for i, text in names.items(): nm.setName(text, i, 3, 1, 0x409)
    nm.removeUnusedNames(font)
    meta = font["meta"] = newTable("meta"); meta.data = {"dlng": "dv-Thaa", "slng": "Thaa, Latn"}      # made for, and also supports


STYLES = ("Light", "Regular", "Bold")
WEIGHTS = {"Light": 300, "Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}


def master(r):
    font = TTFont("original/NashathThaanaUI.ttf")
    clean(font); redraw_thaana(font, r); redraw(font, r); add_symbols(font, r); punctuation(font)
    tnum = digits_and_latin(font)
    return font, tnum


def static(job):
    """One ordinary font file per weight, cut from the variable font."""
    style, w = job
    f = instancer.instantiateVariableFont(TTFont("fonts/NashathThaanaUI-Variable.ttf"), {"wght": w}, inplace=True)
    if "STAT" in f: del f["STAT"]
    metadata(f, style, w)
    f.save("fonts/NashathThaanaUI" + ("" if style == "Regular" else style) + ".ttf")


def main():
    with Pool(4) as pool:
        out = pool.map(master, [PEN[s] for s in STYLES], 1); fonts = [f for f, _ in out]
        english = pool.apply_async(latin_kerning, (fonts[1],))
        fea = ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem thaa dflt;\n" + CENTRED + out[1][1]
               + thaana(fonts, pool, english))
        rules = fonts[1]; bases = [g for g in rules.getGlyphOrder() if g not in MARKS]
        fea += f"\ntable GDEF {{ GlyphClassDef [{' '.join(bases)}], , [{' '.join(MARKS)}], ; }} GDEF;\n"
        addOpenTypeFeaturesFromString(rules, fea)
        for f in fonts: scale_upem(f, 1000 * FINE)
        rules = {t: rules.tables.pop(t) for t in ("GDEF", "GPOS", "GSUB")}
        ds = DesignSpaceDocument()
        ds.addAxisDescriptor(name="Weight", tag="wght", minimum=300, default=400, maximum=700,
                             map=[(w, PEN[s]) for s, w in WEIGHTS.items()])
        for s, f in zip(STYLES, fonts):
            ds.addSourceDescriptor(font=f, name=s, familyName="Nashath Thaana UI", styleName=s, location={"Weight": PEN[s]})
        for s in WEIGHTS:
            ds.addInstanceDescriptor(familyName="Nashath Thaana UI", styleName=s, location={"Weight": PEN[s]})
        font, _, _ = varLib.build(ds, exclude=["MVAR"])
        for t, v in rules.items(): font[t] = v
        buildStatTable(font, [dict(tag="wght", name="Weight", values=[
            dict(value=w, name=s, **({"flags": 2, "linkedValue": 700} if w == 400 else {})) for s, w in WEIGHTS.items()])])
        metadata(font, "Regular", 400)
        font.save("fonts/NashathThaanaUI-Variable.ttf")
        pool.map(static, WEIGHTS.items(), 1)
    try:
        import brotli
        f = TTFont("fonts/NashathThaanaUI-Variable.ttf"); f.flavor = "woff2"; f.save("fonts/NashathThaanaUI-Variable.woff2")
    except ImportError: print("  brotli is not installed: no .woff2 written")


if __name__ == "__main__":
    main()
