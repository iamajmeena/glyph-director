"""Real pictures made ready for a reel: a logo on a glass card, a piece of a screenshot."""


PLATES = {'amber': ('#FFB52E', '#F07C00'), 'red': ('#EE2B31', '#7A0A10'), 'neon': ('#EDFF3A', '#A6C400'), 'orbit': ('#7CC0F2', '#2F6E9E')}          # others: from the accent of the style


def colours(style):
    """(light, dark, ink) of a logo plate in this style."""
    from .mixing import EDITS
    accent = EDITS.get(style, {}).get('accent') or '#FFB52E'; rgb = [int(accent[i:i + 2], 16) for i in (1, 3, 5)]; a, b = PLATES.get(style, (accent, '#' + ''.join(f'{round(v * .55):02X}' for v in rgb)))
    lights = [sum(int(c[i:i + 2], 16) * k for i, k in ((1, .3), (3, .59), (5, .11))) for c in (a, b)]; return a, b, (16, 18, 4) if sum(lights) / 2 > 185 else (255, 255, 255)


MARKS = {}                                                                      # logo card -> the logo file it was made from


def mark(file):
    """The logo alone, white, as a picture for skia."""
    import tempfile
    from pathlib import Path
    from .space import _image
    target = Path(tempfile.gettempdir()) / 'glyph-reel-cards' / (Path(file).stem + '_mark.png'); target.parent.mkdir(exist_ok=True)
    if not target.is_file(): card(file, target, plate=False)
    return _image(target.as_posix())


def dress(edit):
    """A picture given as {'logo': file} gets its plate in the colours of the style of this edit: change the style and the logo changes with it."""
    import hashlib, os, tempfile
    from pathlib import Path
    for line in edit['lines']:
        for picture in line.get('pictures', ()):
            if not picture.get('logo') or not Path(picture['logo']).is_file(): continue
            a, b, ink = colours(edit.get('style')); name = hashlib.sha1(f"{picture['logo']}{os.path.getmtime(picture['logo'])}{a}{b}{ink}".encode()).hexdigest()[:16]; folder = Path(tempfile.gettempdir()) / 'glyph-reel-cards'; folder.mkdir(exist_ok=True); target = folder / (name + '.png')
            if not target.is_file(): card(picture['logo'], target, (a, b), ink=ink)
            picture['file'] = target.as_posix(); MARKS[picture['file']] = picture['logo']
    return edit


def opaque(file):
    """A picture that fills its rectangle (a screenshot, a photo), not a cut-out thing: it gets a thin rim in the colour of the style."""
    from PIL import Image
    try:
        with Image.open(file) as image:
            if 'transparency' in image.info: image = image.convert('RGBA')          # a logo saved with a palette
            if 'A' not in image.getbands(): return True
            alpha = image.getchannel('A'); w, h = image.size; return all(alpha.getpixel(p) > 245 for p in ((w // 2, 2), (w // 2, h - 3), (2, h // 2), (w - 3, h // 2))) and sum(alpha.resize((32, 32)).getdata()) > .85 * 255 * 1024          # a logo can touch all four sides and still be a cut-out thing
    except OSError: return False


def card(file, target, colour=('#FFB52E', '#F07C00'), size=(620, 540), ink=(255, 255, 255), plate=True):
    """A real logo in one colour on a glass card (plate=False: the logo alone). file: SVG with one path, or a PNG with transparency."""
    import numpy as np, re, skia
    from fontTools.pens.basePen import BasePen
    from fontTools.svgLib.path import parse_path
    from pathlib import Path
    from PIL import Image, ImageDraw
    bare = not plate; W, H = size; ys, xs = np.mgrid[0:H, 0:W]; p = ((xs / W) * .5 + (ys / H) * .5)[..., None]
    a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) for c in colour); light = np.exp(-((xs / W - .25) ** 2 + (ys / H - .1) ** 2) / .12)[..., None] * 45
    plate = Image.fromarray(np.clip(a + (b - a) * p + light, 0, 255).astype(np.uint8)).convert('RGBA'); mask = Image.new('L', (W * 2, H * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 2 * W - 1, 2 * H - 1), 110, fill=235); plate.putalpha(mask.resize(size, Image.Resampling.LANCZOS))
    if str(file).lower().endswith('.svg'):
        surface = skia.Surface(480, 480); canvas = surface.getCanvas(); canvas.clear(0); path = skia.Path()
        class Pen(BasePen):
            def _moveTo(self, a): path.moveTo(*a)
            def _lineTo(self, a): path.lineTo(*a)
            def _curveToOne(self, a, b, c): path.cubicTo(*a, *b, *c)
            def _closePath(self): path.close()
        pen = Pen(None)
        for d in re.findall(r'<path[^>]* d="([^"]+)"', Path(file).read_text(encoding='utf-8')): parse_path(d, pen)
        bounds = path.getBounds(); k = 470 / max(bounds.width(), bounds.height()); canvas.translate(240 - k * bounds.centerX(), 240 - k * bounds.centerY()); canvas.scale(k, k)
        canvas.drawPath(path, skia.Paint(Color=skia.ColorBLACK, AntiAlias=True)); shape = Image.fromarray(surface.makeImageSnapshot().toarray()[..., 3])
    else: shape = Image.open(file).convert('RGBA').getchannel('A')
    if bare: alone = Image.new('RGBA', shape.size, (*ink, 0)); alone.putalpha(shape); alone.crop(alone.getbbox()).save(target); return target
    shape.thumbnail((int(W * .5), int(H * .55))); plate.paste((*ink, 255), ((W - shape.width) // 2, (H - shape.height) // 2), shape); plate.save(target); return target


def screen(file, box, target, wide=900):
    """A piece of a real screenshot as a card with round corners. box: shares of the picture."""
    from PIL import Image, ImageDraw
    image = Image.open(file).convert('RGB'); w, h = image.size; cut = image.crop([round(v * s) for v, s in zip(box, (w, h, w, h))]); cut = cut.resize((wide, round(wide * cut.height / cut.width)), Image.Resampling.LANCZOS).convert('RGBA')
    mask = Image.new('L', (cut.width * 2, cut.height * 2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, mask.width - 1, mask.height - 1), 56, fill=255); cut.putalpha(mask.resize(cut.size, Image.Resampling.LANCZOS)); cut.save(target); return target
