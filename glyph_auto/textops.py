"""Text tools for speech captions: readable Hinglish romanisation and aligning a user's script to speech timing."""
import re
from .captions import Word

CONS = {'क': 'k', 'ख': 'kh', 'ग': 'g', 'घ': 'gh', 'ङ': 'n', 'च': 'ch', 'छ': 'chh', 'ज': 'j', 'झ': 'jh', 'ञ': 'n',
        'ट': 't', 'ठ': 'th', 'ड': 'd', 'ढ': 'dh', 'ण': 'n', 'त': 't', 'थ': 'th', 'द': 'd', 'ध': 'dh', 'न': 'n',
        'प': 'p', 'फ': 'ph', 'ब': 'b', 'भ': 'bh', 'म': 'm', 'य': 'y', 'र': 'r', 'ल': 'l', 'व': 'v', 'श': 'sh',
        'ष': 'sh', 'स': 's', 'ह': 'h', 'ळ': 'l'}
NUKTA = {'क': 'q', 'ख': 'kh', 'ग': 'g', 'ज': 'z', 'ड': 'r', 'ढ': 'rh', 'फ': 'f', 'य': 'y'}
PRECOMPOSED = {'क़': 'क़', 'ख़': 'ख़', 'ग़': 'ग़', 'ज़': 'ज़', 'ड़': 'ड़', 'ढ़': 'ढ़', 'फ़': 'फ़', 'य़': 'य़'}
VOWEL = {'अ': 'a', 'आ': 'aa', 'इ': 'i', 'ई': 'ee', 'उ': 'u', 'ऊ': 'oo', 'ए': 'e', 'ऐ': 'ai', 'ओ': 'o', 'औ': 'au',
         'ऋ': 'ri', 'ऑ': 'o', 'ऍ': 'e'}
MATRA = {'ा': 'a', 'ि': 'i', 'ी': 'i', 'ु': 'u', 'ू': 'u', 'े': 'e', 'ै': 'ai', 'ो': 'o', 'ौ': 'au', 'ृ': 'ri',
         'ॉ': 'o', 'ॅ': 'e'}
DIGITS = str.maketrans('०१२३४५६७८९', '0123456789')
DEV = re.compile(r'[ऀ-ॿ]')


def _units(word):
    """Syllable units: [consonant roman or '', vowel roman or None(=schwa) or '' (=virama), extra]."""
    for k, v in PRECOMPOSED.items():
        word = word.replace(k, v)
    units, i = [], 0
    while i < len(word):
        ch = word[i]
        if ch in CONS:
            c = CONS[ch]
            if i + 1 < len(word) and word[i + 1] == '़':
                c = NUKTA.get(ch, c); i += 1
            unit = [c, None, '']
            if i + 1 < len(word) and word[i + 1] in MATRA:
                unit[1] = MATRA[word[i + 1]]; i += 1
            elif i + 1 < len(word) and word[i + 1] == '्':
                unit[1] = ''; i += 1
            units.append(unit)
        elif ch in VOWEL:
            units.append(['', VOWEL[ch], ''])
        elif ch in 'ंँ':
            if units:
                units[-1][2] += 'n'
        elif ch == 'ः':
            if units:
                units[-1][2] += 'h'
        else:
            units.append([ch.translate(DIGITS), '', ''])
        i += 1
    return units


def romanize_word(word):
    if not DEV.search(word):
        return word
    units = _units(word)
    n = len(units)
    has_vowel = lambda u: u[1] not in ('', None) or (u[1] is None)
    # Hindi schwa syncope: drop the final schwa, then a medial schwa in V C _a C V.
    if n > 1 and units[-1][1] is None and units[-1][0] and not units[-1][2]:
        units[-1][1] = ''
    for i in range(1, n - 1):
        u, p, q = units[i], units[i - 1], units[i + 1]
        if u[1] is None and not u[2] and u[0] and p[1] != '' and q[0] and q[1] not in ('',):
            if i + 1 == n - 1 and q[1] == '':
                continue
            u[1] = ''
    out = ''.join(c + ('a' if v is None else v) + x for c, v, x in units)
    out = re.sub(r'n(?=[pbm])', 'm', out)
    # Vowel meeting a vowel the way Hinglish writes it: liye, banai, gaye.
    out = re.sub(r'ie$', 'iye', out)
    out = out.replace('aee', 'ai').replace('aae', 'aye')
    return out


