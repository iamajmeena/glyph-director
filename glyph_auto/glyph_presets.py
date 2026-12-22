"""Adapters for the owner's REAL Glyph Motions presets. Originals are read-only."""
import hashlib,json,pathlib,re,shutil
from .captions import CaptionError

SPECS={
 'glyph_shine':{'name':'Glyph • Shine Caption','file':'Glyph_Shine_Caption','text_node':'ShineFollow','text_input':'Text','max_words':1},
 'glyph_circle':{'name':'Glyph • Circle Word Slide','file':'Glyph_Circle_OneByOneSlide','text_node':'SeqFollow','text_input':'Text','max_words':5},
 'glyph_bold':{'name':'Glyph • Bold Ideas','file':'Glyph_Whoop_BoldIdeas','text_node':'BIFollow','text_input':'Text','max_words':7},
 'glyph_line':{'name':'Glyph • Words Left to Right','file':'Glyph_Line_WordsLeftToRight','text_node':'LnXFollow','text_input':'Text','max_words':6},
 'glyph_flow':{'name':'Glyph • Flow Word Slide Up','file':'Glyph_Flow_WordSlideUp','text_node':'GlyphFlow1','text_input':'Text','max_words':10},
}
FONT_INPUTS={'glyph_shine':('Shine','Font'),'glyph_circle':('SeqT','BaseFont'),
             'glyph_bold':('BIT','BaseFont'),'glyph_line':('LnXT','BaseFont'),'glyph_flow':('GlyphFlow1','Font')}

def asset_dir():
    from .runtime import ROOT
    return ROOT/'assets/glyph-originals'

def brace_end(text,start):
    """Balanced Lua table scanner; quoted strings/comments/long strings never count as syntax."""
    depth=0;i=start
    while i<len(text):
        ch=text[i]
        if ch in ('"',"'"):
            quote=ch;i+=1
            while i<len(text):
                if text[i]=='\\':i+=2;continue
                if text[i]==quote:i+=1;break
                i+=1
            continue
        if text.startswith('--',i):
            end=text.find('\n',i);i=len(text) if end<0 else end+1;continue
        long=re.match(r'\[(=*)\[',text[i:]) if ch=='[' else None
        if long:
            close=']'+long[1]+']';end=text.find(close,i+len(long[0]))
            if end<0:raise CaptionError('Unterminated Lua long string')
            i=end+len(close);continue
        if ch=='{':depth+=1
        if ch=='}':
            depth-=1
            if depth==0:return i+1
        i+=1
    raise CaptionError('Unbalanced Fusion table')

def node_span(source,name):
    match=re.search(r'(?<![\w])'+re.escape(name)+r'\s*=\s*[\w.]+\s*\{',source)
    if not match:raise CaptionError(f'Preset tool not found: {name}')
    start=source.find('{',match.start());return start,brace_end(source,start)

def set_input(source,node,name,serialized):
    a,b=node_span(source,node);block=source[a:b]
    inputs=re.search(r'\bInputs\s*=\s*(?:ordered\(\)\s*)?\{',block)
    if not inputs:raise CaptionError(f'No inputs table on {node}')
    ia=block.find('{',inputs.start());ib=brace_end(block,ia)
    match=re.search(r'\b'+re.escape(name)+r'\s*=\s*Input\s*\{',block[ia:ib])
    replacement=name+' = Input { '+serialized+' }'
    if match:
        start=ia+match.start();value_start=block.find('{',start);end=brace_end(block,value_start)
        old=block[start:end]
        if re.search(r'\bSourceOp\s*=',old):
            raise CaptionError(f'Refusing to disconnect animation modifier: {node}.{name}')
        block=block[:start]+replacement+block[end:]
    else:block=block[:ia+1]+'\n'+replacement+',\n'+block[ia+1:]
    return source[:a]+block+source[b:]

