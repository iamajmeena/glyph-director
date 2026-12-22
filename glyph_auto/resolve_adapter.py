"""Small, bounded Resolve operations. Import only in a dedicated Resolve worker."""
import hashlib, json, pathlib, re, time
from .captions import Caption, fps_fraction, validate, CaptionError
from .fusion import write_comps

class ResolveError(RuntimeError): pass

def connect():
    import DaVinciResolveScript as api
    resolve=api.scriptapp('Resolve')
    if not resolve: raise ResolveError('Resolve is unavailable. Open Studio and enable external scripting.')
    project=resolve.GetProjectManager().GetCurrentProject()
    if not project: raise ResolveError('Open a project in Resolve')
    timeline=project.GetCurrentTimeline()
    if not timeline: raise ResolveError('Open a timeline in Resolve')
    return resolve,project,timeline

def context(project,timeline):
    fps=timeline.GetSetting('timelineFrameRate') or project.GetSetting('timelineFrameRate')
    # Existing generated titles must never extend the next transcription/render range.
    video=[];audio=[];source_rows=[];media_rows=[]
    for kind,spans in (('video',video),('audio',audio)):
        for index in range(1,timeline.GetTrackCount(kind)+1):
            if not timeline.GetIsTrackEnabled(kind,index):continue
            if kind=='video' and is_auto_track(timeline,index):continue
            for item in timeline.GetItemListInTrack(kind,index) or []:
                spans.append((item.GetStart(),item.GetEnd()))
                source_rows.append([kind,item.GetUniqueId(),item.GetStart(),item.GetEnd()])
                if hasattr(item, 'GetMediaPoolItem'):
                    media = item.GetMediaPoolItem()
                    path = media.GetClipProperty('File Path') if media else ''
                    stamp = None
                    if path:
                        try:
                            stat = pathlib.Path(path).stat()
                            stamp = [stat.st_size, stat.st_mtime_ns]
                        except OSError:
                            pass
                    offset = item.GetLeftOffset() if hasattr(item, 'GetLeftOffset') else None
                    media_rows.append([kind, index, item.GetUniqueId(), offset, path, stamp])
    spans=video or audio
    marks=None
    try:
        found=timeline.GetMarkInOut() or {}
        found=found.get('video') or found.get('audio') or {}
        if 'in' in found and 'out' in found:
            marks=[int(found['in']),int(found['out'])]
            if marks[0]<timeline.GetStartFrame():marks=[m+timeline.GetStartFrame() for m in marks]   # counted from the start of the timeline
    except Exception:pass   # older Resolve, or a test stand-in without this call
    return {'marks':marks,'project_id':project.GetUniqueId(),'project_name':project.GetName(),
            'timeline_id':timeline.GetUniqueId(),'timeline_name':timeline.GetName(),
            'fps':str(fps_fraction(fps)),'timeline_start':timeline.GetStartFrame(),
            'width':int(timeline.GetSetting('timelineResolutionWidth') or project.GetSetting('timelineResolutionWidth')),
            'height':int(timeline.GetSetting('timelineResolutionHeight') or project.GetSetting('timelineResolutionHeight')),
            'video_tracks':timeline.GetTrackCount('video'),
            'content_start':min((s for s,e in spans),default=timeline.GetStartFrame()),
            'content_end':max((e for s,e in spans),default=timeline.GetEndFrame()),
            'source_signature':hashlib.sha256(json.dumps(sorted(source_rows)).encode()).hexdigest(),
            'media_signature':hashlib.sha256(json.dumps(media_rows).encode()).hexdigest()}

def snapshot(timeline,exclude_track=None):
    excluded=set(exclude_track) if isinstance(exclude_track,(list,tuple,set)) else {exclude_track}
    result=[]
    for kind in ('video','audio','subtitle'):
        for track in range(1,timeline.GetTrackCount(kind)+1):
            if kind=='video' and track in excluded: continue
            for item in timeline.GetItemListInTrack(kind,track) or []:
                result.append([kind,track,item.GetUniqueId(),item.GetStart(),item.GetEnd(),item.GetName()])
    return result

