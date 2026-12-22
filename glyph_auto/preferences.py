"""Customer defaults, with a one-time migration of older development preferences."""
REVISION=2
DEFAULT_SETTINGS={'source':'speech','language':'hi','script':'roman','model':'large-v3-turbo'}
GUI_DEFAULTS={'Speech':'Local speech (Hindi / Hinglish / English)',
              'Language':'Hindi / Hinglish','Text letters':'Hinglish (all Roman letters)',
              'Layout':'Auto Mix','Position':'Lower (below the face)','Arrangement':'Centred',
              'Speech accuracy':'Recommended (fast + auto re-check)',
              'Text case':'As spoken','Punctuation':'Remove punctuation','Animation pace':'Normal','Exit motion':'Hold until cut'}

def migrate(saved):
    result={**GUI_DEFAULTS,**saved}
    result['Exit motion']='Hold until cut'
    if saved.get('_defaults_revision',0)<1:
        for key in ('Language','Text letters','Speech accuracy'):
            result[key]=GUI_DEFAULTS[key]
    if saved.get('_defaults_revision',0)<2:
        result['Speech accuracy']=GUI_DEFAULTS['Speech accuracy']
    result['_defaults_revision']=REVISION
    return result
