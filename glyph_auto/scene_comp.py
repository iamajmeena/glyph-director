"""One Fusion composition per speech scene, built from REAL Glyph Motions presets.

Each element (a word or a short phrase) is a renamed copy of an owner preset group:
  preset group (text + vector size set in its own controls)
  -> TimeStretcher (starts the preset's own animation when the word is spoken)
  -> Transform (translation only: puts the word at its measured place)
  -> Merge into the scene.
Nothing is rasterised and scaled up; size always goes through the preset's own size control.
"""
import json, pathlib, re
from .captions import CaptionError
from .glyph_presets import brace_end, set_input

ROOT = pathlib.Path(__file__).resolve().parents[1]


def library_dir():
    from .runtime import ROOT as R
    return R / 'assets/glyph-library'


def lua_string(value):
    return '"' + ''.join('\\' + str(b).zfill(3) for b in str(value).encode('utf-8')) + '"'


def _root_tools(text):
    """The body of the .setting's top-level Tools table."""
    m = re.search(r'Tools = ordered\(\) \{', text)
    if not m:
        raise CaptionError('Preset has no Tools table')
    a = text.find('{', m.start() + len('Tools = ordered()'))
    b = brace_end(text, a)
    return text[a + 1:b - 1]


def _entries(text, a, b):
    """Direct `name = Type {` entries of one Lua table span [a, b): (name position, name)."""
    out, i = [], a
    entry = re.compile(r'\s*(\w+) = ([\w.]+) \{')
    while i < b:
        m = entry.match(text, i)
        if not m or m.end() > b:
            nxt = text.find(',', i)
            if nxt < 0 or nxt >= b:
                break
            i = nxt + 1
            continue
        out.append((m.start(1), m.group(1)))
        i = brace_end(text, m.end() - 1)
        while i < b and text[i] in ', \t\r\n':
            i += 1
    return out


def _tool_defs(body):
    """Every tool definition: the root entries plus the entries of each nested Tools table (groups, macros).
    A published control or input may share a tool's name, so names are found by position, not by pattern."""
    defs = _entries(body, 0, len(body))
    for m in re.finditer(r'Tools = ordered\(\) \{', body):
        a = m.end() - 1
        defs += _entries(body, a + 1, brace_end(body, a) - 1)
    return defs


def _tool_names(body):
    return [name for _, name in _tool_defs(body)]


def rename(body, prefix):
    """Give every tool of one preset copy a unique prefix and rewrite all its references."""
    defs = _tool_defs(body)
    names = sorted({n for _, n in defs}, key=len, reverse=True)
    if not names:
        raise CaptionError('Preset copy defines no tools')
    for position, _ in sorted(defs, reverse=True):
        body = body[:position] + prefix + body[position:]
    pattern = '|'.join(re.escape(n) for n in names)
    body = re.sub(r'SourceOp = "(' + pattern + r')"', lambda m: f'SourceOp = "{prefix}{m.group(1)}"', body)
    # Expressions: Tool.Input / Tool:Method, never the input part of another tool (.Text after a dot)
    # and never a quoted preference key such as GetPrefs("Comp.FrameFormat.Rate") (Shine has a tool named Comp).
    body = re.sub(r'(?<![\w.])(?<!\\")(' + pattern + r')(?=[.:])', lambda m: prefix + m.group(1), body)
    return body


def _set_or_add(body, node, name, serialized):
    try:
        return set_input(body, node, name, serialized)
    except CaptionError as exc:
        if 'Refusing' in str(exc):
            raise
        return body


