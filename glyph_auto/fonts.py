"""Real font measurement (HarfBuzz shaping) so text is sized by its true width, not a character count."""
import functools, json, os, pathlib, re

DEVANAGARI = re.compile(r'[\u0900-\u097f]')
# Fonts the owner's presets use, by the names Fusion's Font/Style controls carry.
KNOWN = {
    ('inter','bold'):'Inter-Bold.otf', ('inter','black'):'Inter-Black.otf', ('inter','extrabold'):'Inter-ExtraBold.otf',
    ('inter','regular'):'Inter-Regular.otf', ('inter','semibold'):'Inter-SemiBold.otf',
    ('montserrat','bold'):'Montserrat-Bold.otf', ('montserrat','black'):'Montserrat-Black.otf',
    ('montserrat','extrabold'):'Montserrat-ExtraBold.otf', ('montserrat','regular'):'Montserrat-Regular.otf',
    ('montserrat','semibold'):'Montserrat-SemiBold.otf',
    ('nirmala ui','regular'):'Nirmala.ttf', ('nirmala ui','bold'):'NirmalaB.ttf',
}
HINDI_FALLBACK = ('Nirmala UI', 'Bold')


def font_dirs():
    dirs = []
    if os.name == 'nt':
        dirs.append(pathlib.Path(os.environ.get('WINDIR', 'C:/Windows')) / 'Fonts')
        dirs.append(pathlib.Path(os.environ.get('LOCALAPPDATA', '')) / 'Microsoft/Windows/Fonts')
    else:
        dirs += [pathlib.Path('/Library/Fonts'), pathlib.Path.home() / 'Library/Fonts', pathlib.Path('/System/Library/Fonts')]
    return [d for d in dirs if d.is_dir()]


@functools.lru_cache(maxsize=None)
def _index():
    """family|style -> file, read from each font's own name table (only when a font is not in KNOWN)."""
    from fontTools.ttLib import TTFont
    from .runtime import DATA
    cache = DATA / 'font-index.json'
    files = sorted(str(p) for d in font_dirs() for p in d.iterdir() if p.suffix.lower() in ('.ttf', '.otf'))
    if cache.exists():
        try:
            data = json.loads(cache.read_text(encoding='utf-8'))
            if data.get('files') == len(files):
                return data['map']
        except (OSError, ValueError):
            pass
    mapping = {}
    for path in files:
        try:
            with TTFont(path, lazy=True, fontNumber=0) as font:
                names = font['name']
                family = names.getDebugName(16) or names.getDebugName(1)
                style = names.getDebugName(17) or names.getDebugName(2)
        except Exception:
            continue
        if family and style:
            mapping.setdefault(f'{family.lower()}|{style.lower()}', path)
    try:
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps({'files': len(files), 'map': mapping}), encoding='utf-8')
    except OSError:
        pass
    return mapping


@functools.lru_cache(maxsize=None)
def find_font(family, style):
    key = (family.lower(), style.lower().replace(' ', ''))
    if key in KNOWN:
        for d in font_dirs():
            if (d / KNOWN[key]).is_file():
                return str(d / KNOWN[key])
    found = _index().get(f'{family.lower()}|{style.lower()}')
    if found:
        return found
    raise FileNotFoundError(f'Font not installed: {family} {style}')


@functools.lru_cache(maxsize=None)
def _hb_font(path):
    import uharfbuzz as hb
    face = hb.Face(hb.Blob.from_file_path(path))
    font = hb.Font(face)
    ext = font.get_font_extents('ltr')
    return font, face.upem, ext.ascender / face.upem, -ext.descender / face.upem


@functools.lru_cache(maxsize=None)
def font_has_devanagari(family, style):
    try:
        font = _hb_font(find_font(family, style))[0]
    except FileNotFoundError:
        return False
    return bool(font.get_nominal_glyph(0x0915))


def installed_families():
    """{family: [styles]} of installed fonts, for the global font picker."""
    out = {}
    for key in _index():
        family, style = key.split('|', 1)
        out.setdefault(family, set()).add(style)
    for family, style in KNOWN:
        try:
            find_font(family, style)
            out.setdefault(family, set()).add(style)
        except FileNotFoundError:
            pass
    return {f: sorted(s) for f, s in sorted(out.items())}


@functools.lru_cache(maxsize=4096)
def measure(text, family, style):
    """Shaped advance width and ink box of one line, in em. Hindi uses the Hindi fallback the presets use."""
    import uharfbuzz as hb
    if DEVANAGARI.search(text):
        try:
            path = find_font(family, style)
            font, upem, asc, desc = _hb_font(path)
            if not font.get_nominal_glyph(0x0915):
                raise FileNotFoundError
        except FileNotFoundError:
            path = find_font(*HINDI_FALLBACK)
    else:
        path = find_font(family, style)
    font, upem, asc, desc = _hb_font(path)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf, {})
    x = 0
    ink = [None, None, None, None]  # x0, x1, y0, y1
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        e = font.get_glyph_extents(info.codepoint)
        if e and e.width:
            gx0 = x + pos.x_offset + e.x_bearing
            gx1 = gx0 + e.width
            gy1 = pos.y_offset + e.y_bearing
            gy0 = gy1 + e.height
            ink = [gx0 if ink[0] is None else min(ink[0], gx0), gx1 if ink[1] is None else max(ink[1], gx1),
                   gy0 if ink[2] is None else min(ink[2], gy0), gy1 if ink[3] is None else max(ink[3], gy1)]
        x += pos.x_advance
    if ink[0] is None:
        ink = [0, x, 0, 0]
    return {'advance': x / upem, 'ink_x0': ink[0] / upem, 'ink_x1': ink[1] / upem,
            'ink_y0': ink[2] / upem, 'ink_y1': ink[3] / upem, 'ascender': asc, 'descender': desc, 'font_file': path}
