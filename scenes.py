"""Background sets and composite shot painters."""
import math, random
from mvlib import (Canvas, Cam, W, H, SS, hexrgb, mix, lerp, clamp, rgba, lighten, soft_glow,
                   darken, smooth, ease_out, ease_in, ease_in_out, ease_out_back,
                   catmull, rot_pt, flash_white, speed_lines, bloom)
from characters import (draw_figure, draw_yiyi, draw_heart, Fig, OUT, SKIN,
                        draw_head)

INK = "#3B2A33"
CREAM = "#FFF4E6"
PINK = "#FF6E93"
HOT = "#FF3D6E"
MINT = "#8FE3C8"
LILAC = "#B9A2E8"
BUTTER = "#FFD166"
SKY = "#8ECAE6"
DUSK = "#5B4B7A"
NIGHT = "#1D2440"

# ------------------------------------------------------------------ helpers
def vgrad(c, stops, diag=0.0, alpha=1.0):
    c.gradient(stops, diag=diag, alpha=alpha)

def rect_vgrad(c, x0, y0, x1, y1, stops, n=40):
    cols = [(p, hexrgb(col) if isinstance(col, str) else col) for p, col in stops]
    h = y1 - y0
    for i in range(n):
        t0 = i / n
        f = t0
        for k in range(len(cols) - 1):
            if cols[k][0] <= f <= cols[k + 1][0]:
                g = (f - cols[k][0]) / max(1e-6, cols[k + 1][0] - cols[k][0])
                col = mix(cols[k][1], cols[k + 1][1], g)
                break
        else:
            col = cols[-1][1] if f > cols[-1][0] else cols[0][1]
        c.poly([(x0, y0 + h * i / n), (x1, y0 + h * i / n),
                (x1, y0 + h * (i + 1) / n + 1), (x0, y0 + h * (i + 1) / n + 1)], fill=col)

def glow(c, x, y, r, col, a=0.5, steps=8):
    from mvlib import soft_glow
    soft_glow(c, x, y, r, col, a, 2.0)

def rays(c, cx, cy, n=22, col="#FFF3D6", a=0.16, r=1300, seed=3, t=0.0, rot_spd=0.03):
    rng = random.Random(seed)
    base = [rng.uniform(0, 6.283) for _ in range(n)]
    for i in range(n):
        ang = base[i] + t * rot_spd + i * 0.02
        wdt = rng.uniform(0.012, 0.05)
        pts = [(cx, cy)]
        for k in range(5):
            aa = ang - wdt / 2 + wdt * k / 4
            pts.append((cx + math.cos(aa) * r, cy + math.sin(aa) * r))
        for k in range(4, -1, -1):
            aa = ang + wdt / 2 + wdt * 0.3 + wdt * k / 4
            pts.append((cx + math.cos(aa) * r, cy + math.sin(aa) * r))
        c.poly(pts, fill=rgba(col, a * rng.uniform(0.35, 1.0)))

def bokeh(c, x0, y0, x1, y1, n, cols, seed=5, t=0.0, rmin=6, rmax=26, a=0.30, drift=6):
    from mvlib import soft_glow, soft_dot
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(x0, x1) + math.sin(t * 0.4 + i) * drift
        y = rng.uniform(y0, y1) + math.cos(t * 0.33 + i * 1.7) * drift
        r = rng.uniform(rmin, rmax)
        col = cols[i % len(cols)]
        aa = a * rng.uniform(0.3, 1)
        soft_glow(c, x, y, r, col, aa, 1.3)
        soft_glow(c, x, y, r * 0.55, lighten(col, 0.35), aa * 0.5, 1.6)

def rain(c, x0, y0, x1, y1, n=70, seed=9, t=0.0, wind=-0.22, col="#CBE6FF",
         a=0.32, speed=760, ln=(14, 46)):
    rng = random.Random(seed)
    hh = y1 - y0
    for i in range(n):
        bx = rng.uniform(x0, x1)
        sp = rng.uniform(0.6, 1.4)
        lnl = rng.uniform(*ln)
        y = y0 + ((rng.uniform(0, hh) + t * speed * sp) % hh)
        x = bx + (y - y0) * wind
        c.line([(x, y), (x + wind * lnl, y + lnl)],
               rgba(col, a * rng.uniform(0.25, 1)), rng.uniform(0.7, 1.8), caps=False)

def stars(c, x0, y0, x1, y1, n=90, seed=11, t=0.0, col="#FFF8E7", a=0.9, size=1.6):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(x0, x1); y = rng.uniform(y0, y1)
        s = rng.uniform(0.4, 1.0) * size
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * rng.uniform(1.2, 3.4) + i))
        c.circle(x, y, s, fill=rgba(col, a * tw))
        if s > size * 0.85:
            c.line([(x - s * 2.2, y), (x + s * 2.2, y)], rgba(col, 0.35 * tw), 0.8)
            c.line([(x, y - s * 2.2), (x, y + s * 2.2)], rgba(col, 0.35 * tw), 0.8)

def cloud(c, x, y, s, col="#FFFFFF", a=0.35, n=5, seed=1):
    rng = random.Random(seed)
    for i in range(n):
        c.ellipse(x + rng.uniform(-1.1, 1.1) * s, y + rng.uniform(-0.25, 0.25) * s,
                  rng.uniform(0.55, 1.0) * s, rng.uniform(0.28, 0.5) * s, fill=rgba(col, a))

def soft_clouds(c, t=0.0, col="#FFFFFF", a=0.2, y0=130, y1=300, n=4):
    for i in range(n):
        cloud(c, ((i * 0.31 + 0.1) % 1.2) * W + math.sin(t * 0.06 + i) * 40,
              y0 + (y1 - y0) * (i / max(1, n - 1)), 90 + i * 18, col, a, seed=20 + i)