def read_subtitles(project,timeline,track=1):
    ctx=context(project,timeline); fps=float(fps_fraction(ctx['fps'])); origin=ctx['timeline_start']
    if not 1 <= track <= timeline.GetTrackCount('subtitle'):
        raise ResolveError('Subtitle track not found')
    caps=[]
    for i,item in enumerate(timeline.GetItemListInTrack('subtitle',track) or []):
        caps.append(Caption(f'cap_{i+1:05d}',(item.GetStart()-origin)/fps,(item.GetEnd()-origin)/fps,item.GetName()))
    return validate(sorted(caps,key=lambda c:c.start))

def _walk(folder):
    yield from folder.GetClipList() or []
    for child in folder.GetSubFolderList() or []: yield from _walk(child)

def find_seed(project,seed_path=None,expected_fps=None):
    mp=project.GetMediaPool()
    def find():
        candidates=[c for c in _walk(mp.GetRootFolder()) if c.GetName().startswith('GMA Caption Seed ') and (expected_fps is None or fps_fraction(c.GetClipProperty('FPS'))==fps_fraction(expected_fps))]
        return candidates[0] if len(candidates)==1 else None
    seed=find()
    if seed: return seed
    if not seed_path or not pathlib.Path(seed_path).is_file():
        raise ResolveError('GMA seed bundle missing. Run the isolated QA seed build first.')
    if not mp.ImportFolderFromFile(str(pathlib.Path(seed_path).resolve())):
        raise ResolveError('Could not import the separate GMA seed bin')
    seed=find()
    if not seed: raise ResolveError('Seed import did not produce one uniquely named GMA Caption Seed v1')
    return seed

def check_plan(project,timeline,plan,replace_previous=False):
    ctx=context(project,timeline)
    for key in ('project_id','timeline_id','fps','timeline_start'):
        if plan.get(key)!=ctx[key]: raise ResolveError(f'Timeline changed since preview: {key}')
    if any(plan.get(key) and plan[key] != ctx.get(key) for key in ('source_signature', 'media_signature')):
        raise ResolveError('Source clips changed since speech recognition. Run again.')
    if not plan['clips']: raise ResolveError('There are no captions to insert')
    # Each text line (row) has its own track: clips of the same row must not overlap, rows may.
    previous={}
    for clip in plan['clips']:
        row=clip.get('row',0)
        if not isinstance(clip['start_frame'],int) or not isinstance(clip['end_frame'],int) or clip['start_frame']<previous.get(row,ctx['timeline_start']) or clip['end_frame']<=clip['start_frame']:
            raise ResolveError('Invalid or overlapping placement plan')
        previous[row]=clip['end_frame']
    for index in range(1,timeline.GetTrackCount('video')+1):
        # An explicit replacement may rebuild the same generation on a new track.
        # The old result remains in place until every new clip is ready.
        if replace_previous and is_auto_track(timeline,index):continue
        for item in timeline.GetItemListInTrack('video',index) or []:
            for marker in (item.GetMarkers() or {}).values():
                data=marker.get('customData','')
                if data.startswith('GMA1|'+plan['generation_id']+'|'):
                    raise ResolveError('This generation already exists (possibly partial). No duplicate titles were added.')
    return ctx

def assert_context(expected):
    _,project,timeline=connect()
    actual=context(project,timeline)
    if any(actual[k]!=expected[k] for k in ('project_id','timeline_id','fps','timeline_start')):
        raise ResolveError('Active project/timeline changed. Generation stopped before the next edit.')
    if any(expected.get(key) and expected[key] != actual.get(key) for key in ('source_signature', 'media_signature')):
        raise ResolveError('Source clips changed during the Auto operation.')

