"""Draw Auto's captions without DaVinci Resolve: the real caption engine (.fuse Lua code) runs unchanged and only the few Fusion
classes it calls (Image, Shape, Matrix4, ImageChannel, fonts) are replaced by Skia/numpy stand-ins. Used by the preview on the
user's own video. Small differences to Resolve remain possible (anti-aliasing, blur softness, font hinting).
"""
import re, sys
from functools import lru_cache
from pathlib import Path
import lupa.luajit21 as lua
import numpy as np
import skia
import uharfbuzz as harfbuzz
from PIL import Image as Pil
from fontTools.ttLib import TTFont

from .runtime import ROOT

STYLES = ROOT / 'assets/glyph-library/caption-styles'
FUSE = ROOT / 'assets/auto-fuses/GlyphMotionsAuto_CaptionStyles.fuse'
SYSTEM = Path('C:/Windows/Fonts')


@lru_cache(maxsize=1)
def font_files():
    out = {}
    for path in [*sorted((STYLES / 'fonts').glob('*.[ot]tf')), SYSTEM / 'Nirmala.ttc', SYSTEM / 'Nirmala.ttf', SYSTEM / 'arialbd.ttf']:
        if not path.exists(): continue
        try:
            with TTFont(path, fontNumber=0, lazy=True) as font: names = font["name"]
        except Exception: continue
        for a, b in ((16, 17), (1, 2)):
            family, style = names.getDebugName(a), names.getDebugName(b)
            if family: out.setdefault((family.lower(), (style or 'Regular').lower().replace(' ', '')), path)
    return out


def scale_move(sx, sy, tx, ty):
    m = skia.Matrix(); m.setScaleTranslate(sx, sy, tx, ty); return m


class Shape_:
    def __init__(self, path=None): self.path = path or skia.Path()
    def AddRectangle(self, l, r, t, b, radius=0, steps=0):
        """Like Fusion: "top" must be the smaller number (Blackmagic's Example 5 Shapes.fuse). Given the other way round the corners
        turn outwards into horns, as real Resolve stills of 6 Dec 2026 show, so that mistake is drawn here too."""
        l, r, t, b, c = (v * 1000 for v in (l, r, t, b, radius))   # 1000: Skia dislikes tiny numbers
        if t <= b or not c:
            self.path.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, min(t, b), r, max(t, b)), c, c)); return
        p, k = self.path, c * 0.4477
        p.moveTo(l, t + c); p.cubicTo(l, t + k, l + k, t, l + c, t); p.lineTo(r - c, t); p.cubicTo(r - k, t, r, t + k, r, t + c)
        p.lineTo(r, b - c); p.cubicTo(r, b - k, r - k, b, r - c, b); p.lineTo(l + c, b); p.cubicTo(l + k, b, l, b - k, l, b - c); p.close()
    def MoveTo(self, x, y): self.path.moveTo(x * 1000, y * 1000)
    def LineTo(self, x, y): self.path.lineTo(x * 1000, y * 1000)
    def Close(self): self.path.close()
    def TransformOfShape(self, m):
        out = skia.Path(); self.path.transform(m.m, out); return Shape_(out)
    def OutlineOfShape(self, width, *_):
        paint = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=width * 1000, StrokeJoin=skia.Paint.kRound_Join)
        out = skia.Path(); paint.getFillPath(self.path, out); return Shape_(out)


class Matrix4_:
    def __init__(self): self.m = skia.Matrix()
    def Move(self, x, y, z): self.m.postTranslate(x * 1000, y * 1000)
    def Scale(self, x, y, z): self.m.postScale(x, y)
    def RotZ(self, degrees): self.m.postRotate(degrees)