def halftone(c, x0, y0, x1, y1, spacing=13, col=INK, a=0.25, radius=3.4, phase=0.0):
    yy = y0
    row = 0
    while yy < y1:
        xx = x0 + (spacing / 2 if row % 2 else 0) + phase
        while xx < x1:
            c.circle(xx, yy, radius, fill=rgba(col, a))
            xx += spacing
        yy += spacing * 0.86
        row += 1

def speed_bg(c, cx, cy, col="#FFFFFF", a=0.35, n=46, seed=4, t=0.0, inner=180, outer=900, w=3):
    speed_lines(c, cx, cy, n, inner, outer, col, a, w, seed, t)

def city(c, x0, y0, x1, y1, col="#20284A", win="#FFCE7A", seed=31, t=0.0, lit=0.55,
         scale=1.0, glow_col="#FFB86A"):
    rng = random.Random(seed)
    x = x0
    while x < x1:
        bw = rng.uniform(30, 90) * scale
        bh = rng.uniform(50, 240) * scale
        by = y1 - bh
        c.poly([(x, by), (x + bw, by), (x + bw, y1), (x, y1)], fill=col)
        # roof line
        if rng.random() < 0.3:
            c.poly([(x + bw * 0.2, by), (x + bw * 0.8, by),
                    (x + bw * 0.8, by - 18 * scale), (x + bw * 0.2, by - 18 * scale)], fill=col)
        # windows
        for wy in range(int(by + 12), int(y1 - 10), int(16 * scale)):
            for wx in range(int(x + 7), int(x + bw - 7), int(13 * scale)):
                if rng.random() < lit:
                    c.poly([(wx, wy), (wx + 5 * scale, wy), (wx + 5 * scale, wy + 7 * scale),
                            (wx, wy + 7 * scale)],
                           fill=rgba(win, rng.uniform(0.35, 0.95)))
        x += bw + rng.uniform(4, 18) * scale
    # haze
    c.poly([(x0, y1), (x1, y1), (x1, y1 - 60), (x0, y1 - 60)],
           fill=rgba(glow_col, 0.05))

def floor(c, y=560, col1="#3A2C44", col2="#241B2E", horizon=None):
    hz = horizon if horizon is not None else y
    vgrad(c, [(0, col1), (1, col2)])
    # simple perspective boards
    for i in range(-6, 14):
        x = i * 120
        c.line([(x, H), (640 + (x - 640) * 0.25, hz)], rgba("#000000", 0.10), 2)

def window_unit(c, x0, y0, x1, y1, t=0.0, outside=("#1B2A4A", "#42557F"),
                frame="#F3E2CB", rain_on=True, seed=13, moon=None, city_on=True):
    # outside sky
    c.rounded(x0, y0, x1, y1, 18, fill=outside[0])
    rect_vgrad(c, x0, y0, x1, y1, [(0, outside[0]), (1, outside[1])])
    # city + bokeh inside
    if city_on:
        city(c, x0 + 8, y0 + 120, x1 - 8, y1 - 30, "#141B36", "#FFCE7A", seed, t, 0.35, 0.6)
    bokeh(c, x0 + 10, y0 + 40, x1 - 10, y1 - 10, 16, ["#FFC98A", "#FF9E7A", "#8ED7FF"],
          seed + 2, t, 4, 15, 0.25)
    if moon:
        mx, my, mr = moon
        glow(c, mx, my, mr * 2.0, "#FFF2C9", 0.25)
        c.circle(mx, my, mr, fill="#FFF5D6")
        c.circle(mx - mr * 0.2, my - mr * 0.1, mr * 0.16, fill=rgba("#E8D3A8", 0.6))
        c.circle(mx + mr * 0.3, my + mr * 0.25, mr * 0.10, fill=rgba("#E8D3A8", 0.5))
    if rain_on:
        rain(c, x0, y0, x1, y1, 44, seed + 5, t, -0.18, "#CFE9FF", 0.22, 420, (8, 26))
    # frame
    c.rounded(x0, y0, x1, y1, 18, fill=None, outline=frame, ow=9)
    # mullions
    mx = (x0 + x1) / 2
    my = (y0 + y1) / 2
    c.line([(mx, y0), (mx, y1)], frame, 7)
    c.line([(x0, my), (x1, my)], frame, 7)
    c.line([(mx, y0), (mx, y1)], rgba("#000000", 0.18), 2)
    c.line([(x0, my), (x1, my)], rgba("#000000", 0.18), 2)

def fairy(c, pts, t=0.0, col="#FFD98E", n=12, sag=18):
    """pts: list of (x,y) anchor points; draws a catenary of lights."""
    if len(pts) < 2:
        return
    for i in range(len(pts) - 1):
        ax, ay = pts[i]; bx, by = pts[i + 1]
        steps = 10
        prev = None
        for k in range(steps + 1):
            f = k / steps
            x = ax + (bx - ax) * f
            y = ay + (by - ay) * f + math.sin(math.pi * f) * sag
            if prev:
                c.line([prev, (x, y)], rgba("#5B4760", 0.6), 1.2, caps=False)
            prev = (x, y)
    # bulbs
    for i in range(n):
        f = (i + 0.5) / n
        seg = int(f * (len(pts) - 1))
        seg = min(seg, len(pts) - 2)
        lf = f * (len(pts) - 1) - seg
        ax, ay = pts[seg]; bx, by = pts[seg + 1]
        x = ax + (bx - ax) * lf
        y = ay + (by - ay) * lf + math.sin(math.pi * lf) * sag
        tw = 0.65 + 0.35 * math.sin(t * 3 + i * 2.1)
        glow(c, x, y, 15, col, 0.18 * tw)
        c.circle(x, y, 3.4, fill=rgba("#FFF7D6", 0.95))
        c.circle(x, y, 2.0, fill="#FFFFFF")