def graph_hash(item,path,semantic=True):
    """Conservative user-edit guard: a different serialized graph must never be overwritten."""
    path=pathlib.Path(path)
    if not item.ExportFusionComp(str(path.resolve()),1):
        raise ResolveError('Could not export a backup of the generated Fusion graph')
    if semantic:
        from .graph_fingerprint import fingerprint
        return fingerprint(path.read_text(encoding='utf-8-sig'))
    return hashlib.sha256(path.read_bytes()).hexdigest()


def repair_scene(comp,clip):
    """Resolve's importer can drop links to GroupOperator outputs: bind each element's real port."""
    from .scene_comp import scene_links
    links=scene_links(clip['scene'])
    for consumer,port,group in links:
        tool=comp.FindTool(consumer);source=comp.FindTool(group)
        if not tool or not source:raise ResolveError(f'Scene element missing after import: {consumer if not tool else group}')
        if not tool.FindMainInput(1).GetConnectedOutput():
            tool.ConnectInput(port,source.FindMainOutput(1))
        if not tool.FindMainInput(1).GetConnectedOutput():raise ResolveError(f'{consumer} lost its Glyph preset image')
    media=comp.FindTool('GMA_Output')
    macro=comp.FindTool('GMA_Motion')
    if media and macro and not media.FindMainInput(1).GetConnectedOutput():
        media.ConnectInput('Input',macro.FindMainOutput(1))
    if not media or not media.FindMainInput(1).GetConnectedOutput():raise ResolveError('Scene output is not connected')

def validate_output(comp,preset=None,clip=None):
    """Tool presence alone does not prove that Fusion can render the graph."""
    if preset=='scene':return repair_scene(comp,clip)
    media=comp.FindTool('GMA_Output')
    if media:
        if preset:
            from .glyph_presets import SPECS
            if preset in SPECS:
                group=comp.FindTool(SPECS[preset]['file'])
                if not group:raise ResolveError('The generated Glyph group is missing')
                source=group.FindMainOutput(1)
                for name in ('GMA_WordTiming','GMA_Layout'):
                    wrapper=comp.FindTool(name)
                    if wrapper:
                        wrapper.ConnectInput('Input',source)
                        if not wrapper.FindMainInput(1).GetConnectedOutput():raise ResolveError(name+' lost its source image')
                        source=wrapper.FindMainOutput(1)
                media.ConnectInput('Input',source)
        if preset=='glyph_flow':
            engine=comp.FindTool('GlyphFlow1')
            if not engine or engine.GetAttrs().get('TOOLS_RegID')!='Fuse.GlyphFlowAuto':
                raise ResolveError('Glyph Flow Auto engine is unavailable. Install Auto assets and restart Resolve once; the original Glyph plugin is separate.')
        retime=None  # The complete group -> word timing -> layout chain was bound above.
        if retime and preset:
            from .glyph_presets import SPECS
            group=comp.FindTool(SPECS[preset]['file'])
            if not group:raise ResolveError('Measured word graph lost its Glyph preset')
            retime.ConnectInput('Input',group.FindMainOutput(1))
            media.ConnectInput('Input',retime.FindMainOutput(1))
            if not retime.FindMainInput(1).GetConnectedOutput():
                raise ResolveError('Word timing has no source image connection')
        connected=media.FindMainInput(1).GetConnectedOutput()
        if not connected and preset:
            # Resolve's settings importer can drop links to GroupOperator outputs.
            # Bind the actual runtime port; never infer success from node presence.
            from .glyph_presets import SPECS
            if preset in SPECS:
                group=comp.FindTool(SPECS[preset]['file'])
                if group:
                    media.ConnectInput('Input',group.FindMainOutput(1))
                    connected=media.FindMainInput(1).GetConnectedOutput()
        if not connected:
            raise ResolveError('Generated MediaOut has no connected image output')

