"""Compare authored Fusion state without treating evaluated expression caches as edits."""
import hashlib,re,json

TOKEN=re.compile(r'--[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|\[(=*)\[[\s\S]*?\]\1\]|[A-Za-z_][\w]*|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?|[^\s]',re.DOTALL)


def _canonical(tokens, path=()):
    """Sort explicit Lua map entries; preserve positional arrays and all authored values.

    Resolve reorders Tools and input metadata on project reload. Parse structure
    without executing Lua; only measured host bookkeeping fields are excluded.
    """
    result = []
    i = 0
    while i < len(tokens):
        if tokens[i] != '{':
            result.append(tokens[i]); i += 1; continue
        depth = 1; end = i + 1
        while end < len(tokens) and depth:
            if tokens[end] == '{': depth += 1
            elif tokens[end] == '}': depth -= 1
            end += 1
        if depth: raise ValueError('Unbalanced Fusion table')
        body = tokens[i + 1:end - 1]
        entries = []; start = 0; nesting = 0
        for j, token in enumerate(body):
            if token in ('{', '[', '('): nesting += 1
            elif token in ('}', ']', ')'): nesting -= 1
            elif token == ',' and nesting == 0:
                if j > start: entries.append(body[start:j])
                start = j + 1
        if start < len(body): entries.append(body[start:])
        mapped = all(len(e) >= 3 and (e[1] == '=' or
            (e[0] == '[' and ']' in e and e.index(']') + 1 < len(e) and e[e.index(']') + 1] == '=')) for e in entries)
        values = []
        if mapped:
            for entry in entries:
                eq = 1 if entry[1] == '=' else entry.index(']') + 1
                key = entry[0] if eq == 1 else ''.join(entry[:eq])
                if not path and key in ('CurrentTime', 'CurrentID', 'GlobalRange'):
                    continue
                if path[-3:] == ('Prefs', 'Comp', 'Unsorted') and key == 'GlobalEnd':
                    continue
                if path[-2:] == ('GMA_Clear', 'Inputs') and key == 'GlobalOut':
                    continue
                values.append((key, entry[:eq + 1] + _canonical(entry[eq + 1:], path + (key,))))
            values.sort(key=lambda pair: pair[0])
            nested = [value for _, value in values]
        else:
            nested = [_canonical(entry, path) for entry in entries]
        result.append('{')
        for index, entry in enumerate(nested):
            if index: result.append(',')
            result.extend(entry)
        result.append('}')
        i = end
    return result

def reopened_fingerprint(source):
    """Fingerprint with the length Resolve stretches on reopening put back.

    After a project is reopened the comp's GlobalRange grows (18 -> 14399) and generator tools' GlobalOut
    follows it. Only values equal to that grown end are mapped back to the clip's own RenderRange end.
    """
    ranges = [re.search(name + r'\s*=\s*\{\s*[\d.]+\s*,\s*([\d.]+)', source) for name in ('RenderRange', 'GlobalRange')]
    if not all(ranges):
        return fingerprint(source)
    clip, grown = (match.group(1) for match in ranges)
    return fingerprint(re.sub(r'(GlobalOut\s*=\s*Input\s*\{\s*Value\s*=\s*)' + re.escape(grown) + r'(?![\d.])',
                              lambda m: m.group(1) + clip, source))


def fingerprint(source):
    tokens=[m.group(0) for m in TOKEN.finditer(source) if not m.group(0).startswith('--')]
    for i in range(len(tokens)-4):
        if tokens[i:i+4]==['[','"ResolveCaches:"',']','='] and tokens[i+4].startswith('"'):
            tokens[i+4]='"<resolve-runtime-cache>"'
    remove=set()
    for index,token in enumerate(tokens[:-1]):
        if token!='Input' or tokens[index+1]!='{':continue
        depth=0;end=None
        for pos in range(index+1,len(tokens)):
            if tokens[pos]=='{':depth+=1
            elif tokens[pos]=='}':
                depth-=1
                if depth==0:end=pos;break
        if end is None:raise ValueError('Unbalanced Fusion input')
        body=tokens[index+2:end]
        # Strictly limit normalization to the measured scalar expression-cache form.
        # Text values, source links, keyframes and non-expression controls stay significant.
        quoted=r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\''
        expr=re.fullmatch(r'(?:Value = (?:(?P<num>[+-]? ?[\d.eE+-]+)|(?P<text>'+quoted+r')) , )?Expression = (?P<expression>'+quoted+r')(?: ,)?', ' '.join(body))
        font_cache=expr and expr.group('text') and index>=2 and tokens[index-2] in ('Font','Style') and (
            '.BaseFont' in expr.group('expression') or '.BaseStyle' in expr.group('expression'))
        if expr and (expr.group('num') or font_cache) and body[:2]==['Value','=']:
            comma=body.index(',')
            remove.update(range(index+2,index+2+comma+1))
    normalized=[token for i,token in enumerate(tokens) if i not in remove]
    normalized=[token for i,token in enumerate(normalized) if not (token==',' and i+1<len(normalized) and normalized[i+1]=='}')]
    return hashlib.sha256(json.dumps(_canonical(normalized),ensure_ascii=False,separators=(',',':')).encode('utf-8')).hexdigest()
