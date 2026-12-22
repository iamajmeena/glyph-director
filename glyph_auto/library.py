"""The owner's Glyph Motions presets as Auto styles: catalog (read from code) + calibration (measured renders)."""
import functools, json, re
from .scene_comp import library_dir

SAMPLE = 'Glyph Motions'


@functools.lru_cache(maxsize=None)
def runtime_blocks():
    path=library_dir()/'runtime-qa-blocks.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


@functools.lru_cache(maxsize=None)
def catalog():
    return json.loads((library_dir() / 'catalog.json').read_text(encoding='utf-8'))['presets']


@functools.lru_cache(maxsize=None)
def calibration():
    path = library_dir() / 'calibration.json'
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}


def flow_inputs(preset_id):
    """The GlyphFlow1 input values an owner Flow preset sets (its whole look)."""
    text = (library_dir() / f'presets/{preset_id}.setting').read_text(encoding='utf-8-sig')
    m = re.search(r'GlyphFlow1 = Fuse\.GlyphFlow \{\s*Inputs = \{(.*?)\n\t*\},\s*ViewInfo', text, re.S)
    out = {}
    for k, v in re.findall(r'(\w+) = Input \{ Value = ([^}]*?) \}', m.group(1) if m else ''):
        v = v.strip().rstrip(',')
        if v.startswith('"'):
            out[k] = v.strip('"')
        else:
            try:
                out[k] = float(v)
            except ValueError:
                pass
    return out


def style(preset_id):
    variant_path=library_dir()/'owner-variants.json'
    variants=json.loads(variant_path.read_text(encoding='utf-8')) if variant_path.exists() else {}
    if preset_id in variants:
        v=variants[preset_id];base=style(v['base'])
        return {**base,**v,'id':preset_id,'measured':calibration().get(preset_id,base.get('measured'))}
    entry = next(e for e in catalog() if e['id'] == preset_id)
    knob = entry['size_knobs'][0] if entry['size_knobs'] else None
    font, font_style = (knob or {}).get('font'), (knob or {}).get('style')
    if entry['timing'] == 'flow':
        values = flow_inputs(preset_id)
        knob = {'node': 'GlyphFlow1', 'input': 'Size', 'value': values.get('Size', 0.08)}
        font, font_style = values.get('Font', 'Open Sans'), values.get('Style', 'Regular')
    if preset_id=='GlyphSaas_SaaSTextPresets_SaaSTextPreset_05':
        knob={'node':'Text1','input':'Size','value':.08};font,font_style='Poppins','SemiBold'
    return {**entry, 'size_knob': knob, 'font': font or 'Montserrat', 'font_style': font_style or 'Bold',
            'measured': calibration().get(preset_id)}


def available(require_hindi=False):
    """Styles proven by a calibration render (text visible, measured, settles)."""
    out = []
    entries=list(catalog())
    path=library_dir()/'owner-variants.json'
    if path.exists():entries += [style(sid) for sid in json.loads(path.read_text(encoding='utf-8'))]
    for e in entries:
        if e['excluded'] or e['kind'] != 'word' or not e['size_knobs'] and e['timing'] != 'flow' and e['id']!='GlyphSaas_SaaSTextPresets_SaaSTextPreset_05':
            continue
        m = style(e['id']).get('measured')
        if not m or not m.get('ok'):
            continue
        if require_hindi and not (e['hindi_safe'] and m.get('hindi_ok', True)):
            continue
        out.append(style(e['id']))
    return out