def insert(project,timeline,plan,session_dir,seed_path,cancelled=lambda:False,progress=lambda _:None,style=None,replace_previous=False):
    from .progress import Progress
    ctx=check_plan(project,timeline,plan,replace_previous)
    folder=pathlib.Path(session_dir); folder.mkdir(parents=True,exist_ok=True)
    from .runtime import write_json
    write_json(folder/'plan.json',plan)
    opts={'width':ctx['width'],'height':ctx['height'],**(style or {})}
    # Build/validate ALL compositions before changing the timeline.
    paths=write_comps(plan,folder/'comps',**opts)
    before=snapshot(timeline)
    if cancelled(): raise InterruptedError('Cancelled before insertion')
    assert_context(ctx)
    if fps_fraction(ctx['fps'])==30:
        candidate=pathlib.Path(seed_path).with_name('GMA_Caption_Seed_30fps_v1.drb') if seed_path else None
        if candidate and candidate.exists():seed_path=candidate
    seed=find_seed(project,seed_path,expected_fps=ctx['fps'])
    max_frames=int(seed.GetClipProperty('Frames'))
    seed_fps=fps_fraction(seed.GetClipProperty('FPS'))
    if seed_fps != fps_fraction(ctx['fps']):
        raise ResolveError('Caption seed frame rate does not match this timeline; a matching tested seed is required.')
    if any(c['end_frame']-c['start_frame']>max_frames for c in plan['clips']):
        raise ResolveError('Caption exceeds the seed duration')
    assert_context(ctx)
    # Dedicated newly-created tracks, one per text line: never overwrite an occupied destination.
    rows=sorted({c.get('row',0) for c in plan['clips']})
    tracks={}
    for row in rows:
        if not timeline.AddTrack('video'): raise ResolveError('Cannot create a new video track')
        tracks[row]=timeline.GetTrackCount('video')
        name='GMA '+plan['generation_id'][:8]+(f' line {row+1}' if len(rows)>1 else '')
        timeline.SetTrackName('video',tracks[row],name)
        timeline.SetTrackEnable('video',tracks[row],False)
    track=tracks[rows[0]]
    journal={'generation_id':plan['generation_id'],'context':ctx,'track':track,'tracks':list(tracks.values()),
             'state':'inserting','items':[],'original_items':before}
    def save():
        # Compact JSON: written twice per inserted line for crash recovery; indent=2 cost ~5.9 s per 71 lines.
        tmp=folder/'generation.tmp'; tmp.write_text(json.dumps(journal,ensure_ascii=False,separators=(',',':')),encoding='utf-8'); tmp.replace(folder/'generation.json')
    save()
    # 28 Nov 2026: per-step seconds over the whole insert, to find what makes insertion ~0.56 s per line.
    spent={};mark=[time.perf_counter()]
    def lap(name):
        now=time.perf_counter();spent[name]=round(spent.get(name,0)+now-mark[0],3);mark[0]=now
    journal['insert_seconds']=spent
    try:
        total = len(paths)
        progress(Progress(f'Inserting {total} captions', label='Adding to Resolve',
                          completed=0, total=total, detail=f'0 of {total} clips inserted'))
        for clip,path in zip(plan['clips'],paths):
            if cancelled(): raise InterruptedError('Generation cancelled; partial captions remain on a disabled GMA track')
            mark[0]=time.perf_counter()
            assert_context(ctx);lap('context')
            duration=clip['end_frame']-clip['start_frame']
            # Live-probed on Studio 21.0.4.5: compound source endFrame is EXCLUSIVE.
            added=project.GetMediaPool().AppendToTimeline([{'mediaPoolItem':seed,'startFrame':0,
                   'endFrame':duration,'recordFrame':clip['start_frame'],'trackIndex':tracks[clip.get('row',0)],'mediaType':1}]);lap('append')
            if not added or len(added)!=1: raise ResolveError('AppendToTimeline did not return one clip')
            item=added[0]
            actual=(item.GetStart(),item.GetEnd(),item.GetUniqueId())
            if actual[:2]!=(clip['start_frame'],clip['end_frame']) or not actual[2]:
                raise ResolveError(f'Placement failed readback: {actual}')
            journal['items'].append({'caption_id':clip['caption_id'],'id':actual[2],'track':tracks[clip.get('row',0)],
                                     'start':actual[0],'end':actual[1],'text':clip['text']})
            # 28 Nov profile: this step's ~75 ms per line is the GetStart/GetEnd/GetUniqueId readback above, not the
            # file write (batching saves 71 -> 8 saved almost nothing), so the per-line crash-recovery save stays.
            save();lap('journal')
            if not item.AddMarker(0,'Cyan','GMA '+clip['caption_id'],'Editable GMA caption',1,
                                  'GMA1|'+plan['generation_id']+'|'+clip['caption_id']):
                raise ResolveError('Could not tag generated caption for duplicate protection')
            lap('marker')
            comp=None
            for attempt in range(3):
                comp=item.ImportFusionComp(str(path.resolve()))
                if comp and (comp.FindTool('GMA_Motion') or comp.FindTool('GMA_Output')): break
                time.sleep(.2)
            if not comp or not (comp.FindTool('GMA_Motion') or comp.FindTool('GMA_Output')): raise ResolveError('Fusion import did not pass readback')
            lap('import_comp')
            validate_output(comp,clip['preset_id'],clip);lap('validate')
            comp.SetAttrs({'COMPN_GlobalStart':0,'COMPN_GlobalEnd':duration-1,'COMPN_RenderStart':0,'COMPN_RenderEnd':duration-1})
            if int(comp.GetAttrs()['COMPN_GlobalEnd'])!=duration-1:
                raise ResolveError('Fusion duration did not match the generated caption')
            lap('attrs')
            journal['items'][-1]['graph_hash']=graph_hash(item,folder/f'baseline-{len(journal["items"]):05d}.comp')
            journal['items'][-1]['graph_hash_scheme']='semantic-v4'
            lap('graph_hash')
            # The item id is already journaled right after its append (crash recovery); the hash is written with
            # the next line's save or the final save, saving ~45 ms per line (28 Nov 2026 profile).
            # Independent GMA graph on a transparent compound carrier; no flattened media.
            item.SetClipColor('Cyan')
            completed = len(journal['items'])
            label = 'Finishing in Resolve' if completed == total else 'Adding to Resolve'
            progress(Progress(f'Inserted {completed}/{total} captions', label=label,
                              completed=completed, total=total, detail=f'{completed} of {total} clips inserted'))
        if snapshot(timeline,exclude_track=list(tracks.values()))!=before:
            raise ResolveError('Original timeline items changed; GMA tracks remain disabled for inspection')
        expected_ids={entry['id'] for entry in journal['items']}
        if {item.GetUniqueId() for t in tracks.values() for item in timeline.GetItemListInTrack('video',t) or []}!=expected_ids:
            raise ResolveError('Another edit appeared on a GMA track; inspect the disabled tracks')
        for t in tracks.values():
            timeline.SetTrackEnable('video',t,True)
            if not timeline.GetIsTrackEnabled('video',t): raise ResolveError('GMA track could not be enabled')
        journal['state']='complete'; save()
        return journal
    except BaseException as exc:
        for t in tracks.values():timeline.SetTrackEnable('video',t,False)
        journal['state']='cancelled' if isinstance(exc,InterruptedError) else 'failed'
        journal['error']=str(exc); save(); raise

