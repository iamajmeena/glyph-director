"""Real Glyph adapter dispatch plus separate diagnostic GMA compositions."""
from pathlib import Path
import math, re, zipfile
from .captions import STYLES, CaptionError

NAMES = {'gma_clean':'Clean Fade','gma_pop':'Soft Pop','gma_lift':'Lift Up',
         'gma_slide':'Slide In','gma_reveal':'Character Reveal'}
from .glyph_presets import SPECS
NAMES.update({key:spec['name'] for key,spec in SPECS.items()})

def lua_string(value):
    # Three decimal digits per UTF-8 byte avoids code injection and Windows bridge mojibake.
    return '"'+''.join('\\'+str(b).zfill(3) for b in str(value).encode('utf-8'))+'"'

def inp(value=None, expression=None):
    if expression is not None:
        return 'Input { Value = 0, Expression = '+lua_string(expression)+' }'
    if isinstance(value,str): value=lua_string(value)
    return f'Input {{ Value = {value} }}'

def _text_node(name,text,duration,width,height,font,size,x,y,extra=''):
    return f'''{name} = TextPlus {{
        NameSet = true, Inputs = {{
            GlobalIn = {inp(0)}, GlobalOut = {inp(duration-1)},
            Width = {inp(width)}, Height = {inp(height)}, UseFrameFormatSettings = {inp(1)},
            StyledText = {inp(text)}, Font = {inp(font)}, Style = {inp('Bold')},
            Size = {inp(size)}, Center = Input {{ Value = {{ {x}, {y} }} }},
            Red1 = {inp(1)}, Green1 = {inp(1)}, Blue1 = {inp(1)},
            ShadingMappingAspect1 = {inp(1)}, {extra}
        }}, ViewInfo = OperatorInfo {{ Pos = {{ 0, 0 }} }}
    }}'''

