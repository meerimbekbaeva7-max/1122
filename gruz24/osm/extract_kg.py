"""Whole-Kyrgyzstan map data for GRUZ24 from an .osm.pbf.
One projection for the country (metres, x east, y south from the NW corner).
Levels: country (oblast borders, trunk..tertiary roads, places, lakes, rivers), cities (all streets in oblast centres),
Bishkek (streets + buildings). Road graph covers every exported road.
usage: python3 -I extract_kg.py kyrgyzstan.osm.pbf out.json"""
import sys, json, math
import osmium

W, N, E, S = 69.2, 43.3, 80.35, 39.1
LAT0 = 41.3; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
proj = lambda lon, lat: (round((lon - W) * KX), round((N - lat) * KY))
CITIES = {'Бишкек': (42.80, 74.45, 42.96, 74.75), 'Ош': (40.48, 72.74, 40.58, 72.86), 'Джалал-Абад': (40.89, 72.95, 40.97, 73.06),
          'Каракол': (42.46, 78.35, 42.52, 78.43), 'Нарын': (41.40, 75.92, 41.45, 76.07), 'Талас': (42.50, 72.18, 42.55, 72.28),
          'Баткен': (40.04, 70.78, 40.08, 70.87), 'Токмок': (42.81, 75.26, 42.87, 75.33), 'Балыкчы': (42.44, 76.13, 42.48, 76.23),
          'Кара-Балта': (42.79, 73.82, 42.84, 73.88), 'Чолпон-Ата': (42.63, 77.05, 42.67, 77.12), 'Узген': (40.75, 73.28, 40.79, 73.33), 'Кызыл-Кия': (40.24, 72.08, 40.28, 72.15)}
BISH = CITIES['Бишкек']
BCORE = (42.80, 74.45, 42.96, 74.75)   # whole Bishkek: buildings + addresses
KG_OBL = {'Баткенская область','Ошская область','Таласская область','Джалал-Абадская область','Иссык-Кульская область','Чуйская область','Нарынская область','город Бишкек','Ош'}
inbox = lambda b, lon, lat: b[0] < lat < b[2] and b[1] < lon < b[3]
city_of = lambda lon, lat: next((k for k, b in CITIES.items() if inbox(b, lon, lat)), None)
ROAD = {'motorway': 1, 'trunk': 1, 'trunk_link': 2, 'primary': 1, 'primary_link': 2, 'secondary': 2, 'secondary_link': 3, 'tertiary': 3, 'tertiary_link': 3,
        'unclassified': 4, 'residential': 4, 'living_street': 5, 'service': 5}
GREEN = {('leisure', 'park'), ('leisure', 'garden'), ('leisure', 'stadium'), ('landuse', 'grass'), ('landuse', 'forest'), ('landuse', 'recreation_ground'),
         ('landuse', 'cemetery'), ('natural', 'wood')}

def simplify(pts, tol):
    if len(pts) < 3: return pts
    if pts[0] == pts[-1]:
        if len(pts) <= 4: return pts
        m = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        return simplify(pts[:m + 1], tol)[:-1] + simplify(pts[m:], tol)
    out = [pts[0]]; stack = [(0, len(pts) - 1)]; keep = {0, len(pts) - 1}
    while stack:
        a, b = stack.pop(); (x1, y1), (x2, y2) = pts[a], pts[b]; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; best, bi = 0, -1
        for i in range(a + 1, b):
            d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / L
            if d > best: best, bi = d, i
        if best > tol: keep.add(bi); stack += [(a, bi), (bi, b)]
    return [pts[i] for i in sorted(keep)]
name = lambda t: t.get('name:ru') or t.get('name') or ''