def restyle(project,timeline,journal_path,preset,styling=None,cancelled=lambda:False,progress=lambda _:None):
    from .fusion import composition
    from .captions import STYLES
    from .runtime import write_json
    from .progress import Progress
    if preset not in STYLES: raise ResolveError('Choose a single GMA preset for restyling')
    path=pathlib.Path(journal_path)
    journal=json.loads(path.read_text(encoding='utf-8'))
    ctx=journal['context']; assert_context(ctx)
    if journal['state']!='complete': raise ResolveError('Only a completed generation can be restyled')
    plan_path=path.parent/'plan.json'
    if not plan_path.exists(): raise ResolveError('The saved caption plan is missing')
    data=json.loads(plan_path.read_text(encoding='utf-8'))
    track=journal['track']; items={i.GetUniqueId():i for i in timeline.GetItemListInTrack('video',track) or []}
    before=snapshot(timeline,exclude_track=track)
    backup=path.parent/f'restyle-{time.time_ns()}'; backup.mkdir()
    selected=[]; skipped=[]
    for entry,clip in zip(journal['items'],data['clips']):
        item=items.get(entry['id'])
        if not item or item.GetStart()!=entry['start'] or item.GetEnd()!=entry['end']:
            skipped.append({'caption_id':entry['caption_id'],'reason':'Clip was moved, trimmed or removed'}); continue
        semantic=entry.get('graph_hash_scheme','').startswith('semantic-');saved=backup/f'{entry["caption_id"]}-before.comp'
        current_hash=graph_hash(item,saved,semantic=semantic)
        if semantic and current_hash!=entry.get('graph_hash') and saved.is_file():
            from .graph_fingerprint import reopened_fingerprint
            current_hash=reopened_fingerprint(saved.read_text(encoding='utf-8-sig'))
        if not entry.get('graph_hash') or current_hash!=entry['graph_hash']:
            skipped.append({'caption_id':entry['caption_id'],'reason':'Fusion graph was customized; kept your edit'}); continue
        updated={**clip,'preset_id':preset}
        comp_path=backup/f'{entry["caption_id"]}-after.comp'
        comp_path.write_text(composition(updated,width=ctx['width'],height=ctx['height'],**(styling or {})),encoding='utf-8')
        selected.append((entry,clip,item,comp_path))
    for index,(entry,clip,item,comp_path) in enumerate(selected,1):
        if cancelled(): raise InterruptedError('Restyling cancelled; earlier changes and backups were kept')
        assert_context(ctx)
        comp=item.ImportFusionComp(str(comp_path.resolve()))
        if not comp or not (comp.FindTool('GMA_Motion') or comp.FindTool('GMA_Output')): raise ResolveError('Restyle import failed; backup kept')
        validate_output(comp,preset)
        duration=entry['end']-entry['start']
        comp.SetAttrs({'COMPN_GlobalStart':0,'COMPN_GlobalEnd':duration-1,'COMPN_RenderStart':0,'COMPN_RenderEnd':duration-1})
        entry['graph_hash']=graph_hash(item,backup/f'{entry["caption_id"]}-baseline.comp')
        entry['graph_hash_scheme']='semantic-v3'
        clip['preset_id']=preset
        write_json(path,journal); write_json(plan_path,data)
        total = len(selected)
        progress(Progress(f'Restyled {index}/{total} captions', label='Updating styles in Resolve',
                          completed=index, total=total, detail=f'{index} of {total} clips updated'))
    if snapshot(timeline,exclude_track=track)!=before: raise ResolveError('Other timeline items changed during restyling')
    journal['restyle']={'preset':preset,'changed':len(selected),'skipped':skipped,'backups':str(backup.resolve())}
    write_json(path,journal)
    return journal['restyle']

