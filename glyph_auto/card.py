"""The graphics card draws (Windows). begin() gives a skia context on a window nobody sees, or None: then the processor draws as before."""
import ctypes
import os
from ctypes import wintypes as w

_KEEP = []


def begin():
    if os.name != 'nt' or os.environ.get('GLYPH_CARD') == '0': return None
    try:
        import skia
        user, gdi, gl = ctypes.WinDLL('user32', use_last_error=True), ctypes.WinDLL('gdi32', use_last_error=True), ctypes.WinDLL('opengl32', use_last_error=True)
        user.CreateWindowExW.restype = w.HWND; user.CreateWindowExW.argtypes = [w.DWORD, w.LPCWSTR, w.LPCWSTR, w.DWORD] + [ctypes.c_int] * 4 + [w.HWND, w.HMENU, w.HINSTANCE, w.LPVOID]; user.GetDC.restype = w.HDC; user.GetDC.argtypes = [w.HWND]
        gl.wglCreateContext.restype = ctypes.c_void_p; gl.wglCreateContext.argtypes = [w.HDC]; gl.wglMakeCurrent.argtypes = [w.HDC, ctypes.c_void_p]; gdi.ChoosePixelFormat.argtypes = [w.HDC, ctypes.c_void_p]; gdi.SetPixelFormat.argtypes = [w.HDC, ctypes.c_int, ctypes.c_void_p]
        window = user.CreateWindowExW(0, 'STATIC', 'glyph', 0, 0, 0, 16, 16, None, None, None, None); dc = user.GetDC(window)
        kind = (ctypes.c_ubyte * 40)(); ctypes.memmove(kind, (ctypes.c_ushort * 2)(40, 1), 4); ctypes.memmove(ctypes.addressof(kind) + 4, (ctypes.c_uint * 1)(0x25), 4); kind[9] = 32; kind[16] = 8; kind[23] = 24; kind[24] = 8
        if not gdi.SetPixelFormat(dc, gdi.ChoosePixelFormat(dc, kind), kind): return None
        context = gl.wglCreateContext(dc)
        if not context or not gl.wglMakeCurrent(dc, context): return None
        gl.glGetString.restype = ctypes.c_char_p; name = gl.glGetString(0x1F01) or b''
        if b'GDI' in name: return None                                       # no real card: Windows' own slow stand-in
        card = skia.GrDirectContext.MakeGL()
        if card: card.setResourceCacheLimit(500 * 1024 * 1024); _KEEP.append((window, dc, context, name.decode(errors='replace')))
        return card
    except Exception: return None


def name(): return _KEEP[-1][3] if _KEEP else ''
