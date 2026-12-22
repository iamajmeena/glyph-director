"""Pure-Python Ed25519 (RFC 8032) so the app can verify signed licences without
bundling a crypto library. The customer app only needs verify(); sign() and
secret_to_public() exist for the licence issuer tool and for tests.

Reference algorithm from RFC 8032 section 6 (public domain). Verification of one
signature takes a few milliseconds, which is fine for a licence check.
"""
import hashlib

_P = 2 ** 255 - 19
_D = -121665 * pow(121666, _P - 2, _P) % _P
_Q = 2 ** 252 + 27742317777372353535851937790883648493


def _sha512(data):
    return hashlib.sha512(data).digest()


def _inv(x):
    return pow(x, _P - 2, _P)


def _recover_x(y, sign):
    if y >= _P:
        return None
    x2 = (y * y - 1) * _inv(_D * y * y + 1) % _P
    if x2 == 0:
        return None if sign else 0
    x = pow(x2, (_P + 3) // 8, _P)
    if (x * x - x2) % _P != 0:
        x = x * pow(2, (_P - 1) // 4, _P) % _P
    if (x * x - x2) % _P != 0:
        return None
    if (x & 1) != sign:
        x = _P - x
    return x


_GY = 4 * _inv(5) % _P
_GX = _recover_x(_GY, 0)
_G = (_GX, _GY, 1, _GX * _GY % _P)


def _add(a, b):
    A = (a[1] - a[0]) * (b[1] - b[0]) % _P
    B = (a[1] + a[0]) * (b[1] + b[0]) % _P
    C = 2 * a[3] * b[3] * _D % _P
    D = 2 * a[2] * b[2] % _P
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _P, G * H % _P, F * G % _P, E * H % _P)


def _mul(s, point):
    result = (0, 1, 1, 0)
    while s > 0:
        if s & 1:
            result = _add(result, point)
        point = _add(point, point)
        s >>= 1
    return result


def _equal(a, b):
    if (a[0] * b[2] - b[0] * a[2]) % _P != 0:
        return False
    return (a[1] * b[2] - b[1] * a[2]) % _P == 0


def _compress(point):
    zinv = _inv(point[2])
    x = point[0] * zinv % _P
    y = point[1] * zinv % _P
    return int.to_bytes(y | ((x & 1) << 255), 32, 'little')


def _decompress(data):
    if len(data) != 32:
        return None
    y = int.from_bytes(data, 'little')
    sign = y >> 255
    y &= (1 << 255) - 1
    x = _recover_x(y, sign)
    if x is None:
        return None
    return (x, y, 1, x * y % _P)


def _expand(secret):
    h = _sha512(secret)
    a = int.from_bytes(h[:32], 'little')
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def secret_to_public(secret):
    if len(secret) != 32:
        raise ValueError('Ed25519 secret key must be 32 bytes')
    a, _ = _expand(secret)
    return _compress(_mul(a, _G))


def sign(secret, message):
    if len(secret) != 32:
        raise ValueError('Ed25519 secret key must be 32 bytes')
    a, prefix = _expand(secret)
    public = _compress(_mul(a, _G))
    r = int.from_bytes(_sha512(prefix + message), 'little') % _Q
    r_bytes = _compress(_mul(r, _G))
    h = int.from_bytes(_sha512(r_bytes + public + message), 'little') % _Q
    s = (r + h * a) % _Q
    return r_bytes + int.to_bytes(s, 32, 'little')


def verify(public, message, signature):
    """True only for a valid signature; any malformed input returns False."""
    try:
        if len(public) != 32 or len(signature) != 64:
            return False
        A = _decompress(public)
        r_bytes = signature[:32]
        R = _decompress(r_bytes)
        if A is None or R is None:
            return False
        s = int.from_bytes(signature[32:], 'little')
        if s >= _Q:
            return False
        h = int.from_bytes(_sha512(r_bytes + public + message), 'little') % _Q
        return _equal(_mul(s, _G), _add(R, _mul(h, A)))
    except (TypeError, ValueError):
        return False