class Rel(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.m = {}
    def relation(s, r):
        t = r.tags
        if t.get('boundary') == 'administrative' and t.get('admin_level') == '4' and name(t) in KG_OBL:
            s.m[name(t)] = [m.ref for m in r.members if m.type == 'w' and m.role in ('outer', '')]
REL = Rel(); REL.apply_file(sys.argv[1]); MEMBER = {w: k for k, ws in REL.m.items() for w in ws}
GEOM = {}
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.roads = []; s.bld = []; s.water = []; s.green = []; s.obl = []; s.places = []; s.addr = []; s.bc = []
    def node(s, n):
        if 'addr:housenumber' in n.tags and inbox(BCORE, n.location.lon, n.location.lat):
            s.bc.append((*proj(n.location.lon, n.location.lat), n.tags.get('addr:street') or '', n.tags.get('addr:housenumber'), -1, 0))
        p = n.tags.get('place')
        if p in ('city', 'town', 'village') and n.tags.get('name'):
            pop = n.tags.get('population', '0').replace(' ', ''); s.places.append(({'city': 1, 'town': 2, 'village': 3}[p], name(n.tags), *proj(n.location.lon, n.location.lat), int(pop) if pop.isdigit() else 0))
    def way(s, w):
        if w.id in MEMBER:
            try: GEOM[w.id] = [proj(n.lon, n.lat) for n in w.nodes]
            except osmium.InvalidLocationError: pass
        t = w.tags; hw = t.get('highway'); ww = t.get('waterway')
        if hw not in ROAD and 'building' not in t and ww not in ('river', 'canal') and not any((k, t.get(k)) in GREEN for k in ('leisure', 'landuse', 'natural')): return
        try: ll = [(n.lon, n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if len(ll) < 2: return
        c = city_of(*ll[len(ll) // 2])
        if hw in ROAD:
            cl = ROAD[hw]
            if cl >= 4 and not c: return
            if cl == 5 and c != 'Бишкек': return
            xy = [proj(*p) for p in ll]; tol = 1.0 if c else 40.0
            s.roads.append((cl, name(t), xy, [n.ref for n in w.nodes], tol)); return
        if 'building' in t:
            if not inbox(BCORE, *ll[len(ll) // 2]): return
            lv = t.get('building:levels', ''); h = int(float(lv)) if lv.replace('.', '', 1).isdigit() else (2 if t.get('building') in ('house', 'detached', 'garage', 'shed') else 4)
            pts = simplify([proj(*p) for p in ll], 1.0); s.bld.append((min(h, 30), pts))
            hn, st = t.get('addr:housenumber'), t.get('addr:street') or t.get('addr:place')
            cx = sum(p[0] for p in pts[:-1]) / max(1, len(pts) - 1); cy = sum(p[1] for p in pts[:-1]) / max(1, len(pts) - 1)
            ar = abs(sum(pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1] for i in range(len(pts) - 1))) / 2
            s.bc.append((round(cx), round(cy), st or '', hn or '', len(s.bld) - 1, ar))
            return
        if ww in ('river', 'canal'):
            if ww == 'canal' and not c: return
            
            if not c and not name(t) and len(ll) < 40: return
            s.water.append(('line', name(t), simplify([proj(*p) for p in ll], 2 if c else 100))); return
        if c: s.green.append(simplify([proj(*p) for p in ll], 2))
    def area(s, a):
        t = a.tags
        lake = t.get('natural') == 'water' or t.get('landuse') == 'reservoir'
        obl = t.get('boundary') == 'administrative' and t.get('admin_level') == '4'
        if not (lake or obl): return
        for ring in a.outer_rings():
            try: pts = [proj(n.lon, n.lat) for n in ring]
            except osmium.InvalidLocationError: continue
            if lake:
                xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; size = (max(xs) - min(xs)) * (max(ys) - min(ys))
                c = city_of(ring[0].lon, ring[0].lat)
                if size < (2e4 if c else 4e6): continue
                s.water.append(('area', name(t), simplify(pts, 2 if c else 80)))
            elif name(t) in KG_OBL:
                s.obl.append((name(t), simplify(pts, 300)))

h = H(); h.apply_file(sys.argv[1], locations=True)
# oblasts whose relation could not be assembled (border clipped by the extract): chain member ways, close the gap
have = {o[0] for o in h.obl}
for nm, ws in REL.m.items():
    if nm in have: continue
    segs = [GEOM[w] for w in ws if w in GEOM]
    if not segs: continue
    ring = segs.pop(0)
    while segs:
        e = ring[-1]; best = min(range(len(segs)), key=lambda i: min(math.dist(e, segs[i][0]), math.dist(e, segs[i][-1])))
        sg = segs.pop(best); ring += sg if math.dist(e, sg[0]) <= math.dist(e, sg[-1]) else sg[::-1]
    ring.append(ring[0]); h.obl.append((nm, simplify(ring, 300))); print('assembled', nm, len(ring))
cnt = {}
for c, nm, xy, refs, tol in h.roads:
    for r in refs: cnt[r] = cnt.get(r, 0) + 1
idx = {}; NX = []; EG = []
def nid(ref, p):
    if ref not in idx: idx[ref] = len(NX) // 2; NX.extend(p)
    return idx[ref]
for c, nm, xy, refs, tol in h.roads:
    if c > 4: continue
    a = 0; L = 0
    for i in range(1, len(refs)):
        L += math.hypot(xy[i][0] - xy[i - 1][0], xy[i][1] - xy[i - 1][1])
        if cnt[refs[i]] > 1 or i == len(refs) - 1:
            EG.extend([nid(refs[a], xy[a]), nid(refs[i], xy[i]), round(L * (1 if c <= 2 else 1.15 if c == 3 else 1.35)), round(L)]); a = i; L = 0
flat = lambda pts: [v for p in pts for v in p]
cities = {k: [*proj(b[1], b[2]), *proj(b[3], b[0])] for k, b in CITIES.items()}
out = {'bbox': [S, W, N, E], 'lat0': LAT0, 'size': list(proj(E, S)), 'cities': cities,
       'roads': [[c, nm] + flat(simplify(xy, tol)) for c, nm, xy, refs, tol in h.roads],
       'water': [[k, nm] + flat(pts) for k, nm, pts in h.water],
       'green': [flat(pts) for pts in h.green if len(pts) >= 3],
       'obl': [[nm] + flat(pts) for nm, pts in h.obl if len(pts) >= 3],
       'places': [list(p) for p in h.places],
       'graph': {'n': NX, 'e': EG}}
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
def delta(pts):
    out = [pts[0][0], pts[0][1]]
    for i in range(1, len(pts)): out += [pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]]
    return out
json.dump([[hh] + delta(pts) for hh, pts in h.bld if len(pts) >= 3], open(sys.argv[2].replace('.json', '_bld.json'), 'w'), separators=(',', ':'))
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import addr_fill
AD = addr_fill.build(h.bc, h.roads, BCORE, proj)
json.dump(AD, open(sys.argv[2].replace('.json', '_addr.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
print({k: len(v) for k, v in out.items() if isinstance(v, list)}, 'graph nodes', len(NX) // 2, 'edges', len(EG) // 4, 'obl names', sorted(set(o[0] for o in out['obl'])))
