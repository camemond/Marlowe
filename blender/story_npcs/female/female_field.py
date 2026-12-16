"""Female body (16 Dec 2026, Cam: "Build a female body first"; designed by Claude, no reference).
Like Manny's Heavy key: not a new mesh but one shape, `female(co, s)`, laid on the rest pose of the body (Head), the hands
and every top and pants, so every approved piece fits it with no refitting. s = strength (preview: A .7, B 1.0).
What it does: shoulders in (the arms slide toward the body), slimmer arms and hands, a slimmer neck, a bust, a drawn-in
waist, a little more hip and seat. Nothing above the jaw or below the top of the thigh moves, so heads, hair, hats,
shoes and boots are untouched. The page also makes a female character a little shorter (scale)."""
import math
from mathutils import Vector
def _g(d2, s): return math.exp(-d2 / (2 * s * s))
def _cl(x, a=0., b=1.): return max(a, min(b, x))
def _sm(x): x = _cl(x); return x * x * (3 - 2 * x)
def female(co, s=1.):
    x, y, z = co; ax = abs(x); sg = 1 if x >= 0 else -1
    T = 1 - _sm((ax - .20) / .06)                       # torso (1) vs arm (0)
    # neck
    r = math.hypot(x, y - .009); n = _g((z - 1.49) ** 2, .03) * (1 - _sm((r - .09) / .03)); f = 1 - .07 * s * n
    x *= f; y = .009 + (y - .009) * f
    # bust
    if y < .02:
        b = _g((ax - .072) ** 2 + ((z - 1.285) * .9) ** 2, .048) * T
        y -= .030 * s * b * _cl((.02 - y) / .06)
    # waist
    kw = _g((z - 1.12) ** 2, .075) * T
    x *= 1 - .10 * s * kw; y = .005 + (y - .005) * (1 - .06 * s * kw)
    # hips and seat
    m = _sm((z - .80) / .06); kh = _g((z - .93) ** 2, .07) * m * T
    x *= 1 + .06 * s * kh
    if y > 0: y += .010 * s * kh * _cl(y / .05)
    # arms and hands slimmer, about the arm line
    a = _sm((ax - .24) / .08); f = 1 - .10 * s * a
    y = .01 + (y - .01) * f; z = 1.41 + (z - 1.41) * f
    # shoulders in: everything past the collar slides toward the body
    x -= sg * .018 * s * _sm((ax - .08) / .12) * _sm((z - 1.20) / .08)
    return Vector((x, y, z))