def everyday_word(word):
    """One Hindi word the way people type it: kaam, teen, pehla, bada, wahi, gaye (romanize_word stays as it is: matching depends on it)."""
    if not DEV.search(word): return word
    for k, v in PRECOMPOSED.items(): word = word.replace(k, v)
    units, letters = _units(word), re.findall(r'[क-हळ]़?|[अ-औऑऍ]', word)
    if len(units) != len(letters): return romanize_word(word)
    for i, (unit, letter) in enumerate(zip(units, letters)):
        if letter in ('ड़', 'ढ़'): unit[0] = {'ड़': 'd', 'ढ़': 'dh'}[letter]
        elif letter == 'व' and unit[1] not in ('i', 'ai', ''): unit[0] = 'w'
        elif not unit[0] and i:                                  # a vowel letter after another vowel
            before = units[i - 1][1]
            unit[1] = {'ee': 'yi' if before is None else 'i', 'aa': 'a', 'oo': 'u', 'e': 'ye' if before in (None, 'a', 'i') else 'e'}.get(unit[1], unit[1])
        elif letter == 'ह' and i == 1 and unit[1] in (None, '') and units[0][1] is None and units[0][0]: units[0][1] = 'e'      # pehla, rehna
    n = len(units)
    if n == 2 and units[1][0] and units[1][1] is None and units[0][0]: units[0][1] = {'ा': 'aa', 'ी': 'ee', 'ू': 'oo'}.get(word[len(letters[0])], units[0][1])
    if n > 1 and units[-1][1] is None and units[-1][0] and not units[-1][2]: units[-1][1] = ''
    for i in range(1, n - 1):
        u, before, after = units[i], units[i - 1], units[i + 1]
        if u[1] is None and not u[2] and u[0] and before[1] != '' and after[0] and after[1] != '': u[1] = ''
    return re.sub(r'n(?=[pbm])', 'm', ''.join(c + ('a' if v is None else v) + x for c, v, x in units))


_LEARNED = None


def learned(word):
    """Spelling from our own list of everyday words (assets/language/hinglish_words.csv), or None."""
    global _LEARNED
    if _LEARNED is None:
        import csv
        from .runtime import ROOT
        try:
            with open(ROOT / 'assets/language/hinglish_words.csv', encoding='utf-8') as f: _LEARNED = {row['hindi']: row['roman'] for row in csv.DictReader(f)}
        except OSError: _LEARNED = {}
    for k, v in PRECOMPOSED.items(): word = word.replace(k, v)
    return _LEARNED.get(word)


def romanize(text):
    """Readable Hinglish: 'ये वीडियो कैसे बनाया' -> 'ye video kaise banaya'."""
    return re.sub(r'[ऀ-ॿ]+', lambda m: romanize_word(m.group(0)), text)


def key(word):
    """Spelling-independent comparison key for Devanagari, Roman Hinglish and English."""
    w = romanize(word).lower()
    w = re.sub(r'[^a-z0-9]', '', w)
    for a, b in (('aa', 'a'), ('ee', 'i'), ('oo', 'u'), ('ph', 'f'), ('w', 'v'), ('z', 'j'), ('q', 'k'), ('sh', 's'), ('ai', 'e'), ('au', 'o')):
        w = w.replace(a, b)
    return re.sub(r'(.)\1+', r'\1', w)


