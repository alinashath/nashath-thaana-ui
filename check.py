"""Shape every letter+vowel+letter+vowel combination with HarfBuzz and look for
crashes between neighbours.   python3 check.py [fonts|original]"""
import itertools, os, re, subprocess, sys, tempfile
from multiprocessing import Pool
from fontTools.ttLib import TTFont
from fit import *
C = [chr(c) for c in (*range(0x780, 0x7A6), 0x7B1)]; V = [""] + [chr(c) for c in range(0x7A6, 0x7B1)]

FILES = ["NashathThaanaUI" + s for s in ("Light", "", "Medium", "SemiBold", "Bold")]

def run(job):
    folder, file, gap = job       # gap: "" for neighbours in a word, " " for the end and start of two words
    path = f"{folder}/{file}.ttf"; font = TTFont(path); U = font['head'].unitsPerEm / 1000; segs = {}; prof = {}; cache = {}
    words = [a+v+gap+b+w for a, v, b, w in itertools.product(C, V, C, V)]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf8") as t:
        t.write("\n".join(words)); t.flush()
        out = subprocess.run(["hb-shape", "--direction=rtl", "--script=thaa", "--no-clusters", path, f"--text-file={t.name}"],
                             capture_output=True, text=True, check=True).stdout.split("\n")
    def P(g, y):
        if (g, y) not in prof:
            if g not in segs: segs[g] = segments(font, g) / U
            prof[g, y] = profile(segs[g], 0, y, pad=20)
        return prof[g, y]
    res = []
    for w, line in zip(words, out):
        x = 0; items = []
        for g, dx, dy, adv in re.findall(r"([\w.]+)(?:@(-?\d+),(-?\d+))?\+(-?\d+)", line):
            if g != "space": items.append((g, x + int(dx or 0) / U, int(dy or 0) / U))
            x += int(adv) / U
        # visual order: marks precede their base; split after the first base
        mark = lambda g: g in MARKS
        k = next(i for i, it in enumerate(items) if not mark(it[0])) + 1
        left, right = items[:k], items[k:]
        if not right: res.append((999, w)); continue
        m = 1e9
        for (g, gx, gy), (h, hx, hy) in itertools.product(right, left):
            key = (g, gy, h, hy)
            if key not in cache: cache[key] = hgap(P(g, gy), P(h, hy))
            m = min(m, gx - hx + cache[key])
        res.append((m, w))
    g = np.array([r[0] for r in res]); worst = sorted(res)[:4]
    if gap: return f"{path}\n   across a word space: {len(res)} combinations, smallest gap {g.min():.0f}  " + " ".join(f"{w} {m:.0f}" for m, w in worst)
    # each fili against its own letter
    own = []
    with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf8") as t:
        W = [a+v for a in C for v in V[1:]]; t.write("\n".join(W)); t.flush()
        out = subprocess.run(["hb-shape", "--direction=rtl", "--script=thaa", "--no-clusters", path, f"--text-file={t.name}"],
                             capture_output=True, text=True, check=True).stdout.split("\n")
    for w, line in zip(W, out):
        it = re.findall(r"([\w.]+)(?:@(-?\d+),(-?\d+))?\+(-?\d+)", line)
        if len(it) != 2: continue
        p, q = [(segments(font, n)[:, :2] + [int(x or 0), int(y or 0)]) / U for n, x, y, _ in it]
        own.append((np.hypot(*(p[:, None] - q[None]).transpose(2, 0, 1)).min(), w))
    own.sort()
    return (f"{path}\n   neighbours: {len(res)} combinations, touching {(g < 10).sum()}, smallest gap {g.min():.0f}  " + " ".join(f"{w} {m:.0f}" for m, w in worst)
            + f"\n   fili on own letter: {len(own)} combinations, touching {sum(m < 10 for m, _ in own)}, smallest gap {own[0][0]:.0f}  " + " ".join(f"{w} {m:.0f}" for m, w in own[:4]))

if __name__ == "__main__":
    dirs = sys.argv[1:] or ["fonts"]
    with Pool(4) as p:
        print("\n".join(p.map(run, [(d, f, gap) for gap in ("", " ") for d in dirs for f in FILES if os.path.exists(f"{d}/{f}.ttf")], 1)))
