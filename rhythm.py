"""How even is the spacing in real text?   python3 rhythm.py text.txt font.ttf [more fonts]
Optical gap = the space the eye sees between two letters (from crowding, see fit.py), per 1000."""
import re, subprocess, sys
from collections import Counter
from multiprocessing import Pool
from fontTools.ttLib import TTFont
from fit import *

def run(job):
    path, text = job; f = TTFont(path); U = f["head"].unitsPerEm / 1000; cm = f.getBestCmap(); rev = {g: c for c, g in cm.items()}
    P = {}
    text = "\n".join(l for l in text.split("\n") if l)
    out = subprocess.run(["hb-shape", "--direction=rtl", "--script=thaa", "--no-clusters", "--features=-liga", path], input=text, capture_output=True, text=True, check=True).stdout
    pairs = Counter()
    for line in out.splitlines():
        x = 0; prev = None; words = False
        for n, dx, adv in re.findall(r"([\w.]+)(?:@(-?\d+),-?\d+)?\+(-?\d+)", line):
            c = rev.get(n, 0)
            if 0x780 <= c < 0x7A6 or c == 0x7B1:
                X = x + int(dx or 0)
                if prev: pairs[n, prev[0], round((X - prev[1]) / U), words] += 1      # right letter, left letter
                prev, words = (n, X), False
            elif n == "space": words = True
            elif not 0x7A6 <= c <= 0x7B0: prev = None
            x += int(adv)
    res = {False: [], True: []}
    for (a, b, d, w), k in pairs.items():
        for n in (a, b):
            if n not in P: P[n] = profile(segments(f, n) / U)
        res[w] += [(optical(pressure(P[a], P[b], d)), a, b)] * k
    s = f"{path[-46:]:46}"
    for w, name in ((False, "letters"), (True, "words")):
        v = np.array([r[0] for r in res[w]]); s += f"  {name} {np.mean(v):4.0f} ± {np.std(v):3.0f} ({100*np.std(v)/np.mean(v):.0f}%)"
    return s + f"  word/letter {np.mean([r[0] for r in res[True]])/np.mean([r[0] for r in res[False]]):.2f}"
if __name__ == "__main__":
    text = open(sys.argv[1], encoding="utf8").read()
    with Pool(4) as p: print("\n".join(p.map(run, [(f, text) for f in sys.argv[2:]], 1)))