def poster(c, x, y, w, h, col, inner="#FFF7E9", rot=0.0, kind="heart", t=0.0):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = [(x + a * math.cos(rot) - b * math.sin(rot), y + a * math.sin(rot) + b * math.cos(rot))
           for a, b in pts]
    c.poly(pts, fill=inner, outline=rgba(INK, 0.5), ow=2)
    c.poly([(x - w * 0.36, y - h * 0.02), (x + w * 0.36, y - h * 0.02),
            (x + w * 0.36, y + h * 0.34), (x - w * 0.36, y + h * 0.34)], fill=col)
    if kind == "heart":
        draw_heart(c, x, y - h * 0.12, w * 0.2, "#FFFFFF", rgba(INK, 0.35), 1.5)
    else:
        c.circle(x, y - h * 0.12, w * 0.17, fill="#FFFFFF")
    c.poly([(x - w * 0.34, y + h * 0.44), (x + w * 0.34, y + h * 0.44),
            (x + w * 0.34, y + h * 0.49), (x - w * 0.34, y + h * 0.49)],
           fill=rgba(INK, 0.18))

def bed(c, t, frame="#6B4E52", mattress="#FFF0DF", blanket="#F08FA4", pillow="#FFF7EA"):
    # headboard
    c.rounded(70, 350, 230, 600, 18, fill=frame, outline=INK, ow=4)
    for yy in (380, 430, 480, 530):
        c.line([(92, yy), (208, yy)], rgba("#000000", 0.12), 5)
    # mattress
    c.rounded(120, 470, 720, 585, 16, fill=mattress, outline=INK, ow=4)
    # blanket
    c.poly([(150, 500), (700, 490), (720, 600), (180, 610)],
           fill=blanket, outline=INK, ow=4)
    for i in range(6):
        c.line([(180 + i * 90, 505), (200 + i * 90, 600)], rgba("#FFFFFF", 0.14), 4)
    # pillows
    for px, py, w, h, a in ((250, 455, 120, 50, -0.08), (390, 450, 110, 46, 0.05)):
        c.ellipse(px, py, w, h, rot=a, fill=pillow, outline=INK, ow=4)
        c.line([(px - 40, py + 10), (px + 30, py + 18)], rgba(INK, 0.12), 3)
    # legs
    for lx in (150, 690):
        c.poly([(lx - 8, 600), (lx + 8, 600), (lx + 12, 660), (lx - 12, 660)],
               fill="#4B3438", outline=INK, ow=3)

def umbrella(c, x, y, r=170, col="#FF6E93", tilt=0.0, rim="#FFF0F4"):
    # canopy: scalloped dome
    pts = [(x - r, y + r * 0.18)]
    for i in range(9):
        a = math.pi + i * math.pi / 8
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.72))
    pts.append((x + r, y + r * 0.18))
    for i in range(8, -1, -1):
        a = i * math.pi / 8
        pts.append((x + math.cos(a) * r * 0.9, y + r * 0.18 + math.sin(a) * 10))
    if tilt:
        pts = [(x + (px - x) * math.cos(tilt) - (py - y) * math.sin(tilt),
                y + (px - x) * math.sin(tilt) + (py - y) * math.cos(tilt)) for px, py in pts]
    c.poly(pts, fill=col, outline=INK, ow=5)
    # ribs
    for i in range(1, 8):
        a = math.pi + i * math.pi / 8
        ex, ey = x + math.cos(a) * r * 0.96, y + math.sin(a) * r * 0.70
        c.line([(x, y - r * 0.62), (ex, ey + r * 0.18)], rgba(INK, 0.25), 2.2)
    # pole
    c.line([(x, y), (x, y + r * 1.55)], "#8A6A5A", 6)
    c.line([(x, y + r * 1.55), (x + 18, y + r * 1.62)], "#8A6A5A", 6)
    # tip
    c.circle(x, y - r * 0.64, 6, fill="#FFD166", outline=INK, ow=2.5)

def phone(c, x, y, s=1.0, rot=0.0, t=0.0, msg="在吗？", glow_col="#FFD9E4",
          replies=("已读",), typing=True):
    def P(a, b):
        a2 = a * math.cos(rot) - b * math.sin(rot)
        b2 = a * math.sin(rot) + b * math.cos(rot)
        return (x + a2 * s, y + b2 * s)
    # body
    body = [P(-78, -150), P(78, -150), P(78, 150), P(-78, 150)]
    c.poly(body, fill="#2A2230", outline=INK, ow=3)
    scr = [P(-68, -140), P(68, -140), P(68, 140), P(-68, 140)]
    c.poly(scr, fill="#FFF4EA")
    # header
    hdr = [P(-68, -140), P(68, -140), P(68, -112), P(-68, -112)]
    c.poly(hdr, fill="#FFC2D1")
    c.text(*P(0, -126), "阿澈", 20, INK, anchor="mm")
    # messages
    c.poly([P(-58, -94), P(4, -94), P(4, -62), P(-58, -62)], fill="#FFD7E2")
    c.text(*P(-27, -78), msg, 19, INK, anchor="mm")
    if typing:
        for i in range(3):
            c.circle(*P(-10 + i * 12, -44), 3.2, fill=rgba(INK, 0.45))
    for i, r in enumerate(replies):
        c.poly([P(-10, 4 + i * 34), P(58, 4 + i * 34), P(58, 36 + i * 34), P(-10, 36 + i * 34)],
               fill="#DFF3FF")
        c.text(*P(24, 20 + i * 34), r, 18, INK, anchor="mm")
    # glow
    c.poly(scr, fill=rgba(glow_col, 0.10))
    c.circle(*P(0, 0), 80 * s, fill=None)