class Metrics:
    """Stands for TextStyleFontMetrics: letter shapes are centred on their advance, word shapes start at x = 0."""
    def __init__(self, font):
        path = font_files().get((font[0].lower(), str(font[1] or 'Regular').lower().replace(' ', '')))
        if not path: raise ValueError('font not found')
        self.file = path; self.face = skia.Typeface.MakeFromFile(str(path)); self.upm = self.face.getUnitsPerEm()
        self.font = skia.Font(self.face, self.upm); self.font.setHinting(skia.FontHinting.kNone); self.font.setLinearMetrics(True)
        self.TextAscent, self.TextDescent, self.TextInternalLeading = 0.07, 0.01, 0
        self.Scale = self.upm / 0.8
    def glyph(self, cp): return self.face.unicharToGlyph(int(cp)) if cp < 0x10FFFF else 0
    def CharacterWidth(self, cp): return self.font.getWidths([self.glyph(cp)])[0] / self.upm * 0.08
    def GetCharacterShape(self, cp, _):
        path = self.font.getPath(self.glyph(cp)) or skia.Path(); half = self.CharacterWidth(cp) / 0.08 * self.upm / 2
        out = skia.Path(); path.transform(scale_move(1000, -1000, -half * 1000, 0), out); return Shape_(out)
    @lru_cache(maxsize=512)
    def shaped(self, text):
        """HarfBuzz shaping (Hindi conjuncts and matras): outline in font units, y up, and the advance."""
        font, buffer = harfbuzz.Font(harfbuzz.Face(self.file.read_bytes())), harfbuzz.Buffer()
        buffer.add_str(text); buffer.guess_segment_properties(); harfbuzz.shape(font, buffer)
        out, x = skia.Path(), 0
        for info, pos in zip(buffer.glyph_infos, buffer.glyph_positions):
            path = self.font.getPath(info.codepoint)
            if path: part = skia.Path(); path.transform(scale_move(1, -1, x + pos.x_offset, pos.y_offset), part); out.addPath(part)
            x += pos.x_advance
        return out, x
    def WordWidth(self, text, *_): return self.shaped(str(text))[1] / self.upm * 0.08
    def GetWordShape(self, text, *_):
        out = skia.Path(); self.shaped(str(text))[0].transform(scale_move(1000, 1000, 0, 0), out); return Shape_(out)