def element_tools(element, index, scene_len):
    """Renamed tool definitions for one element plus the name of its group's output tool."""
    style = element['style']
    text = (library_dir() / style['copy']).read_text(encoding='utf-8-sig')
    body = _root_tools(text)
    prefix = f'E{index:02d}_'
    root = style['root']
    slot = style['slots'][element.get('slot', 0)]
    # Text into the preset's own text control; a published/expression-driven slot is never disconnected.
    body = set_input(body, slot['node'], slot['input'], 'Value = ' + lua_string(element['text']))
    knob = style.get('size_knob')
    override = style.get('_font_override')
    if override:
        # Global font control: every text node of this preset copy gets the same family/style the
        # layout was measured with. Only the preset's own Font/Style inputs change, never its animation.
        nodes = {k['node'] for k in style.get('size_knobs', [])} | ({knob['node']} if knob else set())
        for node in sorted(nodes):
            # Presets whose Font is an expression (Hindi font or BaseFont) are steered through BaseFont,
            # so their own Devanagari switch keeps working; plain nodes get Font/Style directly.
            node_def = re.search(r'\b' + re.escape(node) + r' = [\w.]+ \{', body)
            span = body[node_def.end():brace_end(body, node_def.end() - 1)] if node_def else ''
            names = ('BaseFont', 'BaseStyle') if re.search(r'\bBaseFont = Input \{', span) else ('Font', 'Style')
            body = _set_or_add(body, node, names[0], 'Value = ' + lua_string(override[0]))
            body = _set_or_add(body, node, names[1], 'Value = ' + lua_string(override[1]))
    if knob:
        body = set_input(body, knob['node'], knob['input'], f'Value = {element["size"]:.6f}')
        if re.search(r'\b' + re.escape(knob['node']) + r' = TextPlus \{', body) and 'WrapLong' in body:
            # Our layout guarantees the fit, so the preset's own wrap/fit must not resize the text again.
            body = _set_or_add(body, knob['node'], 'WrapLong', 'Value = 2')
    if style['timing'] == 'flow':
        body = body.replace('Fuse.GlyphFlow {', 'Fuse.GlyphFlowAuto {')
        for name, val in (('AnimationStartFrame', 0), ('EnableOut', 0), ('AnimationEndFrame', -1)):
            body = _set_or_add(body, 'GlyphFlow1', name, f'Value = {val}')
        for name, val in element.get('flow_overrides', {}).items():
            body = _set_or_add(body, 'GlyphFlow1', name, f'Value = {val}')
    if style['timing'] == 'caption_style':
        from .caption_styles import extra_node_inputs, graph_inputs

        def write_inputs(body, node, inputs):
            for name, value in inputs.items():
                if isinstance(value, str):
                    serialized = lua_string(value)
                elif isinstance(value, list):
                    serialized = '{ ' + ', '.join(str(v) for v in value) + ' }'
                else:
                    serialized = str(value)
                body = _set_or_add(body, node, name, f'Value = {serialized}')
            return body
        body = write_inputs(body, slot['node'], graph_inputs(element, scene_len))
        for node, inputs in extra_node_inputs(element).items():
            body = write_inputs(body, node, inputs)
    visible = max(1, scene_len - element['start'])
    body=re.sub(r'(\b(?:EnableOut|AnimateOut)\s*=\s*Input\s*\{\s*Value\s*=\s*)[\d.]+',r'\g<1>0',body)
    # Duration-aware presets measure their own clip; give them the element's visible length.
    body = body.replace('comp.GlobalEnd', str(visible - 1)).replace('comp.GlobalStart', '0')
    if element.get('publish_text'):
        # Publish the actual driving text slot, even when the preset's displayed
        # Text+ is expression-linked to a follower/custom control.
        root_match=re.search(r'\b'+re.escape(root)+r' = (?:Group|Macro)Operator \{',body)
        if not root_match:raise CaptionError('Preset has no publishable root group')
        root_end=brace_end(body,root_match.end()-1)
        inputs=re.search(r'\bInputs = (?:ordered\(\) )?\{',body[root_match.end():root_end])
        if not inputs:raise CaptionError('Preset has no published input table')
        at=root_match.end()+inputs.end()
        exposed=(f' GMAEditableText = InstanceInput {{ SourceOp = "{slot["node"]}", '
                 f'Source = "{slot["input"]}", Name = "Motion text" }}, ')
        body=body[:at]+exposed+body[at:]
    if element.get('no_rename'):
        return body, root
    body = rename(body, prefix)
    return body, prefix + root


def scene_links(scene):
    """The [consumer, port, group] links build() returns, without rebuilding the whole comp text
    (28 Nov 2026: rebuilding per inserted line cost ~70 ms each during insertion)."""
    return [[f'E{i:02d}_Time', 'Input', e['style']['root'] if e.get('no_rename') else f'E{i:02d}_' + e['style']['root']]
            for i, e in enumerate(scene['elements'], 1)]


KARAOKE_DIM = 0.42


