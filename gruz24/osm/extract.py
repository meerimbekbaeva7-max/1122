"""OSM (.osm or .osm.pbf) -> compact map data for the GRUZ24 prototype.
Clips to central Bishkek, projects to local metres (x east, y south), quantises to 1 m and writes map.json:
{bbox, roads:[[cls,name,flat xy...]], bld:[[h, flat xy...]], water:[[kind, flat xy...]], green:[[flat xy...]], graph:{n:[x,y...], e:[a,b,len...]}}
usage: python3 -I extract.py <file.osm|file.osm.pbf> <out.json>"""
import sys, json, math
import osmium

S, W, N, E = 42.835, 74.53, 42.905, 74.665          # central Bishkek
LAT0 = (S + N) / 2; KX = 111320 * math.cos(math.radians(LAT0)); KY = 110540
proj = lambda lon, lat: (round((lon - W) * KX), round((N - lat) * KY))
inside = lambda lon, lat: S - .01 < lat < N + .01 and W - .01 < lon < E + .01
ROAD = {'motorway': 1, 'trunk': 1, 'primary': 1, 'trunk_link': 2, 'primary_link': 2, 'secondary': 2, 'secondary_link': 3, 'tertiary': 3, 'tertiary_link': 3,
        'unclassified': 4, 'residential': 4, 'living_street': 5, 'service': 5}
GREEN = {('leisure', 'park'), ('leisure', 'garden'), ('leisure', 'stadium'), ('landuse', 'grass'), ('landuse', 'forest'), ('landuse', 'recreation_ground'),
         ('landuse', 'cemetery'), ('landuse', 'meadow'), ('natural', 'wood'), ('natural', 'scrub')}

def simplify(pts, tol=1.5):
    if len(pts) < 3: return pts
    if pts[0] == pts[-1] and len(pts) > 4:
        m = max(range(len(pts)), key=lambda i: (pts[i][0] - pts[0][0]) ** 2 + (pts[i][1] - pts[0][1]) ** 2)
        return simplify(pts[:m + 1], tol)[:-1] + simplify(pts[m:], tol)
    if pts[0] == pts[-1]: return pts
    def rdp(a, b):
        (x1, y1), (x2, y2) = pts[a], pts[b]; dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1; best, bi = 0, -1
        for i in range(a + 1, b):
            d = abs(dy * pts[i][0] - dx * pts[i][1] + x2 * y1 - y2 * x1) / L
            if d > best: best, bi = d, i
        return rdp(a, bi)[:-1] + rdp(bi, b) if best > tol else [pts[a], pts[b]]
    return rdp(0, len(pts) - 1)

class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.roads = []; s.bld = []; s.water = []; s.green = []
    def way(s, w):
        t = w.tags
        try: pts = [(n.lon, n.lat) for n in w.nodes]
        except osmium.InvalidLocationError: return
        if not pts or not any(inside(*p) for p in pts): return
        hw = t.get('highway');
        if hw in ROAD:
            nodes = [n.ref for n in w.nodes]; s.roads.append((ROAD[hw], t.get('name:ru') or t.get('name') or '', [proj(*p) for p in pts], nodes)); return
        if 'building' in t:
            lv = t.get('building:levels', ''); h = int(float(lv)) if lv.replace('.', '', 1).isdigit() else (2 if t.get('building') in ('house', 'detached', 'garage', 'shed') else 4)
            s.bld.append((min(h, 30), simplify([proj(*p) for p in pts], 1.0))); return
        ww = t.get('waterway')
        if ww in ('river', 'canal', 'stream') or t.get('natural') == 'water':
            s.water.append(('line' if ww else 'area', t.get('name:ru') or t.get('name') or '', simplify([proj(*p) for p in pts], 2))); return
        if any((k, t.get(k)) in GREEN for k in ('leisure', 'landuse', 'natural')):
            s.green.append(simplify([proj(*p) for p in pts], 2))

h = H(); h.apply_file(sys.argv[1], locations=True)
# road graph: nodes shared between ways become junctions
cnt = {}
for c, nm, xy, refs in h.roads:
    for r in refs: cnt[r] = cnt.get(r, 0) + 1
idx = {}; NX = []; EG = []
def nid(ref, p):
    if ref not in idx: idx[ref] = len(NX) // 2; NX.extend(p)
    return idx[ref]
for c, nm, xy, refs in h.roads:
    if c > 4: continue
    a = 0; L = 0
    for i in range(1, len(refs)):
        L += math.hypot(xy[i][0] - xy[i - 1][0], xy[i][1] - xy[i - 1][1])
        if cnt[refs[i]] > 1 or i == len(refs) - 1:
            EG.extend([nid(refs[a], xy[a]), nid(refs[i], xy[i]), round(L * (1 if c <= 2 else 1.15 if c == 3 else 1.35))]); a = i; L = 0
flat = lambda pts: [v for p in pts for v in p]
out = {'bbox': [S, W, N, E], 'size': list(proj(E, S)),
       'roads': [[c, nm] + flat(simplify(xy, 1.0)) for c, nm, xy, refs in h.roads],
       'bld': [[hh] + flat(pts) for hh, pts in h.bld if len(pts) >= 3],
       'water': [[k, nm] + flat(pts) for k, nm, pts in h.water],
       'green': [flat(pts) for pts in h.green if len(pts) >= 3],
       'graph': {'n': NX, 'e': EG}}
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'), ensure_ascii=False)
print('roads', len(out['roads']), 'buildings', len(out['bld']), 'water', len(out['water']), 'green', len(out['green']), 'graph nodes', len(NX) // 2, 'edges', len(EG) // 3)
