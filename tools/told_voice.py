"""A free Hindi voice for a story draft, with the time of every word: python tools/told_voice.py LINES.txt FOLDER  (needs `pip install edge-tts`; one line = one sentence). Writes v00.mp3 ... and lines.json for the story file."""
import asyncio, json, sys
from pathlib import Path


async def one(edge_tts, text, file, voice):
    more = {'boundary': 'WordBoundary'} if 'boundary' in edge_tts.Communicate.__init__.__code__.co_varnames else {}; words = []
    with open(file, 'wb') as out:
        async for m in edge_tts.Communicate(text, voice, rate='-4%', pitch='-8Hz', **more).stream():
            if m['type'] == 'audio': out.write(m['data'])
            elif m['type'] == 'WordBoundary': words.append([m['text'], m['offset'] / 1e7, (m['offset'] + m['duration']) / 1e7])
    return words


async def main(lines, folder, voice='hi-IN-MadhurNeural'):
    import edge_tts
    done = []
    for n, text in enumerate(v.strip() for v in Path(lines).read_text(encoding='utf-8').splitlines() if v.strip()):
        for go in range(5):                                                          # one after the other: several at once are refused
            try: words = await one(edge_tts, text, Path(folder) / f'v{n:02}.mp3', voice); break
            except Exception as wrong: print(n, go, type(wrong).__name__); await asyncio.sleep(1.5)
        else: raise SystemExit(f'No voice for line {n}')
        done.append({'voice': f'v{n:02}.mp3', 'words': words, 'text': text, 'gap': .45})
    (Path(folder) / 'lines.json').write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__': asyncio.run(main(*sys.argv[1:3]))