def composition(clip,width=1920,height=1080,font='Preset font',size=0.065,y=0.22,color='#FFFFFF',accent='#1AD9FF',layout_y=None,motion_text=False,**_):
    if clip['preset_id']=='scene':
        from .scene_comp import build
        return build(clip['scene'],width,height)[0]
    if clip['preset_id'] in SPECS:
        from .glyph_presets import composition as glyph_composition
        return glyph_composition(clip,width=width,height=height,font=font,size=size,y=y,color=color,accent=accent,layout_y=layout_y,motion_text=motion_text)
    if font=='Preset font':font='Nirmala UI'
    duration=clip['end_frame']-clip['start_frame']
    if duration < 1 or clip['preset_id'] not in STYLES:
        raise CaptionError('Invalid clip duration or style')
    if not (320 <= width <= 8192 and 320 <= height <= 8192 and .01 <= size <= .2 and .05 <= y <= .95):
        raise CaptionError('Invalid canvas or text style values')
    def rgb(value):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',value): raise CaptionError('Use a six-digit hex color')
        return [int(value[i:i+2],16)/255 for i in (1,3,5)]
    base_rgb,accent_rgb=rgb(color),rgb(accent)
    mode=clip['mode']; nodes=[]
    if mode == 'phrase':
        # Wrap at word boundaries; no splitting of Unicode combining sequences.
        max_chars=max(12,int(1.45/size*width/height))
        lines=[]
        for paragraph in clip['text'].splitlines():
            line=''
            for word in paragraph.split():
                if line and len(line)+1+len(word)>max_chars:
                    lines.append(line); line=''
                line=(line+' '+word).strip()
            if line: lines.append(line)
        if len(lines)>3:
            raise CaptionError('Caption exceeds three lines; split the caption or reduce text size')
        nodes.append(_text_node('GMA_Text','\n'.join(lines),duration,width,height,font,size,.5,y))
        output='GMA_Text'
    elif mode in ('word','highlight'):
        words=clip['words']
        if not words: raise CaptionError('Word timestamps required')
        # A full phrase plus a clipped overlay keeps Fusion's own layout/shaping.
        # Write On fractions are experimental for complex scripts: forbid rather than corrupt Hindi clusters.
        if any(ord(ch)>127 for ch in clip['text']):
            raise CaptionError('Unicode word/highlight mode awaits shaping validation. Use phrase mode for Hindi.')
        if len(clip['text'])>55:
            raise CaptionError('Word/highlight prototype supports <=55 characters; split this caption')
        if mode=='highlight':
            nodes.append(_text_node('GMA_Base',clip['text'],duration,width,height,font,size,.5,y))
        total=max(1,len(clip['text'])); offset=0
        starts=[]; ends=[]; active=[]
        for word in words:
            s=word['start_frame']-clip['start_frame']; e=word['end_frame']-clip['start_frame']
            if e<=s: raise CaptionError('Subframe word cannot animate')
            pos=clip['text'].find(word['text'],offset)
            if pos<0: raise CaptionError('Timed word does not match text')
            a=pos/total; b=(pos+len(word['text']))/total; offset=pos+len(word['text'])
            condition=f'time >= {s} and time < {e}'
            starts.append((condition,a)); ends.append((condition,b)); active.append(f'({condition})')
        def choose(pairs):
            result='0'
            for condition,value in reversed(pairs): result=f'iif({condition}, {value:.8f}, {result})'
            return result
        # Inputs Red/Green/Blue already exist: use replacements, not duplicate keys.
        node=_text_node('GMA_Word',clip['text'],duration,width,height,font,size,.5,y,
            f'Start = {inp(expression=choose(starts))}, End = {inp(expression=choose(ends))},')
        if mode=='highlight':
            for channel,value in zip(('Red1','Green1','Blue1'),accent_rgb):
                node=node.replace(channel+' = '+inp(1),channel+' = '+inp(value))
        nodes.append(node); output='GMA_Word'
        if mode=='highlight':
            nodes.append('GMA_Highlight = Merge { Inputs = { Background = Input { SourceOp = "GMA_Base", Source = "Output" }, Foreground = Input { SourceOp = "GMA_Word", Source = "Output" } } }')
            output='GMA_Highlight'
    else: raise CaptionError('Unknown animation mode')
    for i,node in enumerate(nodes):
        if node.startswith('GMA_Word') and mode=='highlight': continue
        for channel,value in zip(('Red1','Green1','Blue1'),base_rgb):
            node=node.replace(channel+' = '+inp(1),channel+' = '+inp(value))
        nodes[i]=node
    # Duration-aware animation. A one/two-frame caption must never fade to invisible.
    ramp=max(1,min(8,duration//4))
    progress=f'min(1, max(0, time/{ramp}))'
    leave=f'min(1, max(0, ({duration-1}-time)/{ramp}))'
    if duration<=2: progress=leave='1'
    ease=f'(1-(1-{progress})^3)'
    style=clip['preset_id']; scale='1'; cx='.5'; cy='.5'
    if style=='gma_pop': scale=f'0.82+0.18*{ease}+0.07*sin({progress}*3.14159265)'
    if style=='gma_lift': cy=f'0.5-0.035*(1-{ease})'
    if style=='gma_slide': cx=f'0.5-0.055*(1-{ease})'
    if style=='gma_reveal' and mode=='phrase':
        nodes[0]=nodes[0].replace('ShadingMappingAspect1 =',f'End = {inp(expression=progress)}, ShadingMappingAspect1 =')
    nodes.append(f'''GMA_Motion = Transform {{ Inputs = {{
        Input = Input {{ SourceOp = "{output}", Source = "Output" }},
        Size = {inp(expression=scale)}, Center = {inp(expression=f'Point({cx}, {cy})')},
    }} }}''')
    # Merge over transparent Background gives predictable alpha fades.
    nodes.append(f'GMA_Clear = Background {{ Inputs = {{ Width = {inp(width)}, Height = {inp(height)}, UseFrameFormatSettings = {inp(1)}, TopLeftAlpha = {inp(0)} }} }}')
    nodes.append(f'''GMA_Fade = Merge {{ Inputs = {{
        Background = Input {{ SourceOp = "GMA_Clear", Source = "Output" }},
        Foreground = Input {{ SourceOp = "GMA_Motion", Source = "Output" }},
        Blend = {inp(expression=progress+'*'+leave)}
    }} }}''')
    nodes.append('MediaOut1 = MediaOut { Inputs = { Index = Input { Value = "0" }, Input = Input { SourceOp = "GMA_Fade", Source = "Output" } } }')
    return '{ Tools = ordered() {\n'+',\n'.join(nodes)+'\n} }\n'

def write_comps(plan,directory,**style):
    directory=Path(directory); directory.mkdir(parents=True,exist_ok=True)
    paths=[]
    for index,clip in enumerate(plan['clips']):
        path=directory/f'{index:05d}.comp'
        path.write_text(composition(clip,**style),encoding='utf-8'); paths.append(path)
    return paths

def title_setting(style):
    clip={'start_frame':0,'end_frame':120,'preset_id':style,'mode':'phrase','text':'GLYPH MOTIONS AUTO','words':[]}
    graph=composition(clip)
    tools=graph.split('{ Tools = ordered() {\n',1)[1].rsplit(',\nMediaOut1 = ',1)[0]
    # Title length follows clip GlobalStart/End, not export render bounds.
    duration='(comp.GlobalEnd-comp.GlobalStart+1)'
    ramp=f'max(1,min(8,floor({duration}/4)))'
    for old,new in [
        ('min(1, max(0, time/8))',f'iif({duration}<=2,1,min(1,max(0,(time-comp.GlobalStart)/{ramp})))'),
        ('min(1, max(0, (119-time)/8))',f'iif({duration}<=2,1,min(1,max(0,(comp.GlobalEnd-time)/{ramp})))')]:
        tools=tools.replace(lua_string(old),lua_string(new))
        # Expressions may contain the primitive as a subexpression (scale/center/fade).
        import re as _re
        def update(match):
            encoded=match.group(0)
            try:decoded=bytes(int(x) for x in encoded[1:-1].split('\\')[1:]).decode('utf-8')
            except (ValueError,UnicodeDecodeError):return encoded
            return lua_string(decoded.replace(old,new))
        tools=_re.sub(r'"(?:\\\d{3})+"',update,tools)
    tools=re.sub(r'GlobalIn = Input \{ Value = 0 \}, GlobalOut = Input \{ Value = 119 \},','',tools)
    controls=[]
    for published,source,title in [('Caption','StyledText','Caption'),('Font','Font','Font'),('Size','Size','Text Size'),('Position','Center','Position'),
                                    ('Red','Red1','Red'),('Green','Green1','Green'),('Blue','Blue1','Blue')]:
        controls.append(f'{published} = InstanceInput {{ SourceOp = "GMA_Text", Source = "{source}", Name = "{title}" }}')
    return '{ Tools = ordered() { GMA_Title = MacroOperator { NameSet = true, Inputs = ordered() {\n'+',\n'.join(controls)+'\n}, Outputs = { MainOutput1 = InstanceOutput { SourceOp = "GMA_Fade", Source = "Output" } }, Tools = ordered() {\n'+tools+'\n}, ViewInfo = GroupInfo { Pos = { 0, 0 } } } }, ActiveTool = "GMA_Title" }\n'

def build_drfx(output):
    """Five owner Glyph source copies under Auto's new namespace; no installation."""
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
        from .glyph_presets import asset_dir
        for style,spec in SPECS.items():
            data=(asset_dir()/(spec['file']+'.setting')).read_bytes()
            if style=='glyph_flow':data=data.replace(b'Fuse.GlyphFlow {',b'Fuse.GlyphFlowAuto {')
            archive.writestr(f'Edit/Titles/Glyph Motions Auto/{spec["file"]}_Auto.setting',data)
    return output
