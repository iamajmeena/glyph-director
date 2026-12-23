"""Looks for free old pictures on Wikimedia Commons (name, size, licence, date): tools/old_photos.py "Mona Lisa 1911" "Louvre 1911" ... Use only public domain / CC0 / CC BY and write the source down."""
import ssl,certifi,sys,json,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
def q(s):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=s,gsrnamespace=6,gsrlimit=9,prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName|DateTimeOriginal'))
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'image-lookup/1.0'}),timeout=30,context=ssl.create_default_context(cafile=certifi.where()))); o=['## '+s]
    for p in d.get('query',{}).get('pages',{}).values():
        i=p['imageinfo'][0]; m=i.get('extmetadata',{}); o.append(f"{p['title'][5:]} | {i['width']}x{i['height']} | {m.get('LicenseShortName',{}).get('value','')} | {m.get('DateTimeOriginal',{}).get('value','')[:30]}")
    return '\n'.join(o)
with ThreadPoolExecutor(4) as p: print('\n'.join(p.map(q,sys.argv[1:])))
