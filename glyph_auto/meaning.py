"""What a spoken line means for the edit: 'bad' (something is wrong or lost), 'hit' (the line that has to land), 'good' (the answer, the result), or ''.
Only marked lines change the colour of the picture or get a shape; everything else stays plain. This is a word list for the app without an
assistant. The glyph-director skill reads the whole script and writes better marks into the edit file; those always win."""
import re

FEELS = ('', 'bad', 'hit', 'good')
BAD = set('''problem problems error errors issue issues offline delete deleted loss lost lose losing fail failed fails failure crash crashed corrupt corrupted missing wrong mistake mistakes
worst bad waste wasted scam fraud hack hacked danger dangerous warning risk broken stuck slow boring dead expensive penalty banned ban
galat galti galtiyan dikkat nuksan nuksaan bekaar bekar kharab khatam mushkil pareshan pareshani dhokha khatra ghatiya tension barbaad barbad band udd gayab
remove removed failing failure stop stopped stops useless fake lie lies trap debt poor sick pain disease injury reject rejected cancel cancelled lag lagging hang freeze frozen
blur blurry expired block blocked suspended theft stolen spam trash virus bug bugs struggle struggling confused fear addiction burnout quit
nuqsan problam dikkatein barbadi bimari bimar dard dar darr thak thakaan mehnga mehenga kachra jhooth jhootha jhooti chori fas phas phasa atak atka kamzor kangal karza karz ruk fail
समस्या गलत गलती दिक्कत नुकसान बेकार खराब ख़राब खत्म ख़त्म मुश्किल परेशान परेशानी धोखा खतरा ख़तरा बर्बाद बंद गायब डिलीट एरर प्रॉब्लम ऑफलाइन'''.split())
GOOD = set('''solution solutions solve solved fix fixed easy easily free best success win profit save saved growth perfect
recover recovered restore restored backup safe secure improve improved better faster smooth works working trick hack-free profit earn earned earning income gain healthy strong
result results achieve achieved unlock unlocked upgrade bonus discount
theek thik bach bacha bachao bachega wapas vapas milega milegi mast badhiya badiya shandar kamaya kamao tez sasta aaram
aasan asaan fayda faayda sahi behtar munafa kamaai jeet
समाधान हल आसान फायदा फ़ायदा सही बेहतर मुनाफा कमाई जीत सॉल्यूशन फ्री बेस्ट'''.split())
HIT = set('''secret viral never only always biggest double triple crore crores lakh lakhs million billion guarantee shocking truth
sirf asli raaz sach zindagi khatarnak
सिर्फ सिर्फ़ असली राज़ राज सच करोड़ लाख'''.split())
# word pairs that mean more than their words. The first list that fits decides; {} = up to two other words may stand between
PHRASES = (('bad', ('nahi ho', 'nahi chal', 'nahi kar pa', 'nahi aa', 'nahi mil', 'nahi khul', 'nahi dikh', 'nahi bacha', 'nahi rahega', 'nahi rahegi', 'ud gaya', 'ud gayi', 'ud gaye', 'ud jaega', 'chala gaya', 'chali gayi', 'kho gaya', 'kho gayi', 'kho diya',
                    'ho gaya band', 'band ho', 'mat karo', 'mat karna', 'kabhi mat', 'paisa doob', 'paise doob', 'not working', 'does not work', "doesn't work", "can't", 'cannot', 'stop doing', 'never do', 'too late', 'ran out', 'नहीं हो', 'नहीं चल', 'नहीं मिल', 'उड़ गया', 'चला गया', 'मत करो')),
           ('good', ('nahi hoga delete', 'ho jaega theek', 'theek ho', 'thik ho', 'ho jaega', 'mil gaya', 'mil gayi', 'bach gaya', 'bach gayi', 'kaam karega', 'no problem', 'no more', 'problem solved', 'ठीक हो', 'मिल गया', 'बच गया')),
           ('hit', ('kya aap', 'kya aapko', 'kya tum', 'pata hai', 'sabse bada', 'sabse badi', 'sabse zyada', 'sabse important', 'yaad rakhna', 'dhyan se', 'suno', 'did you know', 'most important', 'number one', 'क्या आप', 'सबसे बड़ा', 'याद रखना')))
ENDS = {'khatam', 'gayab', 'door', 'dur', 'chutkara', 'खत्म', 'ख़त्म', 'गायब', 'दूर'}                 # the end of something bad is good: "karza khatam", "dard door"
NOT = {'nahi', 'nahin', 'no', 'not', 'without', 'bina', 'zero', 'नहीं', 'बिना'}


def plain(word): return re.sub(r'^\W+|\W+$', '', str(word)).lower()


def reason(texts):
    """(mark, strength, why) of one line: phrases first ("nahi chal raha" is bad, "mil gaya" is good), then single words. "koi problem nahi" is not bad, and an answer to a problem is good."""
    words = [plain(t) for t in texts]; text = f" {' '.join(words)} "; denied = [w for w in words if w in NOT]; bad, good, hit = ([w for w in words if w in group] for group in (BAD, GOOD, HIT))
    if denied and bad: return 'good', .5, f'"{bad[0]}" is denied by "{denied[0]}"'
    over = [w for w in words if w in ENDS]; ill = [w for w in bad if w not in ENDS]
    if over and ill: return 'good', 1, f'"{ill[0]}" is over ("{over[0]}")'
    for kind, phrases in PHRASES:
        for phrase in phrases:
            if f' {phrase} ' in text or phrase.count(' ') and re.search(rf' {re.escape(phrase)}', text):
                if kind == 'good' and bad: continue                            # "delete ho jaega" stays bad
                return kind, 1.2 if kind != 'hit' else .8, f'"{phrase}"'
    if good and not denied: return 'good', len(good) + .5 * len(bad), f'"{good[0]}"'
    if bad: return 'bad', len(bad), f'"{bad[0]}"'
    if denied and good: return 'bad', .5, f'"{good[0]}" is denied by "{denied[0]}"'
    number = next((w for w in map(str, texts) if re.search(r'\d{2,}|\d+[%x]|[₹$]', w)), None)
    if hit or number: return 'hit', len(hit) + .5, f'"{hit[0] if hit else number}"'
    return '', 0, ''


def feel(texts): return reason(texts)[:2]


def marks(lines):
    """One mark per line for a whole talk. lines: [[text, ...]]. At most about one line in six per kind, never two different ones in a row:
    an effect that comes all the time means nothing."""
    found = [feel(line) for line in lines]
    out, most = [''] * len(lines), {'bad': max(1, len(lines) // 6), 'hit': max(1, len(lines) // 8), 'good': max(1, len(lines) // 8)}
    for i in sorted(range(len(lines)), key=lambda i: (-found[i][1], i)):
        kind = found[i][0]
        if not kind or not most[kind]: continue
        if any(0 <= n < len(lines) and out[n] and out[n] != kind for n in (i - 1, i + 1)): continue
        out[i] = kind; most[kind] -= 1
    return out
