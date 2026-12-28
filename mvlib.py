"""Core vector drawing / compositing library for the animated MV.
All design coordinates are in 1280x720 space; canvas supersamples 2x.
"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

W, H = 1280, 720
SS = 2
FPS = 30
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
F_MAIN = os.path.join(FONT_DIR, "ZCOOLQingKeHuangYou-Regular.ttf")
F_SOFT = os.path.join(FONT_DIR, "ZCOOLKuaiLe-Regular.ttf")
F_SANS = "/System/Library/Fonts/Hiragino Sans GB.ttc"

# ---------------------------------------------------------------- math utils
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def lerp(a, b, t):
    return a + (b - a) * t

def inv(a, b, x):
    return clamp((x - a) / (b - a)) if b != a else 0.0

def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)

def smooth2(t):
    t = clamp(t)
    return t * t * t * (t * (t * 6 - 15) + 10)

def ease_in(t, p=2):
    return clamp(t) ** p

def ease_out(t, p=2):
    return 1 - (1 - clamp(t)) ** p

def ease_in_out(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2

def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1

def ease_out_elastic(t, p=0.35):
    t = clamp(t)
    if t in (0.0, 1.0):
        return t
    return 2 ** (-10 * t) * math.sin((t - p / 4) * (2 * math.pi) / p) + 1

def ease_in_back(t, s=1.70158):
    t = clamp(t)
    return t * t * ((s + 1) * t - s)

def spring(t, freq=3.0, damp=6.0):
    """0->1 overshoot spring."""
    t = clamp(t)
    if t >= 1:
        return 1.0
    return 1 - math.exp(-damp * t) * math.cos(freq * math.pi * t)

def pulse(t, period, decay=6.0):
    """beat pulse 1->0."""
    x = (t % period) / period
    return math.exp(-decay * x)

def hexrgb(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

def mix(c1, c2, t):
    if isinstance(c1, str):
        c1 = hexrgb(c1)
    if isinstance(c2, str):
        c2 = hexrgb(c2)
    t = clamp(t)
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))

def lighten(c, t):
    return mix(c, (255, 255, 255), t)

def darken(c, t):
    return mix(c, (0, 0, 0), t)

def rgba(c, a):
    if isinstance(c, str):
        c = hexrgb(c)
    return (c[0], c[1], c[2], int(clamp(a, 0, 1) * 255))

def shade(c, f):
    if isinstance(c, str):
        c = hexrgb(c)
    return tuple(int(clamp(v * f, 0, 255)) for v in c)

def rot_pt(x, y, ang):
    ca, sa = math.cos(ang), math.sin(ang)
    return x * ca - y * sa, x * sa + y * ca

def catmull(pts, samples=16, closed=False):
    """Catmull-Rom spline through pts -> dense points."""
    p = list(pts)
    if closed:
        p = [pts[-1]] + list(pts) + [pts[0], pts[1]]
    else:
        p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(len(p) - 3):
        p0, p1, p2, p3 = p[i], p[i + 1], p[i + 2], p[i + 3]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t +
                       (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 +
                       (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t +
                       (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 +
                       (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not closed:
        out.append(tuple(pts[-1]))
    return out

def blob(cx, cy, rx, ry, seed, n=28, wob=0.12, t=0.0, freq=1.0):
    rnd = random.Random(seed)
    ph = [rnd.random() * 6.28 for _ in range(3)]
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1 + wob * (0.6 * math.sin(a * 3 + ph[0] + t * freq) +
                       0.4 * math.sin(a * 5 + ph[1] - t * freq * 0.7))
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    return pts

# ---------------------------------------------------------------- camera
class Cam:
    def __init__(self, cx=W / 2, cy=H / 2, z=1.0, rot=0.0, sx=0.0, sy=0.0):
        self.cx, self.cy, self.z, self.rot = cx, cy, max(0.02, z), rot
        self.sx, self.sy = sx, sy

    def pt(self, x, y):
        x -= self.cx
        y -= self.cy
        z = self.z
        if self.rot:
            x, y = rot_pt(x, y, self.rot)
        return x * z + W / 2 + self.sx, y * z + H / 2 + self.sy

    def scale(self, v):
        return v * self.z

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, ss=SS, bg=(255, 255, 255)):
        self.ss = ss
        self.w, self.h = W, H
        self.im = Image.new("RGB", (int(W * ss), int(H * ss)), bg)
        self.d = ImageDraw.Draw(self.im, "RGBA")
        self.cam = None
        self._gcam = Cam()

    # -- transforms
    def set_cam(self, cam):
        self.cam = cam

    def clear_cam(self):
        self.cam = None

    def _pt(self, x, y):
        if self.cam is not None:
            x, y = self.cam.pt(x, y)
        return (x * self.ss, y * self.ss)

    def _z(self):
        return self.cam.z if self.cam is not None else 1.0

    def sw(self, w):
        return max(1, int(round(w * self.ss * self._z())))

    # -- shapes
    def poly(self, pts, fill=None, outline=None, ow=0.0):
        if len(pts) < 3:
            return
        P = [self._pt(x, y) for x, y in pts]
        if outline is not None and ow > 0:
            wpx = self.sw(ow * 2)
            if wpx > 0:
                self.d.line(P + [P[0]], fill=outline, width=wpx, joint="curve")
        if fill is not None:
            self.d.polygon(P, fill=fill)

    def shape(self, pts, fill=None, outline=None, ow=0.0, glow=None, glow_w=0.0):
        if glow is not None and glow_w > 0:
            self.d.line([self._pt(x, y) for x, y in pts] +
                        [self._pt(*pts[0])], fill=glow, width=self.sw(glow_w),
                        joint="curve")
        self.poly(pts, fill=fill, outline=outline, ow=ow)

    def line(self, pts, color, width=2.0, caps=True):
        P = [self._pt(x, y) for x, y in pts]
        w = self.sw(width)
        if len(P) >= 2:
            self.d.line(P, fill=color, width=w, joint="curve")
        if caps and len(P) >= 2:
            r = width / 2
            for x, y in (pts[0], pts[-1]):
                self.ellipse(x, y, r, r, fill=color)

    def ellipse(self, cx, cy, rx, ry, rot=0.0, fill=None, outline=None, ow=0.0):
        if rot:
            pts = []
            for i in range(48):
                a = 2 * math.pi * i / 48
                x, y = math.cos(a) * rx, math.sin(a) * ry
                x, y = rot_pt(x, y, rot)
                pts.append((cx + x, cy + y))
            self.poly(pts, fill=fill, outline=outline, ow=ow)
            return
        c = self._pt(cx, cy)
        rxs = rx * self.ss * self._z()
        rys = ry * self.ss * self._z()
        if outline is not None and ow > 0:
            wo = self.sw(ow * 2)
            self.d.ellipse([c[0] - rxs - wo / 2, c[1] - rys - wo / 2,
                            c[0] + rxs + wo / 2, c[1] + rys + wo / 2],
                           fill=outline)
        if fill is not None:
            self.d.ellipse([c[0] - rxs, c[1] - rys, c[0] + rxs, c[1] + rys], fill=fill)

    def circle(self, cx, cy, r, **kw):
        self.ellipse(cx, cy, r, r, **kw)

    def capsule(self, p0, p1, r, fill=None, outline=None, ow=0.0):
        x0, y0 = p0
        x1, y1 = p1
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-6:
            self.circle(x0, y0, r, fill=fill, outline=outline, ow=ow)
            return
        nx, ny = -dy / L * r, dx / L * r
        pts = [(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
               (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]
        self.poly(pts, fill=fill, outline=outline, ow=ow)
        self.circle(x0, y0, r, fill=fill, outline=outline, ow=ow)
        self.circle(x1, y1, r, fill=fill, outline=outline, ow=ow)

    def rounded(self, x0, y0, x1, y1, r, fill=None, outline=None, ow=0.0):
        r = min(r, abs(x1 - x0) / 2, abs(y1 - y0) / 2)
        pts = []
        for cx, cy, a0 in ((x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0),
                           (x0 + r, y1 - r, math.pi / 2), (x0 + r, y0 + r, math.pi)):
            for i in range(7):
                a = a0 + i * (math.pi / 2) / 6
                pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        self.poly(pts, fill=fill, outline=outline, ow=ow)

    # -- gradients (screen space, camera-independent)
    def gradient(self, stops, vertical=True, diag=0.0, alpha=1.0, y0=0, y1=H):
        """stops: list of (pos, '#hex')."""
        sw, sh = 160, 90
        yy = np.linspace(0, 1, sh, dtype=np.float32)[:, None]
        if diag:
            xx = np.linspace(0, 1, sw, dtype=np.float32)[None, :]
            t = np.clip(yy * (1 - abs(diag)) + np.abs(diag) * (xx if diag > 0 else 1 - xx), 0, 1)
        else:
            t = np.repeat(yy, sw, axis=1)
        arr = np.zeros((sh, sw, 4), dtype=np.float32)
        cols = [(p, hexrgb(c) if isinstance(c, str) else c) for p, c in stops]
        for i in range(len(cols) - 1):
            p0, c0 = cols[i]
            p1, c1 = cols[i + 1]
            m = (t >= p0) & (t <= p1)
            f = np.clip((t - p0) / max(1e-6, p1 - p0), 0, 1)
            for k in range(3):
                arr[:, :, k] = np.where(m, c0[k] + (c1[k] - c0[k]) * f, arr[:, :, k])
        arr[:, :, 0] = np.where(t < cols[0][0], cols[0][1][0], arr[:, :, 0])
        arr[:, :, 1] = np.where(t < cols[0][0], cols[0][1][1], arr[:, :, 1])
        arr[:, :, 2] = np.where(t < cols[0][0], cols[0][1][2], arr[:, :, 2])
        arr[:, :, 0] = np.where(t > cols[-1][0], cols[-1][1][0], arr[:, :, 0])
        arr[:, :, 1] = np.where(t > cols[-1][0], cols[-1][1][1], arr[:, :, 1])
        arr[:, :, 2] = np.where(t > cols[-1][0], cols[-1][1][2], arr[:, :, 2])
        arr[:, :, 3] = 255 * alpha
        # dither to kill banding
        n = np.random.default_rng(7).normal(0, 1.6, (sh, sw, 1)).astype(np.float32)
        arr[:, :, :3] = np.clip(arr[:, :, :3] + n, 0, 255)
        im = Image.fromarray(arr.astype(np.uint8), "RGBA").resize(
            (int(W * self.ss), int(H * self.ss)), Image.BICUBIC).convert("RGB")
        self.im.paste(im, (0, 0))

    def radial_glow(self, cx, cy, r, color, a=0.5, steps=7):
        for i in range(steps, 0, -1):
            f = i / steps
            self.circle(cx, cy, r * f, fill=rgba(color, a * (1 - f) ** 1.5 * 0.9))

    # -- text
    _fonts = {}
    @classmethod
    def font(cls, path, size):
        key = (path, int(size))
        if key not in cls._fonts:
            cls._fonts[key] = ImageFont.truetype(path, int(size))
        return cls._fonts[key]

    def text(self, x, y, s, size, fill, font=F_MAIN, outline=None, ow=0.0,
             anchor="mm", shadow=None, shadow_off=(0.0, 0.0), alpha=1.0, rot=0.0):
        f = self.font(font, size * self.ss)
        if rot:
            # render to temp and rotate
            pad = int(size * 2 * self.ss)
            tmp = Image.new("RGBA", (pad * 2, pad * 2), (0, 0, 0, 0))
            td = ImageDraw.Draw(tmp)
            td.text((pad, pad), s, font=f, fill=fill, anchor="mm",
                    stroke_width=int(ow * self.ss), stroke_fill=outline)
            tmp = tmp.rotate(-math.degrees(rot), resample=Image.BICUBIC, expand=False)
            p = self._pt(x, y)
            self.im.paste(tmp.convert("RGB"), (int(p[0] - pad), int(p[1] - pad)),
                          tmp.getchannel("A"))
            return
        p = self._pt(x, y)
        if shadow is not None:
            off = shadow_off
            self.d.text((p[0] + off[0] * self.ss, p[1] + off[1] * self.ss), s,
                        font=f, fill=shadow, anchor=anchor,
                        stroke_width=int(ow * self.ss), stroke_fill=shadow)
        self.d.text(p, s, font=f, fill=fill, anchor=anchor,
                    stroke_width=int(ow * self.ss),
                    stroke_fill=outline if outline is not None else None)

    def text_width(self, s, size, font=F_MAIN):
        return self.font(font, size * self.ss).getlength(s) / self.ss

    # -- compositing
    def paste(self, im, x, y, angle=0, scale=1.0, alpha=1.0, anchor="center"):
        p = self._pt(x, y)
        z = self._z()
        if scale != 1.0 or z != 1.0:
            s = scale * z
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                           Image.LANCZOS)
        if angle:
            im = im.rotate(-math.degrees(angle), resample=Image.BICUBIC, expand=True)
        if alpha < 1.0:
            a = im.getchannel("A").point(lambda v: int(v * alpha))
            im.putalpha(a)
        ax, ay = im.width / 2, im.height / 2
        if anchor == "bottom":
            ay = im.height
        elif anchor == "top":
            ay = 0
        elif anchor == "left":
            ax = 0
        self.im.paste(im.convert("RGB"), (int(p[0] - ax), int(p[1] - ay)), im.getchannel("A"))

    def out_rgb(self):
        return self.im

    def down(self):
        return self.im.resize((W, H), Image.LANCZOS)

    def blurred(self, r):
        return self.im.filter(ImageFilter.GaussianBlur(r * self.ss))


def layer():
    return Canvas()


def bloom(src, thresh=170, radius=18, gain=0.55, tint=None):
    """Extract bright areas, blur, return additive RGB."""
    small = src.convert("RGB").resize((W // 2, H // 2), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32)
    lum = a.max(axis=2)
    m = np.clip((lum - thresh) / (255 - thresh), 0, 1) ** 1.4
    if tint:
        tint = np.array(tint, dtype=np.float32) / 255.0
        a = a * tint[None, None, :] * 0.5 + a * 0.5
    a = (a * m[:, :, None] * gain).clip(0, 255).astype(np.uint8)
    im = Image.fromarray(a, "RGB").filter(ImageFilter.GaussianBlur(radius * 0.5))
    im = im.resize((W * SS, H * SS), Image.BILINEAR)
    return im


# precomputed vignette & grain
_VIG = None

def vignette(amount=0.55, color=(20, 12, 24)):
    global _VIG
    if _VIG is None or _VIG[0] != (amount, color):
        sw, sh = 320, 180
        yy, xx = np.mgrid[0:sh, 0:sw]
        cx, cy = sw / 2, sh / 2
        d = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2) / 1.414
        m = np.clip((d - 0.35) / 0.65, 0, 1) ** 1.7 * amount
        mask = Image.fromarray((m * 255).astype(np.uint8), "L").resize(
            (W * SS, H * SS), Image.BICUBIC)
        _VIG = ((amount, color), Image.new("RGB", (W * SS, H * SS), color), mask)
    return _VIG[1], _VIG[2]

_GRAIN = None

def grain(n=0):
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(3)
        tiles = []
        for i in range(6):
            a = rng.normal(128, 22, (180, 320)).clip(0, 255).astype(np.uint8)
            im = Image.fromarray(a, "L").resize((W * SS, H * SS), Image.NEAREST)
            tiles.append(im)
        _GRAIN = tiles
    return _GRAIN[n % len(_GRAIN)]

def finish(canvas, vig=0.5, grain_amt=0.05, bloom_gain=0.0, tint=None, brightness=1.0):
    im = canvas.im
    if bloom_gain > 0:
        bl = bloom(im, thresh=232, radius=26, gain=bloom_gain, tint=tint)
        im = ImageChops.add(im, bl)
    vc, vm = vignette(vig)
    im = Image.composite(vc, im, vm)
    if brightness != 1.0 or True:
        from PIL import ImageEnhance
        im = ImageEnhance.Contrast(im).enhance(1.14)
        im = ImageEnhance.Color(im).enhance(1.07)
    if grain_amt > 0:
        g = grain(random.randint(0, 5)).resize((W * SS, H * SS), Image.BILINEAR)
        im = Image.blend(im, ImageChops.add(im, g.convert("RGB"), scale=1.0, offset=-8),
                         grain_amt * 0.35)
    if brightness != 1.0:
        a = np.asarray(im).astype(np.float32) * brightness
        im = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGB")
    return im

# ---------------------------------------------------------------- sprites
_SPR = {}

def _sprite(name, size=256):
    key = (name, size)
    if key in _SPR:
        return _SPR[key]
    S = 4
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = size * S / 2
    if name == "heart":
        pts = []
        for i in range(120):
            t = 2 * math.pi * i / 120
            x = 16 * math.sin(t) ** 3
            y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((cx + x * size * S / 40, cy + y * size * S / 40))
        d.polygon(pts, fill=(255, 255, 255, 255))
    elif name == "star":
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            r = size * S * 0.48 if i % 2 == 0 else size * S * 0.16
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=(255, 255, 255, 255))
    elif name == "sparkle":
        pts = []
        for i in range(8):
            a = -math.pi / 2 + i * math.pi / 4
            r = size * S * 0.48 if i % 2 == 0 else size * S * 0.055
            pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
        d.polygon(pts, fill=(255, 255, 255, 255))
        d.ellipse([cx - size * S * .05, cy - size * S * .05,
                   cx + size * S * .05, cy + size * S * .05], fill=(255, 255, 255, 255))
    elif name == "petal":
        d.ellipse([cx - size * S * .34, cy - size * S * .2,
                   cx + size * S * .34, cy + size * S * .2], fill=(255, 255, 255, 255))
        d.ellipse([cx - size * S * .34, cy - size * S * .2,
                   cx + size * S * .2, cy + size * S * .2], fill=(255, 255, 255, 255))
    elif name == "note":
        f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", int(size * S * .9))
        d.text((cx, cy), "♪", font=f, fill=(255, 255, 255, 255), anchor="mm")
    elif name == "q":
        f = ImageFont.truetype(F_MAIN, int(size * S * .95))
        d.text((cx, cy), "?", font=f, fill=(255, 255, 255, 255), anchor="mm")
    elif name == "dot":
        d.ellipse([cx - size * S * .5, cy - size * S * .5,
                   cx + size * S * .5, cy + size * S * .5], fill=(255, 255, 255, 255))
    elif name == "bubble":
        d.ellipse([cx - size * S * .48, cy - size * S * .38,
                   cx + size * S * .48, cy + size * S * .32], fill=(255, 255, 255, 255))
        d.polygon([(cx - size * S * .2, cy + size * S * .2),
                   (cx - size * S * .34, cy + size * S * .44),
                   (cx - size * S * .02, cy + size * S * .26)], fill=(255, 255, 255, 255))
    im = im.resize((size, size), Image.LANCZOS)
    _SPR[key] = im
    return im

_SOFT = {}
def soft_dot(color, size=128, power=2.0):
    key = (color if isinstance(color, str) else tuple(color), size, power)
    if key in _SOFT:
        return _SOFT[key]
    r = np.linspace(-1, 1, size, dtype=np.float32)
    xx, yy = np.meshgrid(r, r)
    d = np.clip(np.sqrt(xx * xx + yy * yy), 0, 1)
    a = ((1 - d) ** power * 255).astype(np.uint8)
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    col = hexrgb(color) if isinstance(color, str) else color
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = col
    arr[:, :, 3] = a
    im = Image.fromarray(arr, "RGBA")
    _SOFT[key] = im
    return im

def soft_glow(c, x, y, r, color, a=0.4, power=2.0):
    c.paste(soft_dot(color, 128, power), x, y, scale=(r * 2) / 128, alpha=a)


def tint_sprite(name, color, size=256):
    im = _sprite(name, size).copy()
    if isinstance(color, str):
        color = hexrgb(color)
    c = Image.new("RGBA", im.size, color + (255,))
    c.putalpha(im.getchannel("A"))
    return c

# ---------------------------------------------------------------- particles
class Particle:
    __slots__ = ("x", "y", "vx", "vy", "g", "life", "age", "size", "rot", "vr",
                 "kind", "color", "alpha", "fade")

    def __init__(self, x, y, vx, vy, kind="heart", color="#ff8aa8", size=14,
                 life=2.0, rot=0, vr=0, g=0, alpha=1.0, fade=True):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.kind, self.color, self.size, self.life = kind, color, size, life
        self.age, self.rot, self.vr, self.g, self.alpha, self.fade = 0, rot, vr, g, alpha, fade

def emit(ps, n, rng, xr, yr, vxr, vyr, **kw):
    for _ in range(n):
        ps.append(Particle(rng.uniform(*xr), rng.uniform(*yr),
                           rng.uniform(*vxr), rng.uniform(*vyr), **kw))

def update_particles(ps, dt):
    for p in ps:
        p.age += dt
        p.x += p.vx * dt
        p.y += p.vy * dt
        p.vy += p.g * dt
        p.rot += p.vr * dt
    ps[:] = [p for p in ps if p.age < p.life]

def draw_particles(c, ps, scale_k=1.0):
    for p in ps:
        f = p.age / p.life
        a = p.alpha * (1 - f if p.fade else 1)
        if a <= 0.01:
            continue
        spr = tint_sprite(p.kind, p.color)
        c.paste(spr, p.x, p.y, angle=p.rot, scale=p.size / 128 * scale_k, alpha=a)

# ---------------------------------------------------------------- post helpers
def flash_white(im, a):
    if a <= 0:
        return im
    ov = Image.new("RGB", im.size, (255, 250, 245))
    return Image.blend(im, ov, clamp(a))

def speed_lines(c, cx, cy, n, r0, r1, color, alpha=0.5, width=2, seed=1, t=0):
    rng = random.Random(seed)
    for i in range(n):
        a = rng.random() * 6.283 + t * 0.2
        rr = rng.uniform(r0, r1)
        w = rng.uniform(0.3, 1.0) * width
        c.line([(cx + math.cos(a) * rr, cy + math.sin(a) * rr),
                (cx + math.cos(a) * (rr + rng.uniform(30, 120)),
                 cy + math.sin(a) * (rr + rng.uniform(30, 120)))],
               rgba(color, alpha * rng.uniform(0.3, 1)), w)
