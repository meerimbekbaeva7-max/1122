"""Addresses for every Bishkek building: real OSM numbers, street from the nearest road when missing,
and estimated numbers (interpolated between real neighbours on the same street and side), flagged est=1."""
import math, re
def build(bc, roads, box, proj):
    x0, y0 = proj(box[1], box[2]); x1, y1 = proj(box[3], box[0])
    G = {}; CS = 120; segs = []
    for cl, nm, xy, refs, tol in roads:
        if not nm or not (x0 <= xy[len(xy) // 2][0] <= x1 and y0 <= xy[len(xy) // 2][1] <= y1): continue
        for i in range(len(xy) - 1):
            a, b = xy[i], xy[i + 1]; k = len(segs); segs.append((nm, a, b))
            for gx in range(min(a[0], b[0]) // CS, max(a[0], b[0]) // CS + 1):
                for gy in range(min(a[1], b[1]) // CS, max(a[1], b[1]) // CS + 1): G.setdefault((gx, gy), []).append(k)
    def near(x, y, want=None, maxd=70):
        best = None; bd = maxd * maxd
        for gx in range(x // CS - 1, x // CS + 2):
            for gy in range(y // CS - 1, y // CS + 2):
                for k in G.get((gx, gy), ()):
                    nm, a, b = segs[k]
                    if want and nm != want: continue
                    dx, dy = b[0] - a[0], b[1] - a[1]; L2 = dx * dx + dy * dy or 1; t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / L2))
                    d = (a[0] + t * dx - x) ** 2 + (a[1] + t * dy - y) ** 2
                    if d < bd: bd = d; best = (nm, a, b, t)
        return best
    # principal direction per street for a consistent "along" coordinate
    pts = {}
    for nm, a, b in segs: pts.setdefault(nm, []).extend([a, b])
    axis = {}
    for nm, P in pts.items():
        mx = sum(p[0] for p in P) / len(P); my = sum(p[1] for p in P) / len(P)
        sxx = sum((p[0] - mx) ** 2 for p in P); syy = sum((p[1] - my) ** 2 for p in P); sxy = sum((p[0] - mx) * (p[1] - my) for p in P)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy); axis[nm] = (math.cos(ang), math.sin(ang))
    def place(x, y, want=None):
        r = near(x, y, want, 90 if want else 70)
        if not r: return None
        nm, a, b, t = r; ux, uy = axis[nm]; dx, dy = b[0] - a[0], b[1] - a[1]
        if dx * ux + dy * uy < 0: dx, dy = -dx, -dy
        side = 1 if dx * (y - a[1]) - dy * (x - a[0]) > 0 else -1
        return nm, x * ux + y * uy, side
    numre = re.compile(r'^(\d+)')
    real = []; unnum = []
    for x, y, st, hn, bi, ar in bc:
        if hn:
            pl = place(x, y, st or None) or place(x, y)
            street = st or (pl[0] if pl else '')
            if not street: continue
            real.append((x, y, street, hn, pl))
        elif bi >= 0 and ar >= 45: unnum.append((x, y))
    by = {}
    for x, y, street, hn, pl in real:
        m = numre.match(hn)
        if m and pl and pl[0] == street: by.setdefault((street, pl[2]), []).append((pl[1], int(m.group(1))))
    for k in by: by[k].sort()
    import statistics
    spacing = {}
    for k, L in by.items():
        v = [(L[i + 1][0] - L[i][0]) / abs(L[i + 1][1] - L[i][1]) for i in range(len(L) - 1) if L[i + 1][1] != L[i][1] and 0 < L[i + 1][0] - L[i][0] < 400]
        if v: spacing[k] = max(4, min(60, statistics.median(v)))
    RG = {}
    for x, y, *_ in real: RG.setdefault((x // 30, y // 30), []).append((x, y))
    def near_real(x, y, d=22):
        for gx in range(x // 30 - 1, x // 30 + 2):
            for gy in range(y // 30 - 1, y // 30 + 2):
                for a, b in RG.get((gx, gy), ()):
                    if (a - x) ** 2 + (b - y) ** 2 < d * d: return True
        return False
    est = []; skipped_yard = 0; FAIL = {}
    seen = {(x, y) for x, y, *_ in real}
    for x, y in unnum:
        if (x, y) in seen: continue
        if near_real(x, y): skipped_yard += 1; continue
        pl = place(x, y)
        if not pl: FAIL['noroad'] = FAIL.get('noroad', 0) + 1; continue
        nm, al, side = pl; L = by.get((nm, side)); flip = 0
        if not L and by.get((nm, -side)): L = by[(nm, -side)]; flip = 1
        if not L: FAIL['nonum_on_street'] = FAIL.get('nonum_on_street', 0) + 1; continue
        lo = hi = None
        for a, n in L:
            if a <= al: lo = (a, n)
            elif hi is None: hi = (a, n)
        n = None
        if lo and hi and hi[0] - lo[0] <= 700 and lo[1] != hi[1]:
            f = (al - lo[0]) / (hi[0] - lo[0]); n = lo[1] + f * (hi[1] - lo[1]); par = lo[1] % 2 if lo[1] % 2 == hi[1] % 2 else None
        else:
            sp = spacing.get((nm, -side if flip else side))
            ref = lo if lo and (not hi or al - lo[0] <= hi[0] - al) else hi
            if not sp or not ref or abs(al - ref[0]) > 250: FAIL['far'] = FAIL.get('far', 0) + 1; continue
            grow = 1
            if len(L) >= 2: grow = 1 if L[-1][1] >= L[0][1] else -1
            n = ref[1] + grow * (al - ref[0]) / sp; par = ref[1] % 2
        n = round(n)
        if par is not None and flip: par = 1 - par
        if par is not None and n % 2 != par: n += 1
        if n <= 0: continue
        est.append((x, y, nm, str(n)))
    # drop estimates that repeat a real number of that street, and keep one building per estimated number
    realset = {(r[2], r[3].lower()) for r in real}; best = {}
    for x, y, nm, hn in est:
        if (nm, hn) in realset: continue
        k = (nm, hn)
        if k not in best: best[k] = (x, y, nm, hn)
    est = list(best.values())
    streets = sorted({r[2] for r in real} | {e[2] for e in est}); si = {s: i for i, s in enumerate(streets)}
    A = []
    for x, y, street, hn, pl in real: A += [x, y, si[street], hn, 0]
    for x, y, nm, hn in est: A += [x, y, si[nm], hn, 1]
    print('addresses real', len(real), 'estimated', len(est), 'unnumbered main buildings', len(unnum), 'yard buildings of a numbered house', skipped_yard, 'streets', len(streets), FAIL)
    return {'s': streets, 'a': A, 'f': 5}
