"""Pieces of Sunny Pop: the colours of its glass letters and the sun behind the speaker."""
import math
from . import space as s

# base, light facets, dark facets
GLASS = {'glass': ((.945, .090, .945), (1, .56, 1), (.78, .0, .80)), 'glass_cyan': ((.050, .640, 1), (.42, .86, 1), (.02, .42, .96)), 'glass_blue': ((.060, .330, 1), (.22, .56, 1), (.02, .16, .86)),
         'glass_orange': ((1, .400, .010), (1, .62, .12), (.90, .24, .0)), 'glass_yellow': ((1, .840, .0), (1, .96, .36), (.95, .70, .0)), 'glass_violet': ((.52, .04, .72), (.96, .10, .22), (.24, .06, 1))}
GLOW = {'glass_yellow': .55, 'glass_violet': .30}


def draw_sun(canvas, piece, t, view, size, focus):
    """A flat yellow sun, larger than his head, its rays turn slowly."""
    import skia
    a = t - piece['start']; m = s._plane(piece, view, size) if 0 <= a and t < piece['end'] else None
    if m is None: return
    q = max(.02, s.back(a / .32)); r = piece['r'] * q; paint = skia.Paint(Color=s._colour((.975, .80, .04)), AntiAlias=True); canvas.save(); canvas.concat(m)
    canvas.drawCircle(0, 0, 1.5 * r, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial((0, 0), 1.5 * r, [s._colour((1, .85, .2), .45), s._colour((1, .85, .2), 0)], [.55, 1])))
    canvas.drawCircle(0, 0, .74 * r, paint); canvas.rotate(14 * a + 40 * (1 - s.far_out(a / .5)))
    for n in range(16): canvas.save(); canvas.rotate(360 * n / 16); path = skia.Path(); path.moveTo(-.105 * r, -.81 * r); path.lineTo(.105 * r, -.81 * r); path.lineTo(0, -1.0 * r); path.close(); canvas.drawPath(path, paint); canvas.restore()
    canvas.restore()


PIECES = {'sun': draw_sun}