def speech(c, x, y, w, h, text, size=30, col="#FFFDF7", outline=INK, tail=(-1, 1), t=0.0):
    c.rounded(x - w / 2, y - h / 2, x + w / 2, y + h / 2, min(h * 0.4, 24),
              fill=col, outline=outline, ow=3)
    tx, ty = tail
    c.poly([(x + tx * w * 0.28, y + h * 0.46), (x + tx * w * 0.42, y + h * 0.46),
            (x + tx * w * 0.34, y + h * 0.66)], fill=col, outline=outline, ow=3)
    c.text(x, y, text, size, INK, anchor="mm")

def water_ripple(c, x, y, r, t=0.0, col="#DFF4FF", a=0.4):
    for i in range(3):
        f = ((t * 0.5 + i / 3) % 1)
        c.ellipse(x, y, r * (0.4 + f), r * 0.16 * (0.4 + f), fill=None,
                  outline=rgba(col, a * (1 - f)), ow=2)

def grass(c, y=650, col="#2E4A3F", n=90, seed=2, t=0.0, wind=0.06):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(-20, W + 20)
        h = rng.uniform(12, 42)
        sway = math.sin(t * 1.4 + x * 0.01) * wind * 22
        c.line([(x, y), (x + sway, y - h)], rgba(col, rng.uniform(0.5, 1)), rng.uniform(1.5, 3.4))

def flowers(c, y0=600, n=40, seed=8, t=0.0, cols=("#FF9FB4", "#FFD166", "#C9A7F0")):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(0, W)
        y = rng.uniform(y0, 720)
        dep = (y - y0) / 120
        s = 3 + dep * 7
        sway = math.sin(t * 1.1 + i) * 2
        c.line([(x, y), (x + sway, y - 30 * dep - 10)], rgba("#3E6B52", 0.8), max(1, s * 0.22))
        for k in range(5):
            a = k / 5 * 6.283 + i
            c.circle(x + sway + math.cos(a) * s, y - 30 * dep - 10 + math.sin(a) * s,
                     s * 0.72, fill=rgba(cols[i % len(cols)], 0.9))

def stamp(c, x, y, text, size=64, col="#FFF3DC", outline=INK, rot=-0.12, ow=8,
          burst=None, t=0.0):
    if burst:
        pts = []
        for i in range(24):
            a = i / 24 * 6.283
            r = 1.0 if i % 2 == 0 else 0.62
            pts.append((x + math.cos(a) * burst * r, y + math.sin(a) * burst * r * 0.72))
        c.poly(pts, fill=rgba(burst and "#FF4F7B", 0.20))
    c.text(x, y, text, size, col, outline=outline, ow=ow, rot=rot,
           shadow=rgba("#000000", 0.25), shadow_off=(5, 7))

def embers(c, n=40, t=0.0, seed=17, col="#FFD98E", area=(0, 0, W, H), up=30):
    from mvlib import soft_glow
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(area[0], area[2])
        y = (rng.uniform(area[1], area[3]) - t * rng.uniform(6, 20)) % (area[3] - area[1]) + area[1]
        r = rng.uniform(1.0, 3.2)
        tw = 0.4 + 0.6 * (0.5 + 0.5 * math.sin(t * 2 + i))
        c.circle(x, y, r, fill=rgba(col, 0.9 * tw))
        soft_glow(c, x, y, r * 4.0, col, 0.18 * tw, 2.2)