def soften(a, sigma):
    """Gaussian blur of the first two axes; wide blurs run on a smaller copy."""
    if sigma > 6 and min(a.shape[:2]) > 8:
        k = int(sigma // 3); h, w = a.shape[:2]; size = max(2, round(w / k)), max(2, round(h / k))
        small = np.dstack([np.asarray(Pil.fromarray(a[..., c]).resize(size, Pil.Resampling.BOX)) for c in range(a.shape[2])])
        small = soften(small, sigma * size[0] / w)
        return np.dstack([np.asarray(Pil.fromarray(small[..., c]).resize((w, h), Pil.Resampling.BICUBIC)) for c in range(a.shape[2])])
    reach = max(1, int(3.5 * sigma + .5)); taps = np.exp(-.5 * (np.arange(reach + 1) / max(sigma, 1e-6)) ** 2); taps = (taps / (taps[0] + 2 * taps[1:].sum())).astype(np.float32)
    for axis in (0, 1):
        n = a.shape[axis]; out = a * taps[0]
        for i in range(1, min(reach, n - 1) + 1):
            head, tail = [slice(None)] * 3, [slice(None)] * 3; head[axis], tail[axis] = slice(0, n - i), slice(i, n)
            out[tuple(head)] += a[tuple(tail)] * taps[i]; out[tuple(tail)] += a[tuple(head)] * taps[i]
        a = out
    return a


class Image_:
    def __init__(self, t):
        like = t['IMG_Like']; self.w = int(t['IMG_Width'] or like.w); self.h = int(t['IMG_Height'] or like.h)
        self.a = np.zeros((self.h, self.w, 4), np.float32)
    def like(self, a): out = object.__new__(Image_); out.w, out.h, out.a = self.w, self.h, a.astype(np.float32); return out
    def Clear(self): self.a[:] = 0
    def Gain(self, r, g, b, a): self.a *= np.array([r, g, b, a], np.float32)
    def Merge(self, fg, o):
        dx, dy = round((o['MO_XOffset'] - 0.5) * self.w), -round((o['MO_YOffset'] - 0.5) * self.h); f = fg.a; size = o['MO_XSize']
        if size != 1:                                      # grown about its centre, then moved
            sx, sy = (o['MO_XOffset'] - 0.5) * self.w, -(o['MO_YOffset'] - 0.5) * self.h
            m = (size, 0, sx + self.w / 2 * (1 - size)), (0, size, sy + self.h / 2 * (1 - size))
            back = (1 / size, 0, -m[0][2] / size, 0, 1 / size, -m[1][2] / size)
            f = np.dstack([np.asarray(Pil.fromarray(fg.a[..., c]).transform((self.w, self.h), Pil.Transform.AFFINE, back, Pil.Resampling.BILINEAR)) for c in range(4)])
        elif dx or dy:
            f = np.zeros_like(fg.a); H, W = f.shape[:2]
            f[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = fg.a[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
        self.a = f + self.a * (1 - f[..., 3:])
    def OMerge(self, patch, x, y):
        top = self.h - int(y) - patch.h; x = int(x)
        y0, y1, x0, x1 = max(0, top), min(self.h, top + patch.h), max(0, x), min(self.w, x + patch.w)
        if y1 > y0 and x1 > x0:
            f = patch.a[y0 - top:y1 - top, x0 - x:x1 - x]; self.a[y0:y1, x0:x1] = f + self.a[y0:y1, x0:x1] * (1 - f[..., 3:])
    def SetPixel(self, x, y, p): self.a[self.h - 1 - int(y), int(x)] = p
    def Resize(self, dst, o):
        how = {'Nearest': Pil.Resampling.NEAREST, 'Box': Pil.Resampling.BOX}.get(o['RSZ_Filter'], Pil.Resampling.BILINEAR)
        dst.a = np.dstack([np.asarray(Pil.fromarray(self.a[..., c]).resize((dst.w, dst.h), how)) for c in range(4)])
    def Blur(self, dst, o):
        ys, xs = np.nonzero(self.a[..., 3] > 0); dst.a = np.zeros_like(self.a)
        if not len(ys): return
        s = o['BLUR_XSize'] * self.w / 2; m = int(4 * s) + 2
        box = np.s_[max(0, ys.min() - m):ys.max() + m, max(0, xs.min() - m):xs.max() + m]
        dst.a[box] = soften(self.a[box], s)
    def ChannelOpOf(self, op, fg, table):
        out = np.empty_like(self.a)
        for i, c in enumerate('RGBA'):
            v = table[c]
            if isinstance(v, str): side, ch = v.split('.'); v = (fg if side == 'fg' else self).a[..., 'rgba'.index(ch)]
            mine = self.a[..., i]
            out[..., i] = v if op == 'Copy' else mine * v if op == 'Multiply' else mine - v if op == 'Subtract' else np.minimum(mine, v) if op == 'Min' else np.maximum(mine, v)
        return self.like(out)


class Channel:
    def __init__(self, img, _): self.img, self.shape = img, None
    def SetStyleFill(self, _): pass
    def ShapeFill(self, shape): self.shape = shape
    def PutToImage(self, _, style):
        img, W, H = self.img, self.img.w, self.img.h; path = skia.Path()
        self.shape.path.transform(scale_move(W / 1000, -W / 1000, 0, H), path)   # y is measured in frame widths
        b = path.computeTightBounds(); x0, y0, x1, y1 = max(0, int(b.left()) - 2), max(0, int(b.top()) - 2), min(W, int(b.right()) + 3), min(H, int(b.bottom()) + 3)
        if x1 <= x0 or y1 <= y0: return
        mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
        surface = skia.Surface.MakeRasterDirect(skia.ImageInfo.MakeA8(x1 - x0, y1 - y0), mask)
        surface.getCanvas().translate(-x0, -y0); surface.getCanvas().drawPath(path, skia.Paint(AntiAlias=True)); surface.flushAndSubmit()
        f = mask[..., None].astype(np.float32) / 255 * np.array(style['Color'], np.float32)
        area = img.a[y0:y1, x0:x1]; img.a[y0:y1, x0:x1] = f + area * (1 - f[..., 3:])


PRELUDE = '''
function FuRegisterClass() end
CT_Tool, SourceDepth = 0, 0
VALUES, INPUTS, RESULT = {}, {}, nil
self = { Comp = {} }
function self:AddInput(label, id, t)
	local input = { id = id, default = t.INP_Default, x = t.INP_DefaultX, y = t.INP_DefaultY }
	function input:GetValue()
		local v = VALUES[id]
		if id == "Position" then return v and { X = v[1], Y = v[2] } or { X = self.x, Y = self.y } end
		if id == "Backdrop" then return nil end
		if v == nil then v = self.default end
		return { Value = v }
	end
	INPUTS[id] = input
	return input
end
function self:BeginControlNest() end
function self:EndControlNest() end
function self:AddOutput() return { Set = function(_, req, img) RESULT = img end } end
Shape = function() return PY.Shape() end
Matrix4 = function() return PY.Matrix4() end
Image = function(t) return PY.Image(t) end
ImageChannel = function(i, q) return PY.Channel(i, q) end
FillStyle = function() return {} end
ChannelStyle = function() return {} end
Pixel = function(t) return PY.Pixel(t.R, t.G, t.B, t.A) end
TextStyleFont = function(f, s) return PY.Font(f, s) end
TextStyleFontMetrics = function(f) return PY.Metrics(f) end
function PREFS(w, h, fps, frames)
	self.Comp.GlobalStart, self.Comp.GlobalEnd = 0, frames - 1
	function self.Comp:GetPrefs(k) return ({ Width = w, Height = h, Rate = fps })[k:match("%a+$")] end
end
function REQ(frame)
	return { IsQuick = function() return false end, IsStampOnly = function() return false end, IsPreCalc = function() return false end,
		IsNoMotionBlur = function() return true end, GetTime = function() return frame end }
end
'''


class Engine:
    def __init__(self, width=1080, height=1920, fps=30, fuse=None):
        self.lua = L = lua.LuaRuntime(unpack_returned_tuples=True); self.errors = []
        g = L.globals()
        g.PY = L.table_from({'Shape': Shape_, 'Matrix4': Matrix4_, 'Image': Image_, 'Channel': Channel, 'Metrics': Metrics,
                             'Pixel': lambda r, g, b, a: lua.as_attrgetter((r, g, b, a)), 'Font': lambda f, s: lua.as_attrgetter((f, s))})
        L.execute(PRELUDE); g.print = lambda *a: self.errors.append(' '.join(map(str, a)))
        L.execute(fuse or FUSE.read_text(encoding='utf-8')); L.execute('Create()')
        self.size = (width, height, fps)
    def frame(self, values, frame, frames=120):
        L = self.lua; g = L.globals(); self.errors.clear()
        g.PREFS(*self.size, frames)
        g.VALUES = L.table_from({k: L.table_from(v) if isinstance(v, (list, tuple)) else v for k, v in values.items()})
        unknown = [k for k in values if g.INPUTS[k] is None]
        if unknown: raise KeyError('not an input of the engine: %s' % unknown)
        g.Process(g.REQ(frame))
        if self.errors: raise RuntimeError(self.errors[0])
        return g.RESULT.a


def style_values(key):
    """Engine inputs stored in a shipped title file."""
    text = (STYLES / (key + '.setting')).read_text(encoding='utf-8'); block = text[re.search(r'= Fuse\.Glyph(Style|Caption|Curve)Auto \{', text).start():]
    block = block[:block.index('ViewInfo')]; out = {}
    for name, value in re.findall(r'(\w+) = Input \{ Value = ("(?:[^"\\]|\\.)*"|\{[^}]*\}|[^,}\s]+)', block):
        value = value.strip()
        out[name] = (value[1:-1] if value[0] == '"' else tuple(float(v) for v in value.strip('{} ').split(',')) if value[0] == '{' else float(value))
    return out
