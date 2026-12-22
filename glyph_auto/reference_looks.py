"""Spatial arrangements matching the owner's existing Glyph reference compositions."""
def arrange_reference(clip,recipe,width,height,area=()):
    elements=clip['scene']['elements'];rows=sorted({e['row'] for e in elements})
    if recipe not in ('diagonal','script','saas','wobble'):return
    for row in rows:
        group=[e for e in elements if e['row']==row]
        hero=any(e['hero'] for e in group)
        left=min(e['box_px'][0] for e in group);right=max(e['box_px'][0]+e['box_px'][2] for e in group)
        x0,_,x1,_=area or (0,0,1,1)
        target=(x0+x1)/2*width
        if recipe in ('diagonal','script') and not hero:
            target+=( -.13 if row==rows[0] else .13)*(x1-x0)*width
        dx=target-(left+right)/2
        dx=max(x0*width-left,min(x1*width-right,dx))
        for e in group:
            e['box_px'][0]+=round(dx)
            e['offset']=[round(e['offset'][0]+dx/width,6),e['offset'][1]]