LANGUAGES={'en':'AUTO_CAPTION_ENGLISH','es':'AUTO_CAPTION_SPANISH','fr':'AUTO_CAPTION_FRENCH','de':'AUTO_CAPTION_GERMAN',
           'it':'AUTO_CAPTION_ITALIAN','pt':'AUTO_CAPTION_PORTUGUESE','ru':'AUTO_CAPTION_RUSSIAN','ja':'AUTO_CAPTION_JAPANESE',
           'ko':'AUTO_CAPTION_KOREAN','zh':'AUTO_CAPTION_MANDARIN_SIMPLIFIED','auto':'AUTO_CAPTION_AUTO'}

def resolve_transcribe(resolve,project,timeline,language='auto'):
    """Resolve Studio's own speech-to-text. One-word subtitles give per-word timing; the temporary
    subtitle track is removed again so the editor's timeline is left as it was."""
    from .captions import Word
    ctx=context(project,timeline);fps=float(fps_fraction(ctx['fps']));origin=ctx['timeline_start']
    if language not in LANGUAGES:raise ResolveError('Resolve speech-to-text does not offer this language; use the local speech model')
    before=timeline.GetTrackCount('subtitle')
    settings={resolve.SUBTITLE_LANGUAGE:getattr(resolve,LANGUAGES[language]),resolve.SUBTITLE_CHARS_PER_LINE:1,
              resolve.SUBTITLE_LINE_BREAK:resolve.AUTO_CAPTION_LINE_SINGLE,resolve.SUBTITLE_GAP:0}
    if not timeline.CreateSubtitlesFromAudio(settings):
        raise ResolveError('Resolve could not create subtitles from audio (Studio and the speech model are required)')
    after=timeline.GetTrackCount('subtitle')
    track=after if after>before else 1
    items=sorted(timeline.GetItemListInTrack('subtitle',track) or [],key=lambda i:i.GetStart())
    words=[]
    for item in items:
        tokens=item.GetName().split();start=(item.GetStart()-origin)/fps;end=(item.GetEnd()-origin)/fps
        total=sum(len(t) for t in tokens) or 1;t=start
        for tok in tokens:
            d=(end-start)*len(tok)/total;words.append(Word(tok,t,t+d));t+=d
    if after>before:timeline.DeleteTrack('subtitle',track)
    caps=[Caption(f'cap_{i+1:05d}',w.start,w.end,w.text,(w,)) for i,w in enumerate(words) if w.end>w.start]
    from .captions import to_json
    data=to_json(validate(caps))
    data['transcription']={'engine':'davinci-resolve','language':language,'subtitle_items':len(items),
                           'timing_source':'Resolve subtitles split to single words'}
    return data

