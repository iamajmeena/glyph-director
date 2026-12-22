"""Owner's original Glyph favourites, ordered for selectors and weighted Auto Mix."""
FAVOURITES=(
 'Glyph_Glow_WordRise',
 'GlyphGlow_CharbyChar_Svcharbycharup',
 'GlyphGlow_TopBottomPair_SvBottomtoTop',
 'Glyph_Shine_Caption',
 'Glyph 04 - Flicker Accent',
 'Glyph_Flow_ZoomPop',
 'Glyph_Flow_SnapBack',
)

def ordered(ids):return [x for x in FAVOURITES if x in ids]+sorted(x for x in ids if x not in FAVOURITES)

def entrance_frames(text,fps=30):
    """Longer words enter faster, bounded so short words do not linger."""
    longest=max((len(w) for w in text.split()),default=1)
    return max(4,round(max(.16,min(.36,.40-.025*longest))*float(fps)))
