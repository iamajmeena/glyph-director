"""The real places of the Documentary style: satellite ground (NASA Blue Marble, public domain), borders (Natural Earth, public domain) and the houses, streets and water of a town (OpenStreetMap, ODbL:
name "OpenStreetMap contributors" in the credits). Everything is fetched once and kept in ~/.glyph-maps. Only coordinates and names of places leave the computer."""
import json, math, os, urllib.parse, urllib.request
from functools import lru_cache
from pathlib import Path

HOME = Path(os.environ.get('GLYPH_MAPS') or Path.home() / '.glyph-maps')
EARTH = 'https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/august/world.topo.bathy.200408.3x21600x21600.%s.jpg'
BORDERS = 'https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries.geojson'
TOWN = 'https://overpass-api.de/api/interpreter'
CREDIT = 'Map: NASA Blue Marble, Natural Earth, (c) OpenStreetMap contributors'


def _open(url, data=None, wait=180):
    import ssl
    try: import certifi; trust = ssl.create_default_context(cafile=certifi.where())
    except ImportError: trust = ssl.create_default_context()
    return urllib.request.urlopen(urllib.request.Request(url, data, {'User-Agent': 'map-lookup/1.0'}), timeout=wait, context=trust)


def _keep(name, url, data=None):
    file = HOME / name
    if not file.exists():
        HOME.mkdir(parents=True, exist_ok=True); part = file.with_suffix('.part')
        with _open(url, data) as came, open(part, 'wb') as out:
            while piece := came.read(1 << 20): out.write(piece)
        part.replace(file)
    return file


def ground(west, east, south, north, per=160):
    """A satellite picture of that part of the earth, `per` pixels to a degree. The big sheets (90 degrees each) are fetched when they are needed."""
    from PIL import Image
    file = HOME / f'ground_{west}_{east}_{south}_{north}_{per}.jpg'
    if file.exists(): return str(file)
    Image.MAX_IMAGE_PIXELS = None; full = Image.new('RGB', (round((east - west) * per), round((north - south) * per)))
    for column in range(4):
        for row in range(2):
            w, n = -180 + 90 * column, 90 - 90 * row; a, b, c, d = max(west, w), min(east, w + 90), max(south, n - 90), min(north, n)
            if a >= b or c >= d: continue
            sheet = Image.open(_keep(f'earth_{"ABCD"[column]}{row + 1}.jpg', EARTH % f'{"ABCD"[column]}{row + 1}'))
            cut = sheet.crop([round(v * 240) for v in (a - w, n - d, b - w, n - c)]).resize((round((b - a) * per), round((d - c) * per)), Image.LANCZOS); full.paste(cut, (round((a - west) * per), round((north - d) * per)))
    full.save(file, quality=92); return str(file)


def country(name):
    """The outlines of a country: [[(lon, lat), ...], ...], largest first."""
    file = HOME / f'land_{name.lower().replace(" ", "_")}.json'
    if not file.exists():
        for one in json.loads(_keep('countries.json', BORDERS).read_text(encoding='utf-8'))['features']:
            if name.lower() in {str(one['properties'].get(k, '')).lower() for k in ('ADMIN', 'NAME', 'NAME_LONG', 'ISO_A3', 'ADM0_A3')}: shape = one['geometry']; break
        else: raise ValueError(f'No country called {name}')
        many = shape['coordinates'] if shape['type'] == 'MultiPolygon' else [shape['coordinates']]
        file.write_text(json.dumps(sorted(([[round(x, 4), round(y, 4)] for x, y in p[0]] for p in many), key=len, reverse=True)), encoding='utf-8')
    return json.loads(file.read_text(encoding='utf-8'))


def _rings(parts):
    """Pieces of an outline joined to closed rings."""
    left = [list(map(tuple, p)) for p in parts if len(p) > 1]; done = []
    while left:
        ring = left.pop()
        while ring[0] != ring[-1]:
            for i, p in enumerate(left):
                if p[0] == ring[-1]: ring += p[1:]; left.pop(i); break
                if p[-1] == ring[-1]: ring += p[-2::-1]; left.pop(i); break
            else: break
        done.append(ring)
    return done


def town(lat, lon, about=750, name=None):
    """{'houses': [(rings in metres round the middle, height, name)], 'streets': [(line, width)], 'water': [ring]}. y grows to the north."""
    file = HOME / f'town_{lat:.4f}_{lon:.4f}_{about}.json'
    if not file.exists():
        k = 111320; dy, dx = about / k, about * 1.35 / (k * math.cos(math.radians(lat))); near, far = f'({lat - dy},{lon - dx},{lat + dy},{lon + dx})', f'({lat - 2 * dy},{lon - 2 * dx},{lat + 2 * dy},{lon + 2 * dx})'
        ask = f'[out:json][timeout:120];(way["building"]{near};relation["building"]{near};way["highway"~"primary|secondary|tertiary|residential|pedestrian|unclassified"]{far};way["natural"="water"]{far};relation["natural"="water"]{far};);out geom;'
        with _open(TOWN, urllib.parse.urlencode({'data': ask}).encode()) as came: file.parent.mkdir(parents=True, exist_ok=True); file.write_text(json.dumps(tidy(json.load(came)['elements'], lat, lon)), encoding='utf-8')
    return json.loads(file.read_text(encoding='utf-8'))


def tidy(elements, lat, lon):
    k = 111320; c = math.cos(math.radians(lat)); flat = lambda line: [(round((p['lon'] - lon) * k * c, 1), round((p['lat'] - lat) * k, 1)) for p in line]; out = {'houses': [], 'streets': [], 'water': []}
    for e in elements:
        tags = e.get('tags', {}); rings = [flat(e['geometry'])] if e.get('geometry') else [r for role in ('outer', 'inner') for r in _rings([flat(m['geometry']) for m in e.get('members', []) if m.get('role') == role and m.get('geometry')])]
        if not rings: continue
        if 'building' in tags:
            try: high = float(str(tags.get('height') or 3.3 * float(tags.get('building:levels') or 0) or 0).split()[0])
            except ValueError: high = 0
            out['houses'].append((rings, high or 17 + (e['id'] % 7) * 1.1, tags.get('name', '')))
        elif 'highway' in tags: out['streets'].append((rings[0], {'primary': 9, 'secondary': 7, 'tertiary': 5}.get(tags['highway'], 3)))
        else: out['water'] += [r for r in rings if len(r) > 3]
    return out