def is_auto_track(timeline,index):
    if not (timeline.GetTrackName('video',index) or '').startswith('GMA '):return False
    items=timeline.GetItemListInTrack('video',index) or []
    return bool(items) and all(any(str(m.get('customData','')).startswith('GMA1|') for m in (i.GetMarkers() or {}).values()) for i in items)


def remove_previous(project,timeline,keep_ids=()):
    """Re-running Create Motion Text replaces the earlier Auto result instead of stacking duplicates.
    Only tracks named 'GMA …' whose every clip carries an Auto marker are removed; anything else stays."""
    removed=[];keep_ids=set(keep_ids)
    for index in range(timeline.GetTrackCount('video'),0,-1):
        if not is_auto_track(timeline,index):continue
        items=timeline.GetItemListInTrack('video',index) or []
        if any(i.GetUniqueId() in keep_ids for i in items):continue
        if timeline.GetIsTrackLocked('video',index):
            raise ResolveError('Previous Auto track is locked. Unlock that GMA track and try again.')
        # Delete the verified Auto-only track in one operation. Deleting its clips
        # first can be refused by Resolve even when the track itself is deletable.
        before=timeline.GetTrackCount('video')
        if not timeline.DeleteTrack('video',index) or timeline.GetTrackCount('video')!=before-1:
            raise ResolveError('Could not replace the previous Auto track. The new result is preserved.')
        removed.append({'track':index,'clips':len(items)})
    kept=None;kept_tracks=[]
    if keep_ids:
        found=set()
        for index in range(1,timeline.GetTrackCount('video')+1):
            ids={i.GetUniqueId() for i in timeline.GetItemListInTrack('video',index) or []}
            if ids and ids<=keep_ids:kept_tracks.append(index);found|=ids
        if found!=keep_ids:raise ResolveError('The new Auto tracks changed during replacement; inspect the timeline')
        kept=kept_tracks[0]
    return {'removed':removed,'kept_track':kept,'kept_tracks':kept_tracks}