def build(scene, width, height):
    """scene = {'length': frames, 'elements': [...]} -> Fusion comp text + runtime link list."""
    length = int(scene['length'])
    if length < 1 or not scene['elements']:
        raise CaptionError('Scene needs at least one element and one frame')
    parts, links = [], []
    parts.append(f'GMA_Clear = Background {{ Inputs = {{ Width = Input {{ Value = {width} }}, Height = Input {{ Value = {height} }}, '
                 'UseFrameFormatSettings = Input { Value = 1 }, TopLeftAlpha = Input { Value = 0 } } }')
    previous = 'GMA_Clear'
    for i, element in enumerate(scene['elements'], 1):
        start = int(element['start'])
        if not 0 <= start < length:
            raise CaptionError('Element starts outside its scene')
        body, group = element_tools({**element,'publish_text':scene.get('inspector_controls',False)}, i, length)
        parts.append(body.strip().rstrip(','))
        speed = float(element.get('speed', 1.0))
        # The preset's own clock starts at the spoken word; before that the element is held out.
        if element.get('no_stretch'):
            parts.append(f'E{i:02d}_Time = Transform {{ Inputs = {{ Input = Input {{ SourceOp = "{group}", Source = "MainOutput1" }} }} }}')
        else:
          hold={'Glyph_Elegant_WordByWord':40,'GlyphSaas_SaaSTextPresets_SaaSTextPreset_05':44}.get(element['style']['id'])
          clock=f"min({length - 1},max(0,floor((time-{start})*{speed:.4f}+0.5)))" if speed != 1 else f"max(0,time-{start})"
          if hold:clock=f'min({hold},{clock})'
          karaoke=bool(element.get('karaoke')) and start>0
          if karaoke:clock=f'iif(time<{start},{hold or length-1},{clock})'   # waits dim at its settled look, then plays
          parts.append(f'E{i:02d}_Time = TimeStretcher {{ Inputs = {{ Input = Input {{ SourceOp = "{group}", Source = "MainOutput1" }}, '
                     f'SourceTime = Input {{ Value = 0, Expression = {lua_string(clock)} }} }} }}')
        dx, dy = element['offset']
        placed_from = f'E{i:02d}_Time'
        if element.get('karaoke') and start>0:
            dim=lua_string(f'iif(time<{start},{KARAOKE_DIM},1)')
            parts.append(f'E{i:02d}_Dim = ColorGain {{ Inputs = {{ GainRed = Input {{ Value = 1, Expression = {dim} }}, '
                         f'GainGreen = Input {{ Value = 1, Expression = {dim} }}, GainBlue = Input {{ Value = 1, Expression = {dim} }}, '
                         f'Input = Input {{ SourceOp = "{placed_from}", Source = "Output" }} }} }}')
            placed_from = f'E{i:02d}_Dim'
        if element.get('tint'):
            # Hero colour: grey the preset's own colours, then gain to the chosen colour. Light parts of the
            # text and its glow become that colour; shape, animation and alpha are untouched.
            r, g, b = element['tint']
            parts.append(f'E{i:02d}_Grey = BrightnessContrast {{ Inputs = {{ Saturation = Input {{ Value = 0 }}, '
                         f'Input = Input {{ SourceOp = "{placed_from}", Source = "Output" }} }} }}')
            parts.append(f'E{i:02d}_Tint = ColorGain {{ Inputs = {{ GainRed = Input {{ Value = {r} }}, '
                         f'GainGreen = Input {{ Value = {g} }}, GainBlue = Input {{ Value = {b} }}, '
                         f'Input = Input {{ SourceOp = "E{i:02d}_Grey", Source = "Output" }} }} }}')
            placed_from = f'E{i:02d}_Tint'
        parts.append(f'E{i:02d}_Place = Transform {{ Inputs = {{ Input = Input {{ SourceOp = "{placed_from}", Source = "Output" }}, '
                     f'Center = Input {{ Value = {{ {0.5 + dx:.6f}, {0.5 + dy:.6f} }} }} }} }}')
        exit_frames=0
        if element.get('karaoke') and start>0:start_show=0
        else:start_show=start
        blend=f'iif(time>={start_show},1,0)' if exit_frames<=0 else f'iif(time>={start_show},min(1,max(0,({length-1}-time)/{exit_frames})),0)'
        parts.append(f'E{i:02d}_Merge = Merge {{ Inputs = {{ Background = Input {{ SourceOp = "{previous}", Source = "Output" }}, '
                     f'Foreground = Input {{ SourceOp = "E{i:02d}_Place", Source = "Output" }}, '
                     f'Blend = Input {{ Value = 1, Expression = {lua_string(blend)} }} }} }}')
        links.append([f'E{i:02d}_Time', 'Input', group])
        previous = f'E{i:02d}_Merge'
    if scene.get('inspector_controls'):
        controls=[]
        for i,element in enumerate(scene['elements'],1):
            group=f'E{i:02d}_'+element['style']['root']
            controls.append(f'Text{i:02d} = InstanceInput {{ SourceOp = "{group}", Source = "GMAEditableText", Name = "Text {i}" }}')
        inner=',\n'.join(parts)
        parts=['GMA_Motion = MacroOperator { NameSet = true, Inputs = ordered() { '+', '.join(controls)+
               f' }}, Outputs = {{ MainOutput1 = InstanceOutput {{ SourceOp = "{previous}", Source = "Output" }} }}, '+
               'Tools = ordered() {\n'+inner+'\n} }']
        previous='GMA_Motion'
        output='MainOutput1'
    else:output='Output'
    parts.append(f'GMA_Output = MediaOut {{ Inputs = {{ Index = Input {{ Value = "0" }}, Input = Input {{ SourceOp = "{previous}", Source = "{output}" }} }} }}')
    comp = '{ Tools = ordered() {\n' + ',\n'.join(parts) + '\n} }\n'
    return comp, links