# ------------------------------------------------------------------ sets
def room_night(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#352A4C"), (0.55, "#4E3A5E"), (1, "#2A2138")])
    glow(c, 980, 470, 320, "#FFB98A", 0.10)
    # wall panel lines
    for x in (0, 320, 640, 960, 1280):
        c.line([(x, 0), (x, 560)], rgba(INK, 0.10), 2)
    # window
    window_unit(c, 760, 70, 1190, 440, t, ("#141C38", "#2F3E66"), "#E9D3B8", True, 13,
                moon=(1100, 140, 34))
    # curtains
    for s, x in ((-1, 760), (1, 1190)):
        pts = [(x, 40), (x - 60 * s, 40), (x - 40 * s, 460), (x + 10 * s, 460)]
        c.poly(pts, fill=rgba("#6E3F55", 0.9), outline=rgba(INK, 0.6), ow=2)
        for k in range(3):
            c.line([(x - 15 * s + k * 14 * s, 60), (x - 5 * s + k * 12 * s, 450)],
                   rgba("#8A546B", 0.5), 8)
    # fairy lights
    fairy(c, [(0, 40), (300, 80), (620, 55), (900, 75), (1280, 45)], t, "#FFD98E", 16, 24)
    # posters
    poster(c, 140, 180, 110, 150, "#FF9FB4", "#FFF4E6", -0.06, "heart")
    poster(c, 300, 150, 92, 120, "#8ECAE6", "#FFF9F0", 0.08, "circle")
    # nightstand + lamp
    c.rounded(20, 470, 150, 560, 8, fill="#7A5A4E", outline=INK, ow=3)
    c.poly([(55, 470), (115, 470), (105, 440), (65, 440)], fill="#F2C078", outline=INK, ow=3)
    glow(c, 85, 430, 90, "#FFCF87", 0.28)
    c.poly([(70, 440), (100, 440), (94, 420), (76, 420)], fill="#FFE9B8")
    # bed
    bed(c, t)
    # rug
    c.ellipse(420, 670, 330, 46, fill="#5C4462", outline=rgba(INK, 0.5), ow=3)
    c.ellipse(420, 668, 260, 32, fill=None, outline=rgba("#F3C6D4", 0.25), ow=3)
    # floor
    c.poly([(0, 560), (760, 560), (620, 720), (0, 720)], fill=rgba("#3A2C44", 0.55))
    return p

def room_night_wide(c, t, p=None):
    room_night(c, t, p)
    s = 122
    draw_figure(c, "tao", 390, 335, s, pose="sit_knees", expr="sad", body_dy=0.55,
                tears=0.35, head_tilt=-0.06, look=(0, 0.3), blush=0.5)
    # imps
    for i, (x, y, rr) in enumerate(((250, 260, 26), (600, 255, 20), (660, 380, 15))):
        draw_yiyi(c, x, y, rr, "sad" if i == 0 else "neutral", t + i, 0.9)
    # floating phone
    phone(c, 470, 470, 0.42, -0.12, t, "在吗？", replies=(), typing=True)
    return p

def closeup_phone(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#2A2140"), (0.45, "#3B2C4E"), (1, "#191325")])
    bokeh(c, 0, 0, W, H, 26, ["#FF9E7A", "#FFD9A0", "#8ECAE6", "#E6A6C8"], 5, t, 10, 46, 0.22, 12)
    # window reflection streaks
    c.poly([(0, 0), (320, 0), (120, 720), (0, 720)], fill=rgba("#8FC7FF", 0.04))
    rain(c, 0, 0, W, H, 26, 21, t, -0.14, "#BFE0FF", 0.12, 320, (30, 90))
    # warm phone glow from below right
    glow(c, 980, 640, 400, "#FFB68A", 0.20)
    glow(c, 980, 640, 150, "#FFE3C4", 0.22)
    # figure
    draw_figure(c, "tao", 500, 352, 232, pose="phone", expr="sad", tears=0.8,
                head_tilt=-0.10, look=(0.25, 0.25), blush=0.55, show_arms=False,
                head_only=False)
    # phone in foreground
    phone(c, 1030, 600, 0.86, -0.20, t, "在吗？", replies=("已读",), typing=True)
    # foreground rain bokeh
    bokeh(c, 0, 500, W, 720, 8, ["#FFD2E0", "#B7E5FF"], 9, t, 18, 40, 0.10)
    return p

def void(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#1B1530"), (0.5, "#2B1D45"), (1, "#120E1F")])
    glow(c, 640, 360, 380, "#7A4FA8", 0.10)
    bokeh(c, 60, 40, 1220, 680, 24, ["#B9A2E8", "#FF9EBA", "#8ECAE6"], 7, t, 6, 34, 0.14)
    # floating question marks
    for i, (x, y, s, a) in enumerate(((180, 170, 50, 0.25), (1080, 230, 36, 0.2),
                                      (980, 520, 26, 0.18), (300, 540, 22, 0.2))):
        c.text(x, y + math.sin(t * 1.3 + i) * 10, "？", s, rgba("#CBB4F2", a),
               outline=rgba("#5E4386", a * 0.8), ow=3, rot=0.15 * i)
    return p

def rainy_street(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#141D33"), (0.45, "#2A3A5C"), (1, "#10131F")])
    # distant city
    city(c, -20, 300, 1300, 520, "#1B2542", "#FFC978", 33, t, 0.4, 1.0)
    # storefronts / neon
    c.rounded(40, 400, 260, 560, 6, fill="#3A2A3E", outline="#1A1420", ow=3)
    c.rounded(56, 418, 244, 500, 4, fill=rgba("#FFC98A", 0.55))
    c.line([(60, 418), (60, 500)], rgba("#FFE3B0", 0.6), 4)
    for i in range(3):
        c.rounded(56 + i * 64, 508, 112 + i * 64, 548, 3, fill=rgba("#FF9FB4", 0.25))
    c.rounded(1010, 330, 1130, 560, 6, fill="#2A2238", outline="#1A1420", ow=3)
    c.rounded(1024, 348, 1116, 420, 4, fill=rgba("#8ECAE6", 0.35))
    c.line([(1010, 300), (1010, 340)], rgba("#FF9FB4", 0.5), 3)
    c.circle(1010, 296, 5, fill="#FF9FB4")
    # street lights glow
    for x, y in ((170, 300), (630, 250), (1110, 280)):
        glow(c, x, y, 220, "#FFC07A", 0.22)
        c.line([(x, y), (x, 560)], "#2D3147", 8)
        c.circle(x, y, 8, fill="#FFE3B0")
        c.line([(x, y + 20), (x, 560)], rgba("#FFC07A", 0.12), 18)
    # wet road
    c.poly([(0, 560), (W, 560), (W, 720), (0, 720)], fill="#1A2033")
    c.poly([(0, 590), (W, 570), (W, 720), (0, 720)], fill=rgba("#2B3550", 0.7))
    for i in range(12):
        x = (i * 137) % 1280
        c.poly([(x, 600 + (i * 31) % 100), (x + 90, 596 + (i * 31) % 100),
                (x + 110, 610 + (i * 31) % 100), (x + 10, 616 + (i * 31) % 100)],
               fill=rgba("#FFCF87", 0.05))
    # rain
    rain(c, 0, 0, W, H, 130, 41, t, -0.24, "#CFE9FF", 0.26, 900, (12, 44))
    # puddle ripples
    for i in range(5):
        water_ripple(c, 160 + i * 250, 640 + (i % 3) * 18, 40, t + i * 0.3)
    # wet reflections
    for x in (170, 630, 1110):
        c.poly([(x - 30, 560), (x + 30, 560), (x + 60, 720), (x - 60, 720)],
               fill=rgba("#FFC07A", 0.06))
    return p

def rooftop(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#0F1630"), (0.42, "#2B2B55"), (0.72, "#5B3E66"), (1, "#2A1F38")])
    stars(c, 0, 0, W, 320, 110, 12, t)
    glow(c, 980, 160, 260, "#FFF2C9", 0.18)
    c.circle(980, 160, 84, fill="#FFF6DD")
    c.circle(946, 128, 16, fill=rgba("#F0DCB4", 0.45))
    c.circle(1012, 196, 10, fill=rgba("#F0DCB4", 0.4))
    city(c, -40, 360, 1320, 560, "#1A1F3E", "#FFCF87", 34, t, 0.5, 1.0)
    # railing
    c.line([(0, 520), (W, 520)], "#2A2A3E", 6)
    for x in range(0, 1300, 64):
        c.line([(x, 520), (x, 600)], rgba("#2A2A3E", 0.9), 4)
    # string lights
    fairy(c, [(-20, 120), (330, 210), (700, 150), (1060, 215), (1300, 130)], t, "#FFD98E", 20, 26)
    # water tank silhouette
    c.rounded(60, 300, 190, 400, 10, fill="#1A1F3E", outline="#0E1224", ow=3)
    c.poly([(50, 300), (125, 270), (200, 300)], fill="#1A1F3E", outline="#0E1224", ow=3)
    # floor
    c.poly([(0, 560), (W, 560), (W, 720), (0, 720)], fill="#2A2438")
    for i in range(6):
        c.line([(40 + i * 220, 720), (200 + i * 220, 560)], rgba("#000000", 0.18), 3)
    # foreground railing
    c.line([(0, 648), (W, 648)], "#3A3352", 10)
    c.line([(0, 690), (W, 690)], "#3A3352", 5)
    for x in range(20, 1300, 96):
        c.line([(x, 640), (x, 706)], "#3A3352", 7)
        c.circle(x, 640, 5, fill="#4A4468")
    return p

def sunset_field(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#FFB07C"), (0.35, "#FF8FA8"), (0.65, "#FFD8A8"), (1, "#FFE9C9")])
    rays(c, 640, 520, 26, "#FFF6D8", 0.20, 1200, 6, t, 0.01)
    glow(c, 640, 500, 300, "#FFF0C0", 0.6)
    c.circle(640, 500, 100, fill="#FFF3CE")
    c.circle(640, 500, 140, fill=None, outline=rgba("#FFF6D8", 0.18), ow=3)
    soft_clouds(c, t, "#FFE6D0", 0.35, 120, 260, 4)
    # distant hills
    c.poly([(0, 520), (180, 470), (360, 505), (520, 470), (760, 510), (980, 465),
            (1180, 500), (1280, 480), (1280, 620), (0, 620)],
           fill="#C97E86")
    c.poly([(0, 560), (200, 520), (420, 555), (660, 520), (900, 558), (1120, 522),
            (1280, 550), (1280, 720), (0, 720)], fill="#9E5E76")
    flowers(c, 590, 60, 8, t, ("#FF8FAB", "#FFE28A", "#FFC2D1"))
    grass(c, 700, "#6B4152", 100, 4, t)
    return p

def hill_night(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#0B1026"), (0.35, "#1B1A3F"), (0.65, "#3B2A50"), (1, "#6B3F55")])
    stars(c, 0, 0, W, 420, 150, 15, t, "#FFF8E7", 0.95, 1.5)
    # moon
    from mvlib import soft_glow
    soft_glow(c, 940, 150, 300, "#FFF0C4", 0.30, 2.0)
    c.circle(940, 150, 98, fill="#FFF6DC")
    c.circle(905, 120, 18, fill=rgba("#EFDAB4", 0.5))
    c.circle(972, 182, 12, fill=rgba("#EFDAB4", 0.4))
    c.circle(960, 112, 8, fill=rgba("#EFDAB4", 0.35))
    # thin clouds
    for i in range(3):
        cloud(c, 300 + i * 380 + math.sin(t * 0.05 + i) * 18, 140 + i * 52, 70,
              "#F6D9E2", 0.12, 4, 40 + i)
    # hills
    c.poly([(0, 520), (220, 470), (460, 520), (720, 480), (980, 525), (1280, 490),
            (1280, 720), (0, 720)], fill="#241A33")
    c.poly([(0, 590), (260, 540), (560, 590), (860, 545), (1120, 592), (1280, 560),
            (1280, 720), (0, 720)], fill="#1B1329")
    # fireflies
    embers(c, 46, t, 17, "#FFE28A", (0, 450, W, 700), 14)
    return p

def classroom(c, t, p=None):
    p = p or {}
    vgrad(c, [(0, "#F6E4C8"), (0.6, "#EFD3B4"), (1, "#D9B390")])
    # window light
    for i in range(4):
        c.poly([(-200 + i * 140, 0), (-60 + i * 140, 0), (260 + i * 140, 720),
                (60 + i * 140, 720)], fill=rgba("#FFF6DC", 0.10))
    # windows right
    for i in range(2):
        x0 = 760 + i * 250
        c.rounded(x0, 80, x0 + 210, 380, 8, fill="#BFE3F2", outline="#8A6A55", ow=6)
        c.rounded(x0 + 8, 88, x0 + 202, 372, 6, fill="#DDF1FA")
        c.line([(x0 + 105, 88), (x0 + 105, 372)], "#8A6A55", 5)
    # bookshelf
    c.rounded(40, 90, 430, 500, 6, fill="#9C6B4E", outline="#6B4634", ow=5)
    for sy in (190, 290, 390):
        c.line([(48, sy), (422, sy)], "#6B4634", 8)
        x = 60
        rng = random.Random(sy)
        while x < 410:
            bw = rng.uniform(14, 26); bh = rng.uniform(55, 85)
            col = ["#E07A5F", "#81B29A", "#F2CC8F", "#5C6B8A", "#C97B9E"][rng.randrange(5)]
            c.poly([(x, sy - bh), (x + bw, sy - bh), (x + bw, sy), (x, sy)], fill=col,
                   outline="#4A3340", ow=2)
            x += bw + rng.uniform(2, 8)
    # desk
    c.rounded(470, 470, 900, 520, 6, fill="#E0B98C", outline="#8A6A55", ow=4)
    c.poly([(500, 520), (520, 620), (512, 620), (492, 520)], fill="#8A6A55")
    c.poly([(860, 520), (880, 620), (872, 620), (852, 520)], fill="#8A6A55")
    return p

def messy_room(c, t, p=None):
    vgrad(c, [(0, "#3E3350"), (0.6, "#54405C"), (1, "#2C2338")])
    # window
    window_unit(c, 830, 90, 1180, 380, t, ("#243A5E", "#4A6A92"), "#EAD6BC", True, 23,
                moon=(1090, 150, 26))
    # wall
    for x in (300, 600, 900):
        c.line([(x, 0), (x, 520)], rgba(INK, 0.10), 2)
    # shelf + chaos
    c.rounded(80, 120, 420, 150, 6, fill="#8A5F4A", outline=INK, ow=3)
    for i in range(7):
        c.rounded(100 + i * 42, 95, 130 + i * 42, 120, 4,
                  fill=["#FF9FB4", "#8ECAE6", "#FFD166", "#B9A2E8"][i % 4], outline=INK, ow=2)
    # clothes pile
    for i in range(5):
        c.ellipse(120 + i * 46, 640 - i * 12, 60, 26, rot=0.3 * i,
                  fill=["#7FB3D5", "#E29AB0", "#F4D58D"][i % 3], outline=INK, ow=3)
    # bed / floor
    c.rounded(80, 480, 700, 620, 16, fill="#FFF0DF", outline=INK, ow=4)
    c.poly([(110, 500), (690, 490), (700, 610), (120, 620)], fill="#D98EA8",
           outline=INK, ow=4)
    c.poly([(0, 560), (W, 560), (W, 720), (0, 720)], fill=rgba("#3A2C44", 0.4))
    # floor lamp
    c.line([(1120, 620), (1120, 520)], "#5A4038", 6)
    c.poly([(1090, 520), (1150, 520), (1162, 490), (1078, 490)], fill="#F2C078", outline=INK, ow=3)
    soft_glow(c, 1120, 500, 150, "#FFC98A", 0.35)
    # clutter
    for i in range(6):
        c.rounded(300 + i * 70, 620 + (i % 3) * 8, 370 + i * 70, 660 + (i % 3) * 8, 8,
                  fill=["#7FB3D5", "#E29AB0", "#F4D58D"][i % 3], outline=INK, ow=2)
    # plush
    c.circle(560, 470, 42, fill="#FFD9A0", outline=INK, ow=4)
    c.circle(540, 452, 8, fill=INK); c.circle(580, 452, 8, fill=INK)
    c.circle(560, 480, 10, fill="#F0A8B8")
    return p

# ------------------------------------------------------------------ shots
def shot_wide_room(c, t, p=None):
    room_night(c, t, p)
    s = 120
    breathe = math.sin(t * 1.8) * 2
    # soft bed shadow under her
    c.ellipse(430, 566, 150, 26, fill=rgba("#3A2030", 0.25))
    draw_figure(c, "tao", 420, 300 + breathe, s, pose="sit_knees", expr="sad",
                tears=0.45, head_tilt=-0.06, look=(0, 0.35), blush=0.55)
    # blanket over lap, grounding her on the bed
    bl = catmull([(235, 600), (255, 556), (330, 543), (420, 550), (520, 544),
                  (590, 558), (608, 604), (520, 616), (380, 610), (280, 618)], 8, closed=True)
    c.poly([ (min(1280,max(0,px)), py) for px, py in bl], fill="#DB7F97", outline=INK, ow=4)
    c.line([(300, 570), (420, 582), (560, 568)], rgba("#FFC2D1", 0.35), 8)
    c.line([(330, 596), (460, 600)], rgba(INK, 0.12), 3)
    for i, (x, y, rr) in enumerate(((268, 250, 25), (610, 252, 19), (664, 392, 14))):
        draw_yiyi(c, x, y + math.sin(t * 1.6 + i) * 5, rr, "sad" if i == 0 else "neutral",
                  t + i, 0.9)
    # plush bunny beside her
    c.ellipse(670, 520, 34, 30, fill="#F8E6D8", outline=INK, ow=3)
    c.ellipse(670, 500, 22, 20, fill="#F8E6D8", outline=INK, ow=3)
    for ex in (-14, 14):
        c.ellipse(670 + ex, 470, 7, 20, rot=ex * 0.02, fill="#F8E6D8", outline=INK, ow=3)
    c.circle(662, 500, 3, fill=INK); c.circle(678, 500, 3, fill=INK)
    c.ellipse(670, 507, 4, 3, fill="#FF9FB4")
    # book on the bed
    c.poly([(250, 545), (330, 540), (336, 560), (256, 566)], fill="#8ECAE6", outline=INK, ow=3)
    c.poly([(258, 548), (328, 543)], fill=rgba("#FFFFFF", 0.25))
    # plant silhouette foreground
    c.poly([(0, 720), (0, 560), (40, 600), (60, 720)], fill=rgba("#20182B", 0.75))
    for i in range(5):
        c.ellipse(20 + i * 12, 560 - i * 18, 30, 9, rot=-0.5 + i * 0.2,
                  fill=rgba("#2E4A3F", 0.55))
    return p

def shot_close_phone(c, t, p=None):
    closeup_phone(c, t, p)
    return p

def shot_panels(c, t, p=None):
    vgrad(c, [(0, "#191226"), (1, "#2B1B38")])
    # three diagonal panels
    def panel_pts(x0, x1, skew=90):
        return [(x0 + skew, 0), (x1 + skew, 0), (x1, H), (x0, H)]
    # panel 1 - flashback warm
    p1 = Canvas()
    vgrad(p1, [(0, "#FFD9B0"), (1, "#F4A28C")])
    rays(p1, 300, 200, 16, "#FFF6DC", 0.25)
    draw_figure(p1, "tao", 300, 380, 150, pose="reach", expr="sad", tears=0.3)
    pts1 = panel_pts(0, 430)
    mask1 = p1.im.copy()
    # manual mask paste via polygon on L image
    from PIL import Image as _I, ImageDraw as _D
    m = _I.new("L", p1.im.size, 0)
    _D.Draw(m).polygon([(p1._pt(x, y)[0], p1._pt(x, y)[1]) for x, y in pts1], fill=255)
    c.im.paste(p1.im, (0, 0), m)
    # panel 2 - rain street
    p2 = Canvas()
    rainy_street(p2, t)
    draw_figure(p2, "che", 660, 330, 120, pose="reach_l", expr="worried", flip=True)
    pts2 = panel_pts(420, 850, 40)
    m2 = _I.new("L", p2.im.size, 0)
    _D.Draw(m2).polygon([(p2._pt(x, y)[0], p2._pt(x, y)[1]) for x, y in pts2], fill=255)
    c.im.paste(p2.im, (0, 0), m2)
    # panel 3 - night sky
    p3 = Canvas()
    vgrad(p3, [(0, "#1B2450"), (1, "#5B3F78")])
    stars(p3, 0, 0, W, H, 80, 3, t)
    draw_figure(p3, "tao", 1010, 340, 130, pose="up", expr="happy")
    pts3 = panel_pts(840, 1280, -60)
    m3 = _I.new("L", p3.im.size, 0)
    _D.Draw(m3).polygon([(p3._pt(x, y)[0], p3._pt(x, y)[1]) for x, y in pts3], fill=255)
    c.im.paste(p3.im, (0, 0), m3)
    # panel borders
    for pts in (pts1, pts2, pts3):
        c.poly(pts, fill=None, outline=INK, ow=7)
    # halftone in corners + speed lines
    halftone(c, 0, 610, 1280, 720, 15, INK, 0.07)
    speed_bg(c, 850, 250, "#FFF8E7", 0.22, 34, 8, t, 120, 700, 2)
    # heart burst on the second seam
    from mvlib import soft_glow
    soft_glow(c, 850, 300, 110, "#FF6E93", 0.35, 1.6)
    draw_heart(c, 850, 300, 52, "#FF4F7B", "#FFF6EE", 5, rot=0.1)
    draw_heart(c, 850, 300, 78, None, "#FFF6EE", 3, rot=0.1)
    c.text(1080, 560, "砰！", 84, "#FFF6EE", outline=INK, ow=8, rot=-0.12,
           shadow=rgba("#000000", 0.3), shadow_off=(4, 6))
    return p

def shot_hill_end(c, t, p=None):
    hill_night(c, t, p)
    # couple on the hill, seen small
    c.ellipse(650, 565, 190, 24, fill=rgba("#0E0A18", 0.45))
    draw_figure(c, "che", 575, 365, 80, pose="hold", expr="smile", flip=False)
    draw_figure(c, "tao", 748, 372, 77, pose="hold_l", expr="happy", flip=False)
    # their hands touch - a little glow
    soft_glow(c, 664, 465, 46, "#FFD9E4", 0.5, 1.5)
    draw_heart(c, 664, 456, 12, "#FF8FA8", "#FFF6EE", 2, rot=0.15)
    # fireflies near
    for i in range(10):
        x = 420 + i * 46 + math.sin(t * 1.2 + i) * 12
        y = 430 + math.cos(t * 0.9 + i * 2) * 18
        glow(c, x, y, 8, "#FFE9A8", 0.5)
    # title
    c.text(640, 132, "我不会放开手", 70, "#FFF6E8", outline="#3B2A3F", ow=7,
           shadow=rgba("#000000", 0.3), shadow_off=(3, 5))
    c.text(640, 196, "— 原创动画 MV —", 24, "#FFD9E4", outline="#3B2A3F", ow=4)
    c.text(640, 694, "小桃 × 阿澈     音乐：疑心病", 19, rgba("#FFF6E8", 0.8),
           outline=rgba("#3B2A3F", 0.5), ow=3)
    # shooting star
    sx, sy = 240, 210
    c.line([(sx - 70, sy - 26), (sx, sy)], rgba("#FFF8E7", 0.7), 2.4)
    c.line([(sx - 120, sy - 42), (sx - 60, sy - 22)], rgba("#FFF8E7", 0.25), 1.4)
    return p