def align_script(script, words):
    """Give the user's own script text the speech timing of recognised words (global alignment).

    Matched script words take the recognised word's time; unmatched ones are placed between their matched
    neighbours by length. Returns (timed words, report)."""
    from rapidfuzz.fuzz import ratio
    tokens = script.split()
    if not tokens or not words:
        return [], {'matched': 0, 'script_words': len(tokens)}
    a, b = [key(t) for t in tokens], [key(w.text) for w in words]
    n, m = len(a), len(b)
    gap = -0.45
    score = [[0.0] * (m + 1) for _ in range(n + 1)]
    move = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        score[i][0], move[i][0] = gap * i, 1
    for j in range(1, m + 1):
        score[0][j], move[0][j] = gap * j, 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            sim = ratio(a[i - 1], b[j - 1]) / 100 if a[i - 1] and b[j - 1] else 0
            options = (score[i - 1][j - 1] + (sim * 2 - 1), score[i - 1][j] + gap, score[i][j - 1] + gap)
            k = max(range(3), key=lambda x: options[x])
            score[i][j], move[i][j] = options[k], k
    pairs, i, j = {}, n, m
    while i > 0 or j > 0:
        k = move[i][j] if i and j else (1 if i else 2)
        if k == 0:
            if ratio(a[i - 1], b[j - 1]) >= 55:
                pairs[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif k == 1:
            i -= 1
        else:
            j -= 1
    times = [None] * n
    for ti, wi in pairs.items():
        times[ti] = (words[wi].start, words[wi].end)
    # Fill unmatched runs between known neighbours, proportional to length.
    first, last = words[0].start, words[-1].end
    i = 0
    while i < n:
        if times[i]:
            i += 1; continue
        j = i
        while j < n and not times[j]:
            j += 1
        lo = times[i - 1][1] if i > 0 else first
        hi = times[j][0] if j < n else last
        if hi <= lo:
            hi = lo + 0.12 * (j - i)
        total = sum(len(t) for t in tokens[i:j]) or 1
        t = lo
        for k in range(i, j):
            d = (hi - lo) * len(tokens[k]) / total
            times[k] = (t, t + d); t += d
        i = j
    out, prev = [], 0.0
    for tok, (s, e) in zip(tokens, times):
        s = max(s, prev); e = max(e, s + 0.04)
        out.append(Word(tok, s, e)); prev = e
    return out, {'matched': len(pairs), 'script_words': n, 'speech_words': m}


# Common English words in Indian creator speech (Hinglish). ASR writes them in Devanagari;
# reels show them in English. Only confident matches are changed; Hindi words never are.
ENGLISH = '''about account actually add address ads after again agency ai album all alright amazing android animation app apple
application apply area art audio auto awesome back background bad bank basic battery beat best better big bio black blog
blue body bonus book boost boss box brand break budget bug business button buy camera cancel caption captions card care
career case cash center challenge change channel chat cheap check cinematic class clean clear click client clip close cloud
code color colour comment comments company complete completely computer confirm connect content contract control cool copy
correct cost course create creative creator credit cut daily dark data date davinci day deal delete demand design desktop
details device different digital direct discount document done double download drive drop easy edit editing editor effect
effects email end energy engine episode error event every example exclusive expert export extra face facebook fact fail
fast feature features feedback file files film filter final fire first fit fix focus folder follow followers font food
free friend full fun game gaming gift glow gold good google graphic graphics great green group grow growth guide gym
hack hard hardware hashtag head help high highlight hit home hook hot hour idea ideas image important income install
instagram internet intro issue item job join just keyboard kit laptop last late latest launch layer learn level license
life light like likes limit line link list live loading local lock login logo long look loop love mac magic main
manager market marketing master match media meeting member menu message method minute mobile mode model money monitor month
motion movie music name network new news next nice night note notification number offer office offline okay online only
open option order original output pack package page paid pan panel part partner pass password pause pay payment pc pen
people perfect person phone photo picture pin plan play player please plugin plugins plus point post power premiere premium
presets preset price private pro problem process product production profile project promo proper public quality question
quick ready real reel reels record red remove render report request reset result review right round rule run safe sale
save scene school screen script search season second secret section select sell send series server service session set
setting settings setup share shoot shop short shorts show simple single size skill skin slide slow small smart social
software solution song sorry sound special speed sponsor sport start status step stock stop store story strategy studio
style subscribe subscribers success super support switch system tab table target team tech technology template templates
test text thank thanks theme thing time timeline tip tips title today tool tools top topic total track trading training
transition transitions trend trending trick try tutorial type unlimited unlock unlocked update upload use user users
version video videos view views viral voice watch website week weekend welcome window windows work workflow world
wow youtube youtuber zoom'''.split()
ALIASES = {'यूज': 'use', 'यूज़': 'use', 'ओके': 'okay', 'ऑफ': 'of', 'एंड': 'and', 'वीडियो': 'video', 'वीडियोज': 'videos',
           'वीडियोज़': 'videos', 'ड्राइव': 'drive', 'प्रीमियर': 'Premiere', 'डाउनलोड': 'download', 'वर्जन': 'version',
           'वर्जंस': 'versions', 'वर्जेंस': 'versions', 'अनलॉक': 'unlock', 'अनलॉक्ड': 'unlocked', 'अनलॉक्ट': 'unlocked',
           'कंप्लीटली': 'completely', 'रील': 'reel', 'रील्स': 'reels', 'फ्री': 'free', 'कॉस्ट': 'cost', 'कोस्ट': 'cost',
           'लिंक': 'link', 'प्लगइन': 'plugin', 'प्लगइंस': 'plugins', 'टाइम': 'time', 'सेट': 'set', 'कट': 'cut', 'प्रो': 'pro',
           'गूगल': 'Google', 'यूट्यूब': 'YouTube', 'इंस्टाग्राम': 'Instagram', 'डेविंची': 'DaVinci', 'रिज़ॉल्व': 'Resolve',
           'रिजॉल्व': 'Resolve', 'एआई': 'AI', 'ऐप': 'app', 'ऐप्स': 'apps', 'फोन': 'phone', 'पैक': 'pack', 'पेक': 'pack',
           'कैमरा': 'camera', 'एडिट': 'edit', 'एडिटर': 'editor', 'सेल': 'sale', 'बेस्ट': 'best', 'स्टेप': 'step'}
ALIASES.update({
    'वर्ड':'word','वर्ड्स':'words',
    'टेक्निकल':'technical','टेकनिकल':'technical','टैक्निकल':'technical','टेक्निकली':'technically',
    'टेक्नोलॉजी':'technology','टेक्नॉलजी':'technology','ट्रांसक्रिप्शन':'transcription',
    'ट्रांसक्राइब':'transcribe','ट्रांसक्रिप्ट':'transcript','टाइपोग्राफी':'typography',
    'कीफ्रेम':'keyframe','कीफ्रेम्स':'keyframes','फ्रेमरेट':'framerate','रिजॉल्यूशन':'resolution',
    'टाइमलाइन':'timeline','टाइमलाइन्स':'timelines','एनिमेशन':'animation','एनीमेशन':'animation',
    'रिज़ॉल्यूशन':'resolution','कोडेक':'codec','बीटरेट':'bitrate','ग्राफिक्स':'graphics',
    'इंटरफेस':'interface','इन्स्पेक्टर':'Inspector','इंस्पेक्टर':'Inspector',
    'सिंक्रोनाइज':'synchronize','सिंक':'sync','ऑटोमेशन':'automation','फ्यूजन':'Fusion',
    'स्क्रिप्टिंग':'scripting','सिलेंस':'silence','टेम्पलेट':'template','टेम्पलेट्स':'templates',
    'कस्टमाइज':'customize','कस्टमाइज़':'customize','ऑप्टिमाइज':'optimize',
})
# 28 Nov 2026 real-reel QA: spellings the ASR actually produced for English loanwords.
ALIASES.update({
    'कम्प्लीटली':'completely','कम्पलीटली':'completely','कंपलीटली':'completely','कम्प्लीट':'complete','कंप्लीट':'complete',
    'सॉफ्टवेयर':'software','सॉफ्टवेर':'software','सफ्टवेयर':'software','सफ्टवेर':'software','सॉफ्टवेयर्स':'softwares',
    'सफ्ट्रेट':'software','सॉफ्ट्रेट':'software','इंस्टॉल':'install','इन्स्टॉल':'install','इंस्टाल':'install',
    'कमेंट':'comment','कमेंट्स':'comments','कॉमेंट':'comment','डिमांड':'demand','ड्राइव्स':'drives',
})
# 7 Dec 2026: short or irregular loanwords the fuzzy matcher cannot settle on its own (owner's reel complaints).
ALIASES.update({
    'अपडेटेड':'updated','अपडेट':'update','अपडेट्स':'updates','अपडेटिंग':'updating','सेव':'save','सेव्ड':'saved','सेविंग':'saving',
    'इमोजी':'emoji','इमोजीस':'emojis','फेवरिट':'favourite','फेवरेट':'favourite','फेवरिट्स':'favourites',
    'डाउनलोडेड':'downloaded','डाउनलोडिंग':'downloading','फॉलो':'follow','फॉलोअर्स':'followers','फॉलोइंग':'following',
    'शेयर':'share','शेयर्ड':'shared','शेयरिंग':'sharing','सब्सक्राइब':'subscribe','सब्सक्राइबर':'subscriber',
    'सब्सक्राइबर्स':'subscribers','लाइक':'like','लाइक्स':'likes','क्लाइंट':'client','क्लाइंट्स':'clients',
    'क्रिएटर':'creator','क्रिएटर्स':'creators','कॉन्टेंट':'content','कंटेंट':'content','रियल':'real','एडिटिंग':'editing',
    'अपलोड':'upload','अपलोडेड':'uploaded','रेंडर':'render','एक्सपोर्ट':'export','इम्पोर्ट':'import','इंपोर्ट':'import',
    'क्लिक':'click','ड्रैग':'drag','सेलेक्ट':'select','अप्लाई':'apply','चेंज':'change','एडजस्ट':'adjust','स्पीड':'speed',
    'कलर':'color','फॉन्ट':'font','साइज':'size','साइज़':'size','प्रीसेट':'preset','प्रीसेट्स':'presets','मोशन':'motion',
    'मोशंस':'motions','ट्रेंडिंग':'trending','रील':'reel','रील्स':'reels','पोस्ट':'post','स्टोरी':'story','चैनल':'channel',
    'प्रोजेक्ट':'project','प्रोजेक्ट्स':'projects','टेक्स्ट':'text','कैप्शन':'caption','कैप्शंस':'captions','इफेक्ट':'effect',
    'इफेक्ट्स':'effects','साउंड':'sound','म्यूजिक':'music','ऑडियो':'audio','क्लिप':'clip','क्लिप्स':'clips','लेयर':'layer',
})
# Standard Hinglish spellings for very common Hindi words (what creators actually type in reels).
COMMON_ROMAN = {'में':'mein','मैं':'main','मैंने':'maine','मेने':'maine','चाहिए':'chahiye','चाहिये':'chahiye',
                'चाहीए':'chahiye','चीए':'chahiye','चिए':'chahiye','चाइए':'chahiye','हूँ':'hoon','हूं':'hoon',
                'यह':'yeh','वह':'woh','क्यों':'kyun','क्यूँ':'kyun','क्यूं':'kyun','भी':'bhi','सब':'sab',
                'कुछ':'kuch','बहुत':'bahut','ज़रूरत':'zaroorat','जरूरत':'zaroorat','ऊपर':'upar','उपर':'upar'}
_NASAL_HALF = re.compile(r'[ङञणनम]्(?=[क-ह])')
BRAND_PAIRS = {('google', 'drive'): 'Drive', ('google', 'docs'): 'Docs', ('google', 'sheets'): 'Sheets',
               ('davinci', 'resolve'): 'Resolve', ('premiere', 'pro'): 'Pro', ('after', 'effects'): 'Effects',
               ('google', 'photos'): 'Photos', ('youtube', 'shorts'): 'Shorts'}


# ASR confusions that only one neighbour can settle (28 Nov real reel): word -> (fix, next words, previous words).
CONTEXT_FIXES = {
    'भेश': ('bhej', {'सकता', 'सकते', 'सकती', 'दूंगा', 'दूँगा', 'देंगे', 'दिया', 'दो', 'रहा'}, set()),
    'भेष': ('bhej', {'सकता', 'सकते', 'सकती', 'दूंगा', 'दूँगा', 'देंगे', 'दिया', 'दो', 'रहा'}, set()),
    'बाहर': ('baar', {'चाहो', 'चाहे', 'चाहिए'}, {'जितना', 'जितनी', 'कितनी', 'कितना', 'एक'}),
}


def _nasal_norm(word):
    """कम्प्लीटली and कंप्लीटली are the same spelling; compare them as anusvara."""
    return _NASAL_HALF.sub('ं', word)


_VOWELS = re.compile(r'[aeiouy]')


def _skeleton(k):
    # A leading vowel is dropped too: Devanagari 'अपडेटेड' starts with 'a' while English 'updated' starts with 'u'.
    return (k[:1] if k[:1] not in 'aeiouy' else '') + _VOWELS.sub('', k[1:])


def _en_key(word):
    w = word.lower()
    for a, b in (('ck', 'k'), ('c', 'k'), ('x', 'ks'), ('qu', 'kv'), ('tion', 'shan'), ('w', 'v'), ('ph', 'f')):
        w = w.replace(a, b)
    return key(w)


_EN_INDEX = None
# 7 Dec 2026 owner complaint: 'अपडेटेड' came out 'apdeted' because only 'update' was known. Extra common reel words,
# and every word is also tried with -s / -ed / -ing / -er endings so the plain list covers 'updated', 'saved', 'creators'.
ENGLISH_EXTRA = '''update updated updates updating save saved saving share shared sharing follow followed following follower followers
subscribe subscribed subscribing subscriber subscribers like liked likes liking comment commented creator creators create created
creating favourite favorite favorites emoji emojis edit edited editing editor render rendered rendering export exported
exporting import imported importing download downloaded downloading upload uploaded uploading install installed
installing preset presets project projects client clients content contents motion motions graphic graphics caption captions
subtitle subtitles audio sound effect effects music beat clip clips layer layers track tracks cut cuts trim trimmed
click clicked drag dragged drop dropped select selected apply applied change changed adjust adjusted adjusting
customize customized speed fast slow smooth sharp bright dark color colors grade grading feature features option options
setting settings button buttons slider sliders folder folders file files drive store sale offer price prices cheap
simple easy hard premium pro basic advanced manual manually automatic automatically trending viral views
reels reel post posted posting story stories channel channels'''.split()


def _english_forms():
    base = list(dict.fromkeys([*ENGLISH, *ENGLISH_EXTRA]))
    forms = list(base)
    for e in base:
        if len(e) < 4:
            continue
        forms += [e + 's', e + 'ed', e + 'er', e + 'ers', e + 'ing']
        if e.endswith('e'):
            forms += [e + 'd', e + 'r', e + 'rs', e[:-1] + 'ing']
        elif e.endswith('y'):
            forms += [e[:-1] + 'ies', e[:-1] + 'ied']
        elif len(e) >= 5 and e[-1] not in 'aeiouwxy' and e[-2] in 'aeiou' and e[-3] not in 'aeiou':
            forms += [e + e[-1] + 'ed', e + e[-1] + 'ing', e + e[-1] + 'er']
    return list(dict.fromkeys(forms))


def english_word(word):
    """'सॉफ्टवेयर' -> 'software' when confident, else None. Punctuation around the word is kept by the caller."""
    global _EN_INDEX
    from rapidfuzz.fuzz import ratio
    if not DEV.search(word):
        return None
    if word in ALIASES:
        return ALIASES[word]
    if _nasal_norm(word) in ALIASES:
        return ALIASES[_nasal_norm(word)]
    if _EN_INDEX is None:
        _EN_INDEX = [(e, _en_key(e), _skeleton(_en_key(e))) for e in _english_forms()]
    k = key(word)
    from .scenes import STOP
    if not k or word in STOP or romanize(word).lower() in STOP:
        return None
    sk = _skeleton(k)
    best, best_score = None, 0
    for e, ek, esk in _EN_INDEX:
        if ek[:1] != k[:1] and not (ek[:1] in 'kc' and k[:1] in 'kc') and not (ek[:1] in 'aeiou' and k[:1] in 'aeiou'):
            continue
        full = ratio(k, ek)
        # Same consonant skeleton (at least 3 consonants) and a close spelling; short words only via ALIASES.
        s = full if sk == esk and len(esk) >= 3 and full >= 75 else 0
        if s > best_score:
            best, best_score = e, s
    return best


def mixed(text):
    """Hindi stays in Devanagari, English words come back in English: 'ये सॉफ्टवेयर फ्री है' -> 'ये software free है'."""
    return re.sub(r'[ऀ-ॿ]+', lambda m: english_word(m.group(0)) or m.group(0), text)


# The Fast Hinglish model writes a book-style Roman ("chaahie", "yah"); creators write "chahiye", "yeh".
CASUAL_ROMAN = {
    'yah': 'yeh', 'vah': 'woh', 'yahaan': 'yahan', 'vahaan': 'wahan', 'chaahie': 'chahiye', 'chaahiye': 'chahiye',
    'lie': 'liye', 'mainne': 'maine', 'kuchh': 'kuch', 'saare': 'sare', 'vaala': 'wala', 'vaale': 'wale', 'vaali': 'wali',
    'sikhaaya': 'sikhaya', 'bataata': 'batata', 'bataaya': 'bataya', 'jaakar': 'jakar', 'jaenge': 'jayenge',
    'kaise': 'kaise', 'kyon': 'kyun', 'aapko': 'aapko', 'abhii': 'abhi', 'sabhii': 'sabhi', 'bhii': 'bhi',
}


def casual_roman(text):
    """Book-style Roman -> everyday Hinglish, keeping capitals: 'Yah chaahie' -> 'Yeh chahiye'."""
    def one(m):
        word = m.group(0)
        new = CASUAL_ROMAN.get(word.lower())
        if not new or new == word.lower():
            return word
        return new.capitalize() if word[:1].isupper() else new
    return re.sub(r"[A-Za-z]+", one, text)


PRODUCT_TERMS = ('DaVinci', 'Resolve', 'Premiere', 'CapCut', 'Photoshop', 'Illustrator', 'ChatGPT', 'YouTube', 'Instagram', 'Fusion')
# What the small bundled model hears instead of a product name; only fixed when the next word fits.
MISHEARD = {
    'division': ('DaVinci', ('resolve',)), 'devision': ('DaVinci', ('resolve',)), 'divinci': ('DaVinci', ('resolve',)),
    'devinci': ('DaVinci', ('resolve',)), 'davinchi': ('DaVinci', ('resolve',)), 'davinci': ('DaVinci', ('resolve', '')),
    'resolv': ('Resolve', ('',)), 'resolf': ('Resolve', ('',)),
}


def fix_product_names(words, vocabulary=()):
    """Repair product names the small model misheard ('Division Resolve' -> 'DaVinci Resolve') and snap near
    spellings of the user's Technical terms ('Capcat' -> 'CapCut'). Works on word objects with .text; returns new list."""
    import dataclasses, difflib
    terms = [t.strip() for t in (*PRODUCT_TERMS, *vocabulary) if t and t.strip() and ' ' not in t.strip()]
    out = []
    for i, w in enumerate(words):
        core = re.sub(r'[^A-Za-z]', '', w.text)
        low = core.lower()
        nxt = re.sub(r'[^A-Za-z]', '', words[i + 1].text).lower() if i + 1 < len(words) else ''
        new = None
        hit = MISHEARD.get(low)
        if hit and (nxt in hit[1] or nxt.startswith('resolve')):
            new = hit[0]
        elif len(low) >= 5 and not hit:
            best = max(terms, key=lambda t: difflib.SequenceMatcher(None, low, t.lower()).ratio(), default=None)
            if best and low != best.lower() and difflib.SequenceMatcher(None, low, best.lower()).ratio() >= 0.82:
                new = best
        if new and new != core:
            w = dataclasses.replace(w, text=w.text.replace(core, new, 1))
        out.append(w)
    return out


def hinglish(text, english=True):
    """Roman Hinglish with English loanwords restored: 'सॉफ्टवेयर डाउनलोड करो' -> 'software download karo'."""
    text = text.translate(str.maketrans('०१२३४५६७८९', '0123456789')).replace('॥', '.').replace('।', '.')
    def one(m):
        w = m.group(0)
        return COMMON_ROMAN.get(w) or learned(w) or (english and english_word(w)) or COMMON_ROMAN.get(_nasal_norm(w)) or everyday_word(w)
    return casual_roman(re.sub(r'[ऀ-ॿ]+', one, text))


def context_display(words, base):
    """Per-word display that also sees the previous word: 'Google drive' -> 'Google Drive',
    a stutter token '-एक' after 'एक' loses its stray hyphen. Returns display(word)."""
    table = {}
    prev = None
    words = list(words)
    for i, w in enumerate(words):
        shown = base(w)
        nxt = words[i + 1].text.strip('.,!?') if i + 1 < len(words) else ''
        before = words[i - 1].text.strip('.,!?') if i else ''
        fix = CONTEXT_FIXES.get(w.text.strip('.,!?'))
        if fix and (nxt in fix[1] or before in fix[2]):
            shown = re.sub(r'[\wऀ-ॿ]+', fix[0], shown, count=1)
        if prev is not None:
            if shown.startswith('-') and len(shown) > 1:
                shown = shown.lstrip('-')
            pair = (re.sub(r'\W', '', prev).lower(), re.sub(r'\W', '', shown).lower())
            if pair in BRAND_PAIRS:
                shown = re.sub(r'\w+', BRAND_PAIRS[pair], shown, count=1)
        table[(w.text, round(float(w.start), 3))] = shown
        prev = shown
    return lambda w: table.get((w.text, round(float(w.start), 3))) or base(w)


def extract_accents(script):
    """Script accent words (30 Nov): '*word*' marks a highlight. Returns (script without the stars, accent words).
    Only a whole token wrapped in stars counts, so maths like 2*3 and stray stars are left alone."""
    accents, tokens = [], []
    for token in (script or '').split():
        m = re.fullmatch(r'\*+([^*\s]+?)\*+([.,!?;:।]*)', token)
        if m:
            accents.append(m.group(1)); tokens.append(m.group(1) + m.group(2))
        else:
            tokens.append(token)
    return ' '.join(tokens), accents
