"""Lyrics, title cards and typographic overlays."""
import math
from mvlib import (Canvas, W, H, SS, F_MAIN, F_SOFT, F_SANS,
                   rgba, mix, clamp, lerp, smooth, ease_out, ease_out_back, ease_in,
                   ease_in_out, hexrgb, darken, lighten)
from characters import OUT

LYRIC_CREAM = "#FFF8EC"
LYRIC_HOT = "#FF3D6E"
LYRIC_OUTLINE = "#3A2430"
SUB = "#FFD7E2"


def draw_lyrics(c, t, line, prev_line=None, y=648, size=66, alpha=1.0, scale=1.0,
                beat_pulse=0.0):
    """line = (text, start, end). Karaoke per-character sweep."""
    if line is None:
        return
    text, st, en = line
    if t < st - 0.35 or t > en + 0.35:
        return
    n = len(text)
    dur = max(0.4, en - st)
    p = clamp((t - st) / dur)
    # per-char timing weighted equally
    active_f = p * n
    appear = clamp((t - (st - 0.22)) / 0.22)
    out_a = 1.0 - clamp((t - en) / 0.3)
    a = alpha * min(appear, out_a)
    if a <= 0.01:
        return
    fsize = size * scale
    c.text_lyric = None
    # bottom legibility gradient
    if a > 0.5:
        c.poly([(0, 560), (W, 560), (W, 720), (0, 720)], fill=rgba("#1B1020", 0.16 * a))
        c.poly([(0, 632), (W, 632), (W, 720), (0, 720)], fill=rgba("#1B1020", 0.18 * a))
    total = 0.0
    widths = []
    for ch in text:
        w = c.text_width(ch, fsize)
        widths.append(w)
        total += w
    gap = 2.2
    total += gap * (n - 1)
    x = W / 2 - total / 2
    # entrance/exit offset
    rise = (1 - ease_out(appear)) * 18 - (1 - out_a) * 10
    for i, ch in enumerate(text):
        w = widths[i]
        cx = x + w / 2
        frac = active_f - i
        hot = clamp(frac)
        pop = 0.0
        if 0 <= frac < 1:
            pop = math.sin(frac * math.pi) * 0.09
        by = -math.sin(frac * math.pi) * 5 if 0 <= frac < 1 else 0
        by += math.sin(t * 2.2 + i * 0.5) * 1.2
        col = LYRIC_CREAM if hot < 0.55 else LYRIC_HOT
        stroke = LYRIC_OUTLINE if hot < 0.55 else "#FFF6EE"
        fs = fsize * (1 + pop)
        c.text(cx, y + by + rise, ch, fs, rgba(col, a), font=F_MAIN,
               outline=rgba(stroke, a), ow=7.5,
               shadow=rgba("#2A0E1A", 0.35 * a), shadow_off=(4, 6))
        # sparkle trailing the active char
        if 0 <= frac < 0.32:
            k = 1 - frac / 0.32
            sx = cx + w * 0.38
            sy = y - fsize * 0.38 + by
            c.paste_sparkle(sx, sy, 10 + 8 * k, rgba("#FFF2B8", 0.9 * k * a), t + i)
        x += w + gap
    # small musical note left of line (drawn, font-safe)
    nx = W / 2 - total / 2 - 34
    ny = y - 8
    c.ellipse(nx, ny + 9, 7, 5.2, rot=-0.4, fill=rgba(SUB, 0.85 * a))
    c.line([(nx + 6, ny + 7), (nx + 6, ny - 20)], rgba(SUB, 0.85 * a), 2.6)
    c.line([(nx + 6, ny - 20), (nx + 16, ny - 15)], rgba(SUB, 0.85 * a), 2.6)


def _sparkle(c, x, y, r, col, t):
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        c.line([(x - math.cos(a) * r, y - math.sin(a) * r),
                (x + math.cos(a) * r, y + math.sin(a) * r)], col, 2.2)


# monkey-patch sparkle onto Canvas
def _paste_sparkle(self, x, y, r, col, t=0.0):
    _sparkle(self, x, y, r, col, t)

Canvas.paste_sparkle = _paste_sparkle


def draw_title(c, t, sub="原创动画 MV", alpha=1.0, size=132, y=300, text="疑心病",
               pop=0.0):
    # halo
    for k in range(6, 0, -1):
        c.text(W / 2, y + 6, text, size * (1 + pop) * (1 + 0.004 * k),
               rgba("#FF8FB0", 0.05 * alpha), font=F_MAIN, outline=None, ow=0)
    c.text(W / 2, y + 8, text, size * (1 + pop), rgba("#5A1F36", 0.35 * alpha),
           font=F_MAIN, outline=None, ow=0)
    c.text(W / 2, y, text, size * (1 + pop), rgba("#FFF7EA", alpha), font=F_MAIN,
           outline=rgba(LYRIC_OUTLINE, alpha), ow=13,
           shadow=rgba("#2A0E1A", 0.3 * alpha), shadow_off=(6, 10))
    # underline swash
    c.line([(W / 2 - 180, y + 82), (W / 2 - 60, y + 92), (W / 2 + 70, y + 84),
            (W / 2 + 180, y + 90)], rgba("#FF3D6E", 0.9 * alpha), 9)
    if sub:
        c.text(W / 2, y + 130, "— " + sub + " —", 26, rgba(SUB, 0.9 * alpha),
               font=F_MAIN, outline=rgba(LYRIC_OUTLINE, 0.7 * alpha), ow=4)


def draw_end_card(c, t, alpha=1.0):
    c.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=rgba("#160F22", 0.55 * alpha))
    c.text(W / 2, 300, "疑心病", 108, rgba("#FFF7EA", alpha), font=F_MAIN,
           outline=rgba(LYRIC_OUTLINE, alpha), ow=11)
    c.text(W / 2, 385, "原创动画 MV", 30, rgba(SUB, alpha), font=F_MAIN,
           outline=rgba(LYRIC_OUTLINE, 0.7 * alpha), ow=4)
    c.line([(W / 2 - 120, 425), (W / 2 + 120, 425)], rgba("#FF6E93", 0.7 * alpha), 3)
    c.text(W / 2, 470, "小桃 × 阿澈", 26, rgba("#FFF8EC", 0.9 * alpha), font=F_MAIN,
           outline=rgba(LYRIC_OUTLINE, 0.6 * alpha), ow=3)
    c.text(W / 2, 520, "动画 / 分镜 / 美术：原创制作", 20, rgba("#FFF8EC", 0.7 * alpha),
           font=F_SANS, outline=None)
    c.text(W / 2, 552, "音乐：《疑心病》", 20, rgba("#FFF8EC", 0.7 * alpha), font=F_SANS)