def freeze_sources(source_root):
    """Explicit maintainer action. Copies bytes into Auto; never changes originals."""
    dest=asset_dir();dest.mkdir(parents=True,exist_ok=True);manifest=[]
    for key,spec in SPECS.items():
        matches=list(pathlib.Path(source_root).rglob(spec['file']+'.setting'))
        preferred=[p for p in matches if p.parent.name=='00. Best']
        source=(preferred or matches)[0] if matches else None
        if not source:raise FileNotFoundError(spec['file'])
        target=dest/(spec['file']+'.setting');shutil.copy2(source,target)
        row={**spec,'id':key,'source_path':str(source),'copy':str(target.name),
             'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'status':'ADAPTER_REQUIRED',
             'runtime_verified':False,'render_verified':False,'original_modified':False}
        manifest.append(row)
    (dest/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    return manifest

def word_time_expression(clip,ramp=3,step=4):
    """Map real measured word frames to the original Flow engine's animation clock."""
    words=clip.get('words',[])
    if not words or ' '.join(w['text'].strip() for w in words)!=' '.join(clip['text'].split()):
        raise CaptionError('Word animation needs matching measured word timestamps')
    pieces=[];previous=clip['start_frame']
    for index,word in enumerate(words):
        start=word['start_frame'];end=word['end_frame']
        if not isinstance(start,int) or not isinstance(end,int) or start<previous or end<=start or end>clip['end_frame']:
            raise CaptionError('Invalid measured word frame range')
        previous=end;local=start-clip['start_frame'];span=max(1,min(ramp,end-start))
        pieces.append((local,f'{index*step}+{ramp}*min(1,max(0,(time-{local})/{span}))'))
    expression=pieces[-1][1]
    for index in range(len(pieces)-2,-1,-1):
        expression=f'iif(time<{pieces[index+1][0]},{pieces[index][1]},{expression})'
    return f'iif(time<{pieces[0][0]},0,{expression})'


def composition(clip,**styling):
    from .fusion import lua_string
    spec=SPECS[clip['preset_id']]
    word_mode=clip['mode']=='word' and clip['preset_id']=='glyph_flow'
    if clip['mode']!='phrase' and not word_mode:
        raise CaptionError('Measured word mode currently uses Glyph Flow only; other real presets accept phrase mode.')
    if len(clip['text'].split())>spec['max_words']:
        raise CaptionError(f"{spec['name']} fits up to {spec['max_words']} words. Split this phrase or choose Glyph Flow.")
    source=(asset_dir()/(spec['file']+'.setting')).read_text(encoding='utf-8-sig')
    source=set_input(source,spec['text_node'],spec['text_input'],'Value = '+lua_string(clip['text']))
    chosen_font=styling.get('font')
    if chosen_font and chosen_font!='Preset font':
        node,control=FONT_INPUTS[clip['preset_id']]
        source=set_input(source,node,control,'Value = '+lua_string(chosen_font))
        source=set_input(source,node,'BaseStyle' if control=='BaseFont' else 'Style',
                         'Value = '+lua_string(styling.get('font_style','Bold')))
    elif clip['preset_id']=='glyph_shine' and re.search(r'[\u0900-\u097f]',clip['text']):
        source=set_input(source,'Shine','Font','Value = '+lua_string('Nirmala UI'))
        source=set_input(source,'Shine','Style','Value = '+lua_string('Bold'))
    # Keep every original follower, spline, glow, circle and layout connection intact.
    duration=clip['end_frame']-clip['start_frame']
    if duration < 1:
        raise CaptionError('Caption duration must be positive')
    if clip['preset_id']=='glyph_flow':
        source=source.replace('Fuse.GlyphFlow {','Fuse.GlyphFlowAuto {')
        for name,value in [('AnimationStartFrame',0),('AnimationEndFrame',duration-1),
                           ('InDuration',max(1,min(8,duration//4))),('EnableOut',0)]:
            source=set_input(source,'GlyphFlow1',name,f'Value = {value}')
        if word_mode:
            for name,value in [('InDuration',3),('Stagger',4),('Scope',0),('InDelay',0)]:
                source=set_input(source,'GlyphFlow1',name,f'Value = {value}')
        # Separate Auto Fuse supplies the original shaping/motion; original stays untouched.
    else:
        # Existing LUTLookup timing uses comp.GlobalStart/End. Preserve that real motion law.
        if 'comp.GlobalEnd' not in source:
            raise CaptionError('This preset has no validated duration adaptation; manual-only until audited')
        # Resolve restores the compound carrier's 14400-frame global range on reload.
        # Bind the copied expression to this caption while preserving its motion law.
        source=source.replace('comp.GlobalEnd',str(duration-1)).replace('comp.GlobalStart','0')
    # Add a MediaOut at the root, connected to the ORIGINAL group's actual output.
    tools=re.search(r'\bTools\s*=\s*ordered\(\)\s*\{',source)
    if not tools:raise CaptionError('Missing root Tools table')
    start=source.find('{',tools.start());end=brace_end(source,start)
    # Use a plain trusted tool identifier; runtime validation repairs group links
    # that Resolve's settings importer drops. Never place user text in SourceOp.
    output='\nGMA_Output = MediaOut { Inputs = { Index = Input { Value = "0" }, Input = Input { SourceOp = "'+spec['file']+'", Source = "MainOutput1" } } },\n'
    if word_mode:
        retime='\nGMA_WordTiming = TimeStretcher { Inputs = { Input = Input { SourceOp = "'+spec['file']+'", Source = "MainOutput1" }, SourceTime = Input { Expression = '+lua_string(word_time_expression(clip))+' } } },\n'
        output=retime+'\nGMA_Output = MediaOut { Inputs = { Index = Input { Value = "0" }, Input = Input { SourceOp = "GMA_WordTiming", Source = "Output" } } },\n'
    layout_y=styling.get('layout_y')
    scale=1.0
    if styling.get('motion_text'):
        import unicodedata
        # Enlarge the complete real design, preserving relative geometry and motion.
        # Combining marks do not count as extra visible letters in Hindi.
        units=sum(.5 if c.isspace() else 1 for c in clip['text'] if not unicodedata.category(c).startswith('M'))
        scale=min(4.0,max(1.0,.85/(.033*max(1,units))))
        if clip['preset_id']=='glyph_circle':scale=3.0
        if clip['preset_id']=='glyph_shine':scale=min(1.6,max(1.0,.85/(.14*max(1,units))))
        layout_y=.5
    if layout_y is not None:
        if not isinstance(layout_y,(float,int)) or not .1<=layout_y<=.9:raise CaptionError('Caption position must be between 0.1 and 0.9')
        source_name='GMA_WordTiming' if word_mode else spec['file']
        port='Output' if word_mode else 'MainOutput1'
        layout='\nGMA_Layout = Transform { Inputs = { Input = Input { SourceOp = "'+source_name+'", Source = "'+port+'" }, Center = Input { Value = { 0.5, '+str(float(layout_y))+' } }, Size = Input { Value = '+str(round(scale,4))+' } } },\n'
        output=output.replace('GMA_Output = MediaOut',layout+'GMA_Output = MediaOut')
        # Only replace the final MediaOut link; source and retiming remain the original design.
        start_out=output.index('GMA_Output = MediaOut')
        output=output[:start_out]+output[start_out:].replace('SourceOp = "'+source_name+'", Source = "'+port+'"','SourceOp = "GMA_Layout", Source = "Output"',1)
    separator='' if source[start+1:end-1].rstrip().endswith(',') else ','
    return source[:end-1]+separator+output+source[end-1:]
