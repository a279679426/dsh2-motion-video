"""All shots for the MV. Each painter draws at 1280x720; camera/transitions
are applied afterwards by render.py."""
import math, random
from mvlib import (Canvas, Cam, W, H, SS, hexrgb, mix, lerp, clamp, rgba, lighten,
                   darken, smooth, ease_out, ease_in, ease_in_out, ease_out_back,
                   catmull, rot_pt, soft_glow, soft_dot, speed_lines, bloom)
from characters import (draw_figure, draw_yiyi, draw_heart, heart_pts, Fig, OUT,
                        draw_head, draw_hair_back, draw_hair_front, draw_body,
                        SKIN, TAO, CHE, POSES)
from scenes import (INK, CREAM, PINK, HOT, MINT, LILAC, BUTTER, SKY, DUSK, NIGHT,
                    vgrad, rect_vgrad, glow, rays, bokeh, rain, stars, cloud,
                    soft_clouds, halftone, speed_bg, city, window_unit, fairy,
                    poster, bed, umbrella, phone, speech, water_ripple, grass,
                    flowers, stamp, embers, room_night, rainy_street, rooftop,
                    sunset_field, hill_night, classroom, messy_room,
                    shot_panels, shot_hill_end)
from overlays import draw_lyrics, draw_title

# ------------------------------------------------------------------ camera helper
def cam(z0=1.0, z1=None, cx=640, cy=360, cx1=None, cy1=None, shake=0.0, rot=0.0):
    return dict(z0=z0, z1=(z0 if z1 is None else z1), cx0=cx, cy0=cy,
                cx1=(cx if cx1 is None else cx1), cy1=(cy if cy1 is None else cy1),
                shake=shake, rot=rot)


# ------------------------------------------------------------------ misc draw
def hand(c, x, y, s=1.0, ang=0.0, side=1, fill=SKIN, fingers=4):
    """A chunky cartoon hand (palm + fingers + thumb), rotated."""
    def P(a, b):
        a, b = rot_pt(a * side, b, ang)
        return (x + a * s, y + b * s)
    # palm
    c.ellipse(x, y, 0.85 * s, 0.72 * s, rot=ang, fill=fill, outline=OUT, ow=max(1.4, 0.10 * s))
    fl = [(-0.5, -0.55), (-0.15, -0.68), (0.2, -0.64), (0.5, -0.5)]
    for i, (fx, fy) in enumerate(fl):
        if i >= fingers:
            break
        ln = 0.55 + 0.1 * math.sin(i)
        c.capsule(P(fx, fy), P(fx * 1.05, fy - ln), 0.16 * s, fill=fill, outline=OUT,
                  ow=max(1.2, 0.08 * s))
    # thumb
    c.capsule(P(0.55, 0.1), P(0.95, 0.45), 0.2 * s, fill=fill, outline=OUT,
              ow=max(1.2, 0.09 * s))
    return


def back_figure(c, x, y, s=100, char="che", rim="#FFC98A", rim_side=1):
    """Simple back-view silhouette with rim light."""
    ch = CHE if char == "che" else TAO
    dk = "#231A2A"
    # legs
    for sd in (-1, 1):
        c.capsule((x + 0.22 * sd * s, y + 1.75 * s), (x + 0.24 * sd * s, y + 2.42 * s),
                  0.13 * s, fill=dk, outline="#15101C", ow=max(1, 0.04 * s))
        c.ellipse(x + 0.28 * sd * s, y + 2.45 * s, 0.16 * s, 0.09 * s, fill=dk)
    # torso
    torso = catmull([(-0.62, 1.05), (-0.66, 1.5), (-0.55, 1.82), (0, 1.86),
                     (0.55, 1.82), (0.66, 1.5), (0.62, 1.05)], 8, closed=True)
    c.poly([(x + a * s, y + b * s) for a, b in torso], fill=dk, outline="#15101C",
           ow=max(1, 0.04 * s))
    # arms
    for sd in (-1, 1):
        c.capsule((x + 0.56 * sd * s, y + 1.2 * s), (x + 0.8 * sd * s, y + 1.85 * s),
                  0.12 * s, fill=dk, outline="#15101C", ow=max(1, 0.04 * s))
    # neck + head
    c.capsule((x, y + 0.98 * s), (x, y + 0.82 * s), 0.16 * s, fill=dk)
    c.ellipse(x, y, 0.95 * s, 1.0 * s, fill=dk, outline="#15101C", ow=max(1, 0.05 * s))
    # hair mass
    hair = catmull([(-1.02, 0.1), (-1.05, -0.6), (-0.7, -1.02), (0, -1.12),
                    (0.7, -1.02), (1.05, -0.6), (1.02, 0.1), (0.9, 0.62),
                    (0.45, 0.7), (0, 0.62), (-0.45, 0.7), (-0.9, 0.62)], 8, closed=True)
    c.poly([(x + a * s, y + b * s) for a, b in hair], fill="#1B1422", outline="#15101C",
           ow=max(1, 0.04 * s))
    # rim light
    rimpts = [(-0.98, -0.2), (-0.9, -0.72), (-0.45, -1.02), (0, -1.1)]
    if rim_side < 0:
        rimpts = [(-a, b) for a, b in rimpts]
    c.line([(x + a * s * rim_side, y + b * s) for a, b in rimpts], rgba(rim, 0.9),
           max(1.5, 0.055 * s))
    c.line([(x + 0.62 * s * rim_side, y + 1.1 * s), (x + 0.7 * s * rim_side, y + 1.8 * s)],
           rgba(rim, 0.55), max(1.2, 0.045 * s))


def hearts_float(c, t, n=14, seed=1, area=(0, 0, W, 500), cols=("#FF9FB4", "#FFD1DC"),
                size=(8, 22), up=26):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(area[0], area[2]) + math.sin(t * 0.7 + i) * 12
        y = (rng.uniform(area[1], area[3]) - t * rng.uniform(up * 0.4, up)) % (area[3] - area[1] + 80) + area[1]
        s = rng.uniform(*size)
        c.paste_heart(x, y, s, cols[i % len(cols)], t + i)
        c.poly(heart_pts(x, y, s, 0.1 * math.sin(t + i)), fill=None,
               outline=rgba("#FFFFFF", 0.15), ow=1)


def _paste_heart(self, x, y, r, col, t=0.0, alpha=1.0):
    draw_heart(self, x, y, r, rgba(col, alpha), rgba("#FFFFFF", 0.35), 1.2,
               rot=0.25 * math.sin(t))


Canvas.paste_heart = _paste_heart


def sparkles(c, t, n=26, seed=2, area=(0, 0, W, H), col="#FFF3C4", size=(4, 12)):
    rng = random.Random(seed)
    for i in range(n):
        x = rng.uniform(area[0], area[2])
        y = rng.uniform(area[1], area[3])
        s = rng.uniform(*size) * (0.6 + 0.4 * math.sin(t * 3 + i * 2))
        _spark(c, x, y, s, rgba(col, 0.75), t + i)


def _spark(c, x, y, r, col, t=0.0):
    r2 = r * (0.8 + 0.2 * math.sin(t * 4))
    c.line([(x - r2, y), (x + r2, y)], col, max(1, r2 * 0.16))
    c.line([(x, y - r2), (x, y + r2)], col, max(1, r2 * 0.16))
    c.line([(x - r2 * .45, y - r2 * .45), (x + r2 * .45, y + r2 * .45)], rgba(col, 0.5), 1)
    c.line([(x - r2 * .45, y + r2 * .45), (x + r2 * .45, y - r2 * .45)], rgba(col, 0.5), 1)


def textbox(c, x, y, w, h, text, size=34, bg="#FFF9F0", fg=INK, rot=0.0, tail=None):
    c.rounded(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 18, fill=bg, outline=INK, ow=4)
    c.text(x, y, text, size, fg, outline=None, ow=0, anchor="mm")
    if tail:
        tx, ty, dx, dy = tail
        c.poly([(x + tx - 10, y + ty - 4), (x + tx + 10, y + ty - 4),
                (x + tx + dx, y + ty + dy)], fill=bg, outline=INK, ow=4)
        c.poly([(x + tx - 8, y + ty - 6), (x + tx + 7, y + ty - 6),
                (x + tx + dx * 0.8, y + ty + dy * 0.8)], fill=bg)


def rays_warm(c, t=0.0):
    vgrad(c, [(0, "#FFD9A8"), (0.5, "#FFB99A"), (1, "#F78C9E")])
    rays(c, 640, 330, 30, "#FFF6DC", 0.28, 1300, 12, t, 0.01)
    soft_glow(c, 640, 330, 300, "#FFE6B8", 0.35)
    c.poly([(0, 0), (W, 0), (W, 120), (0, 150)], fill=rgba("#FF9FB0", 0.10))
    c.poly([(0, 620), (W, 620), (W, H), (0, H)], fill=rgba("#B04A6A", 0.12))


# ------------------------------------------------------------------ ACT 1
def sh_title(c, t, p):
    vgrad(c, [(0, "#2A1838"), (0.45, "#5B2C4A"), (1, "#2A1838")])
    rays(c, 640, 380, 26, "#FFB3C8", 0.16, 1200, 9, t * 0.6, 0.02)
    soft_clouds(c, t, "#FFC2D1", 0.10, 120, 300, 5)
    bokeh(c, 0, 0, W, H, 22, ["#FF9FB4", "#FFD9A0", "#C8A6FF"], 4, t, 10, 48, 0.18)
    hearts_float(c, t, 18, 3, (0, 0, W, 620), ("#FF6E93", "#FFB3C8"), (10, 30), 30)
    # title UI is drawn as overlay text via p['ui'] hook
    return


def ui_title(c, t, p):
    u = clamp(t / 0.5)
    pop = ease_out_back(clamp((t - 0.05) / 0.5), 2.2) - 1
    draw_title(c, t, "原创动画 MV", alpha=clamp(t / 0.25), size=150, y=300,
               pop=0.02 * math.sin(t * 2))
    c.text(640, 470, "每一句没说出口的话，都变成了心跳。", 26,
           rgba("#FFE3EC", clamp((t - 0.5) / 0.4)),
           outline=rgba("#3A2430", 0.6), ow=4)


def sh_phone_chat(c, t, p):
    vgrad(c, [(0, "#2A1B36"), (0.6, "#4A2C3E"), (1, "#1A1226")])
    bokeh(c, 0, 0, W, H, 20, ["#FF9FB4", "#FFD9A0"], 5, t, 16, 60, 0.20)
    # screen
    c.rounded(220, 26, 1060, 706, 38, fill="#FFFBF4", outline=INK, ow=6)
    c.rounded(220, 26, 1060, 118, 38, fill="#FFD7E2", outline=INK, ow=6)
    c.poly([(220, 90), (1060, 90), (1060, 118), (220, 118)], fill="#FFD7E2")
    c.circle(290, 72, 26, fill="#FFE8EE", outline=INK, ow=3)
    draw_heart(c, 290, 72, 14, "#FF6E93", "#FFF6EE", 2)
    c.text(340, 72, "阿澈", 40, INK, anchor="mm")
    c.text(1010, 72, "···", 40, rgba(INK, 0.6), anchor="mm")
    # date chip
    c.rounded(560, 140, 720, 178, 14, fill="#EFE9E2")
    c.text(640, 159, "23:47", 22, rgba(INK, 0.55))
    # her outgoing bubble
    c.rounded(590, 200, 1010, 292, 26, fill="#FFD7E2", outline=INK, ow=4)
    c.text(800, 246, "在吗？", 54, INK, anchor="mm")
    c.text(960, 310, "已读", 22, rgba(INK, 0.45), anchor="mm")
    # his typing bubble
    c.rounded(250, 340, 560, 430, 26, fill="#F0F1F5", outline=INK, ow=4)
    for i in range(3):
        yoff = 0.5 + 0.5 * math.sin(t * 6 + i * 1.2)
        c.circle(330 + i * 46, 386 - yoff * 6, 8, fill=rgba(INK, 0.35))
    c.text(250, 455, "对方正在输入…", 22, rgba(INK, 0.4), anchor="lm")
    c.rounded(590, 455, 1010, 620, 18, fill="#F7E2C8", outline=INK, ow=4)
    # photo card
    c.rounded(590, 455, 1010, 620, 18, fill="#F7E2C8", outline=INK, ow=4)
    c.poly([(600, 470), (1000, 470), (1000, 545), (600, 545)], fill="#FFC9A0")
    c.circle(920, 505, 22, fill="#FFE9A8")
    c.poly([(600, 545), (720, 500), (820, 540), (910, 495), (1000, 545), (1000, 560), (600, 560)],
           fill="#C97B7B")
    draw_heart(c, 660, 590, 12, "#FF6E93", "#FFF6EE", 2)
    c.text(685, 590, "去年夏天 · 海边", 17, rgba(INK, 0.55), anchor="lm")
    # heart cracking on the screen
    hx, hy = 640, 560
    draw_heart(c, hx, hy, 40, rgba("#FF8FA8", 0.85), "#FFE3EC", 3)
    c.line([(hx - 4, hy - 34), (hx + 10, hy - 4), (hx - 8, hy + 10), (hx + 12, hy + 36)],
           "#FFFBF4", 5)
    # input bar
    c.rounded(250, 640, 1030, 690, 22, fill="#F3EDE6", outline=INK, ow=3)
    c.text(280, 665, "❤", 22, rgba("#FF6E93", 0.8), anchor="lm")
    c.text(310, 665, "想说点什么…", 22, rgba(INK, 0.4), anchor="lm")
    c.circle(990, 665, 18, fill="#FF6E93", outline=INK, ow=2)
    hearts_float(c, t, 6, 5, (0, 0, W, 300), ("#FF9FB4",), (4, 10), 12)
def sh_face(c, t, p):
    bg = p.get("bg", "night")
    if bg == "night":
        vgrad(c, [(0, "#241B3C"), (0.5, "#3A2948"), (1, "#151022")])
        bokeh(c, 0, 0, W, H, 24, ["#FF9E7A", "#FFD9A0", "#8ECAE6"], 5, t, 14, 50, 0.20, 10)
        rain(c, 0, 0, W, H, 22, 21, t, -0.14, "#BFE0FF", 0.10, 320, (30, 90))
        glow(c, 980, 630, 380, "#FFB68A", 0.18)
    elif bg == "warm":
        rays_warm(c, t)
        bokeh(c, 0, 0, W, H, 18, ["#FFFFFF", "#FFE6B8", "#FFC2D1"], 7, t, 16, 50, 0.25)
        glow(c, 640, 280, 420, "#FFF4D6", 0.35)
    elif bg == "blue":
        vgrad(c, [(0, "#0E1630"), (0.55, "#1E2C4A"), (1, "#0A0F1E")])
        stars(c, 0, 0, W, H, 90, 4, t)
        bokeh(c, 0, 0, W, H, 14, ["#8ECAE6", "#B9A2E8"], 8, t, 10, 40, 0.14)
    elif bg == "window":
        vgrad(c, [(0, "#151B30"), (1, "#26334F")])
        if p.get("window_frame", True):
            window_unit(c, 140, 40, 1140, 560, t, ("#141C38", "#2F3E66"), "#E9D3B8", True,
                        13, moon=(980, 150, 40))
        rain(c, 0, 0, W, H, 30, 22, t, -0.18, "#CFE9FF", 0.14, 420, (20, 60))
    else:
        vgrad(c, [(0, "#1A1226"), (1, "#2C1A30")])
    x, y, s = p.get("pos", (500, 320, 240))
    s *= 0.62
    y += 18
    # soft foreground bokeh
    bokeh(c, 0, 480, W, 720, 7, ["#FFD2E0", "#B7E5FF"], 19, t, 14, 34, 0.10)
    draw_figure(c, "tao", x, y, s, pose=p.get("pose", "stand"), expr=p.get("expr", "sad"),
                tears=p.get("tears", 0.6), head_tilt=p.get("tilt", 0.0),
                look=p.get("look", (0, 0.2)), blush=p.get("blush", 0.6),
                show_arms=p.get("arms", False), blink=p.get("blink", 0.0))
    if p.get("phone"):
        phone(c, p["phone"][0], p["phone"][1], p["phone"][2], -0.2, t, "在吗？",
              replies=("已读",), typing=True)


def sh_room(c, t, p):
    room_night(c, t * p.get("tspd", 1.0))
    s = p.get("s", 120)
    x, y = p.get("pos", (420, 300))
    if p.get("tao", True):
        breathe = math.sin(t * 1.8) * 2
        c.ellipse(x, y + 2.5 * s - 6, 1.3 * s, 0.22 * s, fill=rgba("#3A2030", 0.22))
        draw_figure(c, "tao", x, y + breathe, s, pose=p.get("pose", "sit_knees"),
                    expr=p.get("expr", "sad"), tears=p.get("tears", 0.45),
                    head_tilt=p.get("tilt", -0.06), look=p.get("look", (0, 0.35)),
                    blush=p.get("blush", 0.55), body_dy=p.get("body_dy", 0.0))
        bl = catmull([(x - 1.5 * s, y + 1.98 * s), (x - 1.3 * s, y + 1.84 * s),
                      (x - 0.7 * s, y + 1.80 * s), (x, y + 1.84 * s),
                      (x + 0.8 * s, y + 1.80 * s), (x + 1.35 * s, y + 1.85 * s),
                      (x + 1.5 * s, y + 2.00 * s), (x + 0.8 * s, y + 2.07 * s),
                      (x - 0.3 * s, y + 2.04 * s), (x - 1.15 * s, y + 2.08 * s)],
                     8, closed=True)
        c.poly(bl, fill="#DB7F97", outline=INK, ow=4)
        c.line([(x - s, y + 1.80 * s), (x, y + 1.90 * s), (x + 1.08 * s, y + 1.79 * s)],
               rgba("#FFC2D1", 0.35), 8)
        bx, by = x + 1.95 * s, y + 1.5 * s
        c.ellipse(bx, by + 0.16 * s, 0.20 * s, 0.18 * s, fill="#F8E6D8", outline=INK, ow=3)
        c.ellipse(bx, by, 0.13 * s, 0.12 * s, fill="#F8E6D8", outline=INK, ow=3)
        for ex in (-0.085, 0.085):
            c.ellipse(bx + ex * s, by - 0.18 * s, 0.042 * s, 0.12 * s,
                      fill="#F8E6D8", outline=INK, ow=3)
        c.circle(bx - 0.045 * s, by, 0.018 * s, fill=INK)
        c.circle(bx + 0.045 * s, by, 0.018 * s, fill=INK)
    if p.get("imps", 3):
        for i, (ix, iy, rr) in enumerate(((x - 155, y - 50, 25), (x + 190, y - 48, 19),
                                          (x + 244, y + 92, 14))[:p.get("imps", 3)]):
            draw_yiyi(c, ix, iy + math.sin(t * 1.6 + i) * 5, rr,
                      "sad" if i == 0 else "neutral", t + i, 0.9)
    if p.get("phone_lie"):
        phone(c, p["phone_lie"][0], p["phone_lie"][1], 0.38, -1.4, t, "在吗？",
              replies=("已读",), typing=False)


def sh_insert(c, t, p):
    kind = p["kind"]
    if kind == "read":
        vgrad(c, [(0, "#2A1B36"), (0.6, "#3A2438"), (1, "#151022")])
        bokeh(c, 0, 0, W, H, 18, ["#FF9FB4", "#8ECAE6"], 5, t, 18, 60, 0.16)
        c.rounded(196, 112, 1084, 606, 42, fill="#241C2A", outline="#120C18", ow=6)
        c.rounded(232, 146, 1048, 572, 26, fill="#FFF9F1")
        c.rounded(232, 146, 1048, 220, 26, fill="#FFD7E2")
        c.poly([(232, 196), (1048, 196), (1048, 220), (232, 220)], fill="#FFD7E2")
        c.text(272, 182, "阿澈", 32, INK, anchor="lm")
        c.text(1000, 182, "23:47", 22, rgba(INK, 0.45), anchor="rm")
        # her bubble
        c.rounded(600, 250, 1010, 340, 22, fill="#FFD7E2", outline=INK, ow=3)
        c.text(805, 295, "在吗？", 46, INK)
        c.text(970, 362, "已读", 22, rgba(INK, 0.45), anchor="mm")
        # typing
        c.rounded(272, 400, 560, 482, 22, fill="#F0F1F5", outline=INK, ow=3)
        for i in range(3):
            c.circle(348 + i * 44, 441, 7, fill=rgba(INK, 0.35 + 0.1 * math.sin(t * 5 + i)))
        # cracked heart on screen
        hx, hy = 800, 470
        draw_heart(c, hx, hy, 58, rgba("#FF8FA8", 0.9), "#FFE3EC", 3)
        c.line([(hx - 6, hy - 52), (hx + 14, hy - 10), (hx - 10, hy + 10), (hx + 16, hy + 54)],
               "#FFF9F1", 6)
        c.text(640, 540, "然后，就没有然后了", 22, rgba(INK, 0.4), anchor="mm")
    elif kind == "weight":
        vgrad(c, [(0, "#1B1530"), (0.6, "#2B1D45"), (1, "#120E1F")])
        rays(c, 640, 300, 18, "#B9A2E8", 0.10, 1000, 3, t, 0.01)
        draw_figure(c, "tao", 640, 380, 130, pose="shrug", expr="worried", tears=0.2)
        c.text(640, 300, "？", 260, rgba("#CBB4F2", 0.9), outline=rgba("#5E4386", 0.9), ow=10)
        c.rounded(820, 430, 1080, 530, 18, fill="#FFE9A8", outline=INK, ow=5)
        c.text(950, 480, "疑虑 100t", 34, INK)
        for i in range(6):
            draw_yiyi(c, 300 + i * 130, 500 + math.sin(t * 2 + i) * 8, 12 + i * 2, "sad",
                      t + i, 0.8)
    elif kind == "typing":
        vgrad(c, [(0, "#F6E6D6"), (0.6, "#FFD9C4"), (1, "#E7B9AE")])
        bokeh(c, 0, 0, W, H, 16, ["#FFD9A0", "#FFFFFF"], 3, t, 20, 60, 0.3)
        c.rounded(230, 90, 1050, 630, 36, fill="#241C2A", outline="#120C18", ow=6)
        c.rounded(266, 124, 1014, 596, 22, fill="#FFFBF4")
        c.text(286, 160, "阿澈", 26, rgba(INK, 0.5), anchor="lm")
        c.rounded(300, 220, 980, 400, 26, fill="#FFF7EC", outline=INK, ow=4)
        c.text(640, 295, "不要跟我分手", 54, INK)
        c.line([(560, 330), (562, 370)], rgba("#FF6E93", 0.8), 3)
        c.text(640, 360, "（长按删除）", 22, rgba(INK, 0.4))
        # floating deleted characters
        for i, ch in enumerate("不要跟我分手"):
            c.text(320 + i * 120, 520 - i * 20 + math.sin(t * 3 + i) * 8, ch, 40,
                   rgba("#FF6E93", 0.55), outline=rgba("#FFF6EE", 0.6), ow=3,
                   rot=0.06 * (i - 2))
        c.text(640, 585, "发送", 22, rgba("#FF6E93", 0.9), anchor="mm")
    elif kind == "clock":
        vgrad(c, [(0, "#1A1330"), (1, "#2C1D3E")])
        c.circle(640, 340, 170, fill="#FFF6E8", outline=INK, ow=8)
        for i in range(12):
            a = i / 12 * 6.283 - 1.57
            c.line([(640 + math.cos(a) * 135, 340 + math.sin(a) * 135),
                    (640 + math.cos(a) * 152, 340 + math.sin(a) * 152)], INK, 4)
        c.line([(640, 340), (640 + math.cos(-1.57) * 100, 340 + math.sin(-1.57) * 100)], INK, 8)
        c.line([(640, 340), (640 + math.cos(0.3) * 70, 340 + math.sin(0.3) * 70)], INK, 5)
        c.circle(640, 340, 9, fill=HOT)
        c.text(640, 560, "03:12", 64, "#FFD9E4", outline=INK, ow=5)
def sh_float_text(c, t, p):
    # dreamy typography shot
    vgrad(c, [(0, "#2A1838"), (0.5, "#4A2440"), (1, "#1A1226")])
    rays(c, 640, 360, 20, "#FFB3C8", 0.12, 1100, 5, t, 0.01)
    for i, (x, y, txt, sz) in enumerate(p.get("texts", [])):
        c.text(x, y, txt, sz, rgba("#FFF0F4", 0.9), outline=rgba("#3A2430", 0.8), ow=6,
               rot=0.05 * (i - 1))


# ------------------------------------------------------------------ ACT 2
def sh_doorway(c, t, p):
    vgrad(c, [(0, "#120D1A"), (0.5, "#2A1C30"), (1, "#0A0710")])
    # doorway glow
    c.rounded(400, 20, 910, 640, 6, fill="#3A2A32")
    c.rounded(420, 36, 890, 640, 4, fill="#FFD9A0")
    rect_vgrad(c, 420, 36, 890, 640, [(0, "#FFF6E0"), (0.55, "#FFD9A0"), (1, "#D98E63")], 28)
    rays(c, 650, 120, 12, "#FFF6DC", 0.22, 500, 7, t, 0.0)
    # door panel closing
    door = [(420, 36), (830, 50), (818, 640), (420, 640)]
    c.poly(door, fill="#2A1E24", outline="#170F1A", ow=6)
    c.poly([(430, 60), (820, 74), (810, 628), (430, 628)], fill="#3A2A30")
    # bright sliver
    c.poly([(830, 50), (890, 60), (890, 620), (818, 640)], fill=rgba("#FFF0CE", 0.95))
    c.line([(832, 52), (888, 62)], rgba("#FFFFFF", 0.9), 2)
    # hand gripping the edge
    c.capsule((760, 400), (838, 390), 17, fill="#1A1220", outline="#0E0912", ow=2)
    for i in range(4):
        c.capsule((838, 390 + i * 4), (862, 372 + i * 10), 6.5, fill="#1A1220")
    soft_glow(c, 855, 385, 30, "#FFE0B0", 0.25)
    # light spill on floor
    c.poly([(420, 640), (890, 640), (1040, 720), (250, 720)], fill=rgba("#FFD9A0", 0.22))
    c.ellipse(650, 700, 220, 30, fill=rgba("#FFE9C4", 0.12))
    # dropped key
    c.circle(940, 690, 10, fill=rgba("#FFD166", 0.7), outline=rgba("#8A6A3A", 0.6), ow=2)
    c.line([(948, 690), (976, 694)], rgba("#FFD166", 0.7), 3)
    c.text(650, 672, "门关上的那一刻，世界安静得可怕", 20, rgba("#FFE3EC", 0.45))
def sh_mouth(c, t, p):
    vgrad(c, [(0, "#1A1226"), (1, "#2C1A30")])
    bokeh(c, 0, 0, W, H, 12, ["#FF9E7A"], 2, t, 30, 80, 0.12)
    draw_figure(c, "che", 640, 320, 180, pose="stand", expr="sad", head_only=True,
                head_tilt=0.05)
    # mute icon + sound ripples
    c.circle(1000, 240, 50, fill=rgba("#1A1226", 0.7), outline=rgba("#FFE3EC", 0.7), ow=3)
    c.line([(975, 240), (1025, 240)], rgba("#FFE3EC", 0.9), 4)
    for i in range(3):
        c.ellipse(640, 520, 80 + i * 60 + (t * 120 % 60), 20 + i * 12,
                  fill=None, outline=rgba("#FFB3C8", 0.20), ow=2)


def sh_face_drop(c, t, p):
    vgrad(c, [(0, "#2A1B36"), (1, "#161020")])
    bokeh(c, 0, 0, W, H, 18, ["#FF9E7A", "#8ECAE6"], 6, t, 20, 60, 0.14)
    draw_figure(c, "tao", 600, 340, 175, pose="cover_face", expr="cry",
                tears=1.0, head_tilt=0.1, look=(0, 0.3), show_arms=True)
    # desaturation wash handled by p['grade']
    return


def sh_typography(c, t, p):
    vgrad(c, [(0, "#1A1226"), (0.5, "#3A1E33"), (1, "#120C18")])
    rays(c, 640, 420, 22, "#FF6E93", 0.16, 1200, 6, t, 0.02)
    rng = random.Random(4)
    for i in range(20):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(220, 620)
        x, y = 640 + math.cos(a) * r, 460 + math.sin(a) * r * 0.8
        sz = rng.uniform(14, 50)
        pts = [(x, y), (x + sz, y + sz * 0.3), (x + sz * 0.4, y + sz)]
        c.poly(pts, fill=rgba("#FFE3EC", 0.16), outline=rgba("#FFF6EE", 0.45), ow=2)
    # broken heart low
    hx, hy = 640, 470
    draw_heart(c, hx, hy, 120, rgba("#FF6E93", 0.9), "#FFE3EC", 5, rot=0.04)
    c.line([(hx - 22, hy - 92), (hx + 18, hy - 22), (hx - 14, hy + 20), (hx + 24, hy + 94)],
           "#2A1020", 7)
    c.line([(hx - 18, hy - 92), (hx + 20, hy - 18)], rgba("#FFFFFF", 0.45), 2)
    # soft plate behind the slam text
    c.rounded(150, 80, 1130, 300, 34, fill=rgba("#120C18", 0.35))
    c.text(640, 300, "像玻璃一样，砸在心口", 24, rgba("#FFD9E4", 0.7))
def sh_void_clone(c, t, p):
    vgrad(c, [(0, "#151022"), (0.5, "#2A1B36"), (1, "#0C0912")])
    bokeh(c, 0, 0, W, H, 16, ["#B9A2E8"], 9, t, 18, 60, 0.12)
    draw_figure(c, "tao", 640, 330, 155, pose="stand_shy", expr="worried", tears=0.2)
    clones = ((230, 250, 58), (1030, 230, 52), (200, 540, 50), (1060, 540, 54))
    for i, (x, y, sc) in enumerate(clones):
        c.ellipse(x, y + 2.5 * sc, 1.2 * sc, 0.2 * sc, fill=rgba("#000000", 0.2))
        draw_figure(c, "tao", x, y + math.sin(t * 1.4 + i) * 6, sc, pose="stand_shy",
                    expr="sad", blush=0.3, head_tilt=0.1 * math.sin(t + i))
        c.text(x + sc * 0.9, y - sc * 1.0, "？", 26, rgba("#CBB4F2", 0.7),
               outline=rgba("#5E4386", 0.5), ow=3)
    for i in range(9):
        x = 120 + (i * 130) % 1040
        y = 120 + (i * 77) % 120
        c.text(x, y, "是不是…", 17, rgba("#CBB4F2", 0.22), rot=0.08 * (i % 5 - 2))
def sh_weight_heavy(c, t, p):
    vgrad(c, [(0, "#1B1530"), (0.7, "#120E1F")])
    glow(c, 640, 380, 300, "#7A4FA8", 0.22)
    # enormous question mark presses down
    c.line([(640, 300), (640, 372)], "#2A1B36", 8)
    c.text(640, 180, "？", 300, "#C4A8F0", outline="#4A3160", ow=12)
    draw_figure(c, "tao", 640, 450, 110, pose="shrug", expr="sad", tears=0.6,
                lean=0.1, head_tilt=-0.12)
    c.ellipse(640, 660, 200, 26, fill=rgba("#000000", 0.22))
    # tag
    c.rounded(900, 250, 1150, 350, 18, fill="#FFE9A8", outline=INK, ow=5)
    c.text(1025, 300, "100t", 52, INK)
    c.text(1025, 335, "疑心 · 自重", 18, rgba(INK, 0.6))
    for i in range(4):
        draw_yiyi(c, 360 + i * 170, 560 + math.sin(t * 2 + i) * 10, 15, "neutral", t + i, 0.85)
    # impact lines
    for i in range(6):
        a = -0.6 + i * 0.24
        c.line([(640 + math.cos(a) * 220, 300 + math.sin(a) * 30),
                (640 + math.cos(a) * 300, 300 + math.sin(a) * 45)],
               rgba("#FFD9E4", 0.25), 3)
def sh_classroom(c, t, p):
    classroom(c, t)
    # sunlight dust
    bokeh(c, 700, 80, 1200, 500, 14, ["#FFF3C4"], 3, t, 3, 12, 0.35)
    c.ellipse(300, 700, 260, 30, fill=rgba("#8A5A46", 0.25))
    draw_figure(c, "tao", 310, 300, 110, pose="stand_shy", expr="shy", blush=0.8,
                head_tilt=-0.12, look=(0.4, 0.0))
    # she peeks from behind a bookshelf
    c.rounded(330, 90, 560, 640, 8, fill="#8A5A46", outline="#5A3A2A", ow=6)
    for sy in (210, 340, 470):
        c.line([(338, sy), (552, sy)], "#5A3A2A", 8)
        rng = random.Random(sy)
        x = 348
        while x < 540:
            bw = rng.uniform(12, 24); bh = rng.uniform(50, 80)
            col = ["#E07A5F", "#81B29A", "#F2CC8F", "#5C6B8A"][rng.randrange(4)]
            c.poly([(x, sy - bh), (x + bw, sy - bh), (x + bw, sy), (x, sy)], fill=col,
                   outline="#4A3340", ow=2)
            x += bw + rng.uniform(2, 6)


def sh_books(c, t, p):
    classroom(c, t)
    # books falling
    rng = random.Random(7)
    for i in range(8):
        x = 820 + rng.uniform(-180, 180)
        y = 300 + (t * 260 + i * 70) % 300
        c.poly([(x, y), (x + 34, y - 6), (x + 38, y + 10), (x + 4, y + 16)],
               fill=["#E07A5F", "#81B29A", "#F2CC8F"][i % 3], outline=INK, ow=2)
    draw_figure(c, "tao", 640, 340, 180, pose="cover_face", expr="surprise",
                look=(0, 0.2))


def sh_inner_voice(c, t, p):
    vgrad(c, [(0, "#F3E2CC"), (1, "#E3C4AE")])
    bokeh(c, 0, 0, W, H, 10, ["#FFF6DC"], 2, t, 24, 70, 0.3)
    draw_figure(c, "tao", 500, 340, 200, pose="stand_shy", expr="worried",
                head_tilt=-0.08, look=(0.3, 0.2))
    # thought bubble
    c.circle(800, 235, 14, fill="#FFFDF8", outline=INK, ow=3)
    c.circle(855, 200, 20, fill="#FFFDF8", outline=INK, ow=3)
    c.rounded(830, 70, 1240, 230, 32, fill="#FFFDF8", outline=INK, ow=5)
    c.text(1035, 128, "是不是我太闷了…", 34, INK)
    c.text(1035, 180, "他会不会觉得我很无聊？", 22, rgba(INK, 0.55))
    c.text(760, 120, "？", 60, rgba(INK, 0.15))


def sh_split_panels(c, t, p):
    # two-panel comparison
    vgrad(c, [(0, "#2A2140"), (1, "#1A1226")])
    c.poly([(0, 0), (620, 0), (560, 720), (0, 720)], fill="#F6E0C8")
    c.poly([(660, 0), (1280, 0), (1280, 720), (600, 720)], fill="#1E2C4A")
    c.line([(640, 0), (580, 720)], INK, 8)
    c.text(300, 80, "她想要的", 28, rgba("#7A4A44", 0.8))
    c.text(980, 80, "他以为的", 28, rgba("#CFE0FF", 0.7))
    draw_figure(c, "tao", 300, 300, 130, pose="heart_hands", expr="shy")
    draw_figure(c, "che", 980, 300, 120, pose="shrug", expr="neutral")


def sh_orbits(c, t, p):
    vgrad(c, [(0, "#0E1630"), (0.6, "#1E2C4A"), (1, "#0A0F1E")])
    stars(c, 0, 0, W, H, 60, 3, t)
    cx, cy = 640, 350
    for i, (r, col, sp) in enumerate(((210, "#FF9FB4", 0.5), (280, "#8ECAE6", -0.35))):
        c.ellipse(cx, cy, r, r * 0.42, fill=None, outline=rgba(col, 0.30), ow=2)
        a = t * sp + i * 2
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.42
        c.circle(x, y, 26, fill=col, outline=INK, ow=3)
        c.circle(x, y, 12, fill=rgba("#FFFFFF", 0.4))
    c.circle(cx, cy, 40, fill="#FFD9A0", outline=INK, ow=4)
    c.text(640, 610, "对爱情的观点，好像不在一个轨道", 26, rgba("#DFF1FF", 0.8),
           outline=rgba("#0A0F1E", 0.6), ow=3)


def sh_stick(c, t, p):
    vgrad(c, [(0, "#6B4A3A"), (1, "#3A2820")])
    # desk
    c.poly([(0, 0), (W, 0), (W, H), (0, H)], fill="#8A5A42")
    for i in range(10):
        c.line([(i * 150, 0), (i * 150 - 80, 720)], rgba("#5A3A2A", 0.35), 4)
    # notebook
    c.poly([(120, 30), (1160, 10), (1180, 690), (140, 710)], fill="#FFFDF7",
           outline=INK, ow=5)
    for y in range(90, 690, 38):
        c.line([(160, y), (1150, y - 10)], rgba("#8ECAE6", 0.25), 2)
    c.line([(190, 30), (210, 710)], rgba("#FF9FB4", 0.5), 3)
    # doodles: big heart
    draw_heart(c, 980, 160, 46, rgba("#FFB3C8", 0.55), rgba("#FF6E93", 0.7), 3, rot=0.1)
    # two stick figures
    for i, (x, col) in enumerate(((470, "#5C6B8A"), (760, "#C97B9E"))):
        c.circle(x, 300, 34, fill=None, outline=col, ow=6)
        c.line([(x, 334), (x, 450)], col, 6)
        c.line([(x, 365), (x - 55, 420)], col, 6)
        c.line([(x, 365), (x + 55, 420)], col, 6)
        c.line([(x, 450), (x - 40, 530)], col, 6)
        c.line([(x, 450), (x + 40, 530)], col, 6)
    c.line([(560, 390), (670, 400)], rgba("#FF6E93", 0.7), 4)
    draw_heart(c, 615, 380, 12, "#FF6E93", "#FFF6EE", 2)
    # eraser wiping the second figure
    ex = 760 + math.sin(t * 1.5) * 14
    c.rounded(ex - 90, 260, ex + 90, 560, 14, fill=rgba("#FFFDF7", 0.72))
    c.rounded(ex - 90, 260, ex + 90, 330, 10, fill="#FFB3C8", outline=INK, ow=4)
    # hand holding eraser
    hand(c, ex + 100, 300, 1.1, 0.2, 1)
    # pencil
    c.poly([(180, 640), (300, 610), (312, 626), (192, 656)], fill="#FFD166", outline=INK, ow=3)
    c.poly([(300, 610), (320, 604), (312, 626)], fill="#F2C8A0", outline=INK, ow=3)
def sh_heart_split(c, t, p):
    vgrad(c, [(0, "#1A1226"), (0.6, "#3A1E33"), (1, "#120C18")])
    rays(c, 640, 340, 16, "#FF6E93", 0.12, 1000, 8, t, 0.02)
    # two half hearts
    for sd in (-1, 1):
        hx = 640 + sd * (40 + t * 40)
        pts = heart_pts(hx, 340, 150, 0.05 * sd)
        c.poly(pts, fill=rgba("#FF6E93", 0.9), outline="#FFE3EC", ow=5)
        c.poly([(hx - 300, 300), (hx + 300, 300), (hx + 300, 380), (hx - 300, 380)],
               fill=rgba("#1A1226", 0.55))
    c.text(640, 580, "喜欢，也会被怀疑切开", 24, rgba("#FFD9E4", 0.75),
           outline=rgba("#1A1226", 0.6), ow=3)


def sh_ink(c, t, p):
    vgrad(c, [(0, "#0E1630"), (0.5, "#16305A"), (1, "#081020")])
    # ink blobs
    rng = random.Random(3)
    for i in range(10):
        x = 640 + math.cos(t * 0.4 + i) * (120 + i * 40)
        y = 360 + math.sin(t * 0.3 + i * 1.7) * 160
        r = 30 + i * 12
        c.poly([(x + math.cos(a) * r * (0.8 + 0.3 * math.sin(a * 3 + t)),
                 y + math.sin(a) * r * (0.8 + 0.3 * math.cos(a * 2 + t)))
                for a in [k / 18 * 6.283 for k in range(18)]],
               fill=rgba("#2A5C9A", 0.18), outline=rgba("#8ED7FF", 0.25), ow=2)
    draw_figure(c, "tao", 640, 380, 120, pose="stand_shy", expr="sad", tears=0.4)


# ------------------------------------------------------------------ ACT 5/6
def sh_run(c, t, p):
    rainy_street(c, t)
    # running figure
    bob = abs(math.sin(t * 6)) * 10
    draw_figure(c, "tao", 420 + (t * 60) % 200, 300 - bob, 90, pose="run",
                expr="determined", flip=False, lean=0.12)
    # rain splash lights behind
    for i in range(3):
        soft_glow(c, 300 + i * 340, 560, 90, "#FFC98A", 0.10)
    # splashes
    for i in range(6):
        water_ripple(c, 300 + i * 130, 660, 30, t * 2 + i * 0.4)


def sh_wait(c, t, p):
    rainy_street(c, t)
    # warm pool under streetlight
    soft_glow(c, 860, 420, 220, "#FFC98A", 0.30)
    draw_figure(c, "che", 860, 330, 105, pose="stand", expr="worried", blush=0.3,
                head_tilt=0.05)
    # two warm drinks held low
    hand(c, 800, 545, 0.7, 0.2, -1)
    for i, x in enumerate((765, 830)):
        c.rounded(x - 22, 552, x + 22, 626, 9, fill="#FFF3DC", outline=INK, ow=3)
        c.rounded(x - 19, 584, x + 19, 610, 4, fill="#C97B52")
        c.line([(x, 552), (x - 4, 540), (x + 2, 528)], rgba("#FFFFFF", 0.3), 3)
    # phone in his pocket, time
    c.text(1120, 640, "19:47", 26, rgba("#FFF3DC", 0.6))


def sh_sleeve_grab(c, t, p):
    rainy_street(c, t)
    soft_glow(c, 620, 420, 260, "#FFC98A", 0.22)
    draw_figure(c, "che", 720, 330, 105, pose="hold_l", expr="surprise", head_tilt=0.05)
    draw_figure(c, "tao", 470, 360, 100, pose="reach", expr="worried", tears=0.5,
                head_tilt=-0.1, lean=0.05)
    # clasped hands / sleeve
    hand(c, 585, 466, 0.78, 0.1, 1)
    c.poly([(575, 440), (645, 430), (655, 500), (585, 512)], fill="#F5C24F",
           outline=INK, ow=4)
    for i in range(3):
        c.line([(590, 452 + i * 18), (648, 445 + i * 18)], rgba("#DFA637", 0.8), 5)
    # speed lines
    for i in range(12):
        c.line([(300 + i * 70, 80), (260 + i * 70, 240)], rgba("#FFF6E8", 0.10), 2)
def sh_jacket(c, t, p):
    rays_warm(c, t)
    # his jacket draped over her shoulders
    s = 145
    x, y = 640, 340
    for sd in (-1, 1):
        j = [(x + sd * 0.62 * s, y + 1.0 * s), (x + sd * 1.55 * s, y + 0.62 * s),
             (x + sd * 2.2 * s, y + 0.95 * s), (x + sd * 2.35 * s, y + 3.4 * s),
             (x + sd * 0.75 * s, y + 3.6 * s)]
        c.poly(j, fill="#F5C24F", outline=OUT, ow=6)
        c.line([(x + sd * 1.05 * s, y + 1.1 * s), (x + sd * 1.25 * s, y + 3.3 * s)],
               rgba("#DFA637", 0.8), 8)
    # collar
    c.line([(x - 0.95 * s, y + 0.85 * s), (x - 0.35 * s, y + 1.22 * s),
            (x, y + 1.0 * s), (x + 0.35 * s, y + 1.22 * s), (x + 0.95 * s, y + 0.85 * s)],
           "#DFA637", 0.18 * s)
    draw_figure(c, "tao", x, y, s, pose="heart_hands", expr="shy", blush=1.0,
                tears=0.2, head_tilt=0.06)
    # hanging sleeve
    c.capsule((x + 1.55 * s, y + 1.2 * s), (x + 1.9 * s, y + 2.6 * s), 0.22 * s,
              fill="#F5C24F", outline=OUT, ow=5)
    # rain drops reversing upward
    for i in range(18):
        xx = 100 + i * 60
        yy = 640 - ((t * 120 + i * 70) % 560)
        c.circle(xx, yy, 2.2, fill=rgba("#DFF4FF", 0.55))
    hearts_float(c, t, 6, 6, (250, 80, 1050, 380), ("#FF9FB4",), (4, 10), 12)
def sh_eyes_reverse(c, t, p):
    vgrad(c, [(0, "#1B2C4A"), (1, "#2F3E66")])
    bokeh(c, 0, 0, W, H, 16, ["#FFC98A", "#FFE3B0"], 4, t, 20, 60, 0.2)
    draw_figure(c, "tao", 640, 340, 300, pose="stand", expr="surprise",
                head_only=True, look=(0.1, -0.2), blush=0.9)
    # tears floating up
    for i in range(8):
        x = 520 + i * 24
        y = 520 - ((t * 120 + i * 60) % 400)
        c.ellipse(x, y, 4, 6, fill=rgba("#BFE9FF", 0.8))


def sh_umbrella(c, t, p):
    rainy_street(c, t)
    umbrella(c, 760, 170, 168, "#FF6E93", 0.0)
    draw_figure(c, "che", 690, 335, 122, pose="hold_l", expr="smile", flip=True)
    draw_figure(c, "tao", 825, 350, 116, pose="stand_shy", expr="shy",
                head_tilt=-0.26, lean=-0.12, blush=0.9)
    soft_glow(c, 760, 420, 240, "#FFB68A", 0.16)
    # falling water off the canopy
    for i in range(8):
        x = 560 + i * 56
        c.line([(x, 330), (x - 20, 600 + (i % 3) * 30)], rgba("#DFF4FF", 0.22), 2)
def sh_cheek(c, t, p):
    vgrad(c, [(0, "#1B2C4A"), (0.5, "#2A3A5C"), (1, "#141A2C")])
    bokeh(c, 0, 0, W, H, 20, ["#FFC98A", "#FF9E7A"], 6, t, 12, 40, 0.2)
    # large faces in profile-ish
    draw_figure(c, "tao", 760, 320, 200, pose="stand", expr="shy", tears=0.9,
                head_only=True, head_tilt=-0.16, blush=1.0, look=(-0.3, 0.1))
    # his hand touching her cheek
    hand(c, 610, 390, 1.6, -0.5, 1)
    # warm rim
    soft_glow(c, 620, 420, 120, "#FFD9A0", 0.12)


def sh_puddle(c, t, p):
    vgrad(c, [(0, "#2A3A5C"), (0.6, "#3B4A6A"), (1, "#141A2C")])
    # wet ground
    c.poly([(0, 520), (W, 520), (W, 720), (0, 720)], fill="#1E2740")
    c.ellipse(640, 640, 520, 74, fill=rgba("#2E3D5E", 0.9))
    c.ellipse(640, 640, 480, 60, fill=None, outline=rgba("#FFD9A0", 0.15), ow=2)
    # reflection
    draw_figure(c, "tao", 640, 360, 125, pose="stand_shy", expr="happy", flip=True)
    c.poly([(400, 700), (880, 700), (820, 640), (460, 640)], fill=rgba("#28405E", 0.5))
    # flowers blooming in puddle
    for i in range(14):
        x = 300 + i * 48
        y = 640 + math.sin(i) * 14
        s = 8 + (i % 3) * 3
        for k in range(5):
            a = k / 5 * 6.283 + t
            c.circle(x + math.cos(a) * s, y + math.sin(a) * s * 0.5, s * 0.6,
                     fill=rgba("#FFB3C8", 0.7))
        c.circle(x, y, s * 0.4, fill=rgba("#FFE9A8", 0.9))


def sh_embrace(c, t, p):
    rainy_street(c, t)
    soft_glow(c, 660, 380, 260, "#FFC98A", 0.25)
    draw_figure(c, "che", 600, 320, 120, pose="hug_air", expr="smile")
    draw_figure(c, "tao", 720, 345, 110, pose="heart_hands", expr="happy",
                head_tilt=-0.3, lean=-0.1)
    # hearts
    hearts_float(c, t, 12, 9, (400, 100, 900, 500), ("#FF9FB4", "#FFD1DC"), (8, 20), 20)
    umbrella(c, 680, 180, 250, "#FF6E93", 0.0)


def sh_canopy(c, t, p):
    # looking up into umbrella
    vgrad(c, [(0, "#2A3A5C"), (0.55, "#4A5A7A"), (1, "#1B2236")])
    rain(c, 0, 0, W, H, 70, 12, t, -0.3, "#DFF4FF", 0.3)
    cx, cy = 640, 250
    for i in range(8):
        a0 = math.pi + i * math.pi / 8
        a1 = a0 + math.pi / 8
        col = "#FF6E93" if i % 2 == 0 else "#FF8FA8"
        pts = [(cx, cy)]
        for k in range(6):
            a = a0 + (a1 - a0) * k / 5
            pts.append((cx + math.cos(a) * 620, cy + math.sin(a) * 620))
        pts.append((cx, cy + 60))
        c.poly(pts, fill=col, outline=INK, ow=5)
    c.circle(cx, cy, 22, fill="#FFD166", outline=INK, ow=4)
    # rain sliding off
    for i in range(10):
        x = 100 + i * 120
        c.line([(x, 500), (x - 30, 720)], rgba("#DFF4FF", 0.35), 3)


def sh_spiral(c, t, p):
    vgrad(c, [(0, "#0E1630"), (0.5, "#24305A"), (1, "#0A0F1E")])
    stars(c, 0, 0, W, H, 120, 6, t)
    cx, cy = 640, 360
    for i in range(26):
        a = i * 0.55 + t * 0.8
        r = 30 + i * 18
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.8
        c.circle(x, y, max(1, 8 - i * 0.22), fill=rgba("#FFD9E4", 0.7 - i * 0.02))
    soft_glow(c, cx, cy, 260, "#FF9FB4", 0.3)
    draw_figure(c, "tao", 640, 500, 55, pose="up", expr="happy", head_only=False)


# ------------------------------------------------------------------ ACT 7/8
def sh_rooftop(c, t, p):
    rooftop(c, t)
    if p.get("who", "tao") in ("tao", "both"):
        draw_figure(c, "tao", p.get("tx", 760), p.get("ty", 380), p.get("ts", 105),
                    pose=p.get("tpose", "stand_shy"), expr=p.get("texpr", "worried"),
                    head_tilt=p.get("ttilt", 0.04))
    if p.get("who") == "both":
        draw_figure(c, "che", p.get("cx", 500), p.get("cy", 380), p.get("cs", 105),
                    pose=p.get("cpose", "stand"), expr=p.get("cexpr", "smile"))
    if p.get("cake"):
        x, y = p.get("cake")
        c.rounded(x - 34, y - 12, x + 34, y + 24, 8, fill="#FFF3DC", outline=INK, ow=3)
        c.rounded(x - 34, y - 22, x + 34, y - 8, 8, fill="#FFC2D1", outline=INK, ow=3)
        c.line([(x, y - 22), (x, y - 40)], "#8A5A46", 2.5)
        c.ellipse(x, y - 44, 5, 7, fill="#FFD166", outline=INK, ow=1.5)
        soft_glow(c, x, y - 44, 30, "#FFD166", 0.5)


def sh_confession(c, t, p):
    vgrad(c, [(0, "#101733"), (0.45, "#2A2B55"), (1, "#3A2A50")])
    stars(c, 0, 0, W, H, 100, 7, t)
    soft_glow(c, 900, 200, 240, "#FFF2C9", 0.22)
    draw_figure(c, "che", 780, 340, 145, pose="stand", expr="smile", head_tilt=0.06)
    draw_figure(c, "tao", 480, 370, 132, pose="cover_face", expr="surprise",
                blush=1.0, look=(0.3, 0))
    # ribbon of words from him to her
    pts = catmull([(790, 270), (720, 240), (650, 285), (580, 250), (500, 300), (420, 280)],
                  10, closed=False)
    c.line(pts, rgba("#FFD9A0", 0.9), 8)
    c.line(pts, rgba("#FFF6EE", 0.9), 3)
    for i, (x, y, sz) in enumerate(((700, 245, 16), (610, 280, 20), (520, 265, 15))):
        draw_heart(c, x, y, sz, rgba("#FF6E93", 0.95), "#FFF6EE", 2, rot=0.2 * i)
    # speech bubble
    c.rounded(830, 120, 1180, 240, 26, fill="#FFF9F0", outline=INK, ow=4)
    c.poly([(860, 235), (910, 235), (880, 280)], fill="#FFF9F0", outline=INK, ow=4)
    c.text(1005, 178, "我喜欢你", 34, INK)
    c.text(1005, 215, "很久了。", 22, rgba(INK, 0.55))
    hearts_float(c, t, 8, 11, (300, 60, 1000, 400), ("#FF9FB4",), (6, 16), 16)
def sh_eyes_confess(c, t, p):
    vgrad(c, [(0, "#0E1630"), (1, "#2A2B55")])
    bokeh(c, 0, 0, W, H, 14, ["#FFD9A0", "#FF9FB4"], 3, t, 20, 60, 0.15)
    draw_figure(c, "che", 640, 340, 240, pose="stand", expr="smile", head_only=True,
                head_tilt=0.03, sparkle_eyes=True)
    # little hearts in eyes handled by sparkle; add glints
    c.text(640, 640, "你终于说出口", 40, rgba("#FFF3DC", 0.9), outline=INK, ow=5)


def sh_galaxy(c, t, p):
    vgrad(c, [(0, "#120C22"), (0.5, "#2A1838"), (1, "#0A0710")])
    cx, cy = 640, 360
    # radial burst of hearts
    for i in range(46):
        a = i * 0.62 + t * 0.5
        r = 60 + (i * 13 + t * 90) % 420
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r * 0.75
        draw_heart(c, x, y, 5 + (i % 5) * 3, rgba("#FF6E93", 0.85), "#FFD9E4", 1.2,
                   rot=a, shine=False)
    soft_glow(c, cx, cy, 220, "#FF6E93", 0.35)
    draw_figure(c, "tao", 640, 430, 95, pose="cover_face", expr="shy", blush=1.0)
    sparkles(c, t, 24, 6, (200, 100, 1080, 550))


def sh_cover_face(c, t, p):
    vgrad(c, [(0, "#1A1226"), (1, "#2C1A30")])
    bokeh(c, 0, 0, W, H, 18, ["#FF9FB4", "#FFD9A0"], 4, t, 20, 60, 0.2)
    draw_figure(c, "tao", 600, 340, 185, pose="cover_face", expr="love",
                blush=1.0, head_tilt=0.14, tears=0.3, show_arms=True)
    c.text(960, 520, "啊——", 54, rgba("#FFD9E4", 0.8), outline=INK, ow=5, rot=-0.1)


# ------------------------------------------------------------------ ACT 9/10
def sh_box(c, t, p):
    vgrad(c, [(0, "#3A2A30"), (0.5, "#5A3C3E"), (1, "#2A1B22")])
    soft_glow(c, 620, 420, 320, "#FFC98A", 0.28)
    draw_figure(c, "tao", 400, 330, 120, pose="stand_shy", expr="surprise")
    draw_figure(c, "che", 980, 320, 135, pose="stand", expr="shy")
    # table with cloth
    c.rounded(360, 470, 940, 550, 10, fill="#FFF1E0", outline=INK, ow=4)
    c.poly([(380, 550), (920, 550), (960, 690), (340, 690)], fill="#E8C9B0",
           outline=INK, ow=4)
    for i in range(6):
        c.line([(430 + i * 100, 556), (410 + i * 100, 684)], rgba("#C9A088", 0.35), 3)
    c.poly([(420, 540), (440, 700), (425, 700), (405, 540)], fill="#5A3A2A")
    c.poly([(870, 540), (890, 700), (875, 700), (855, 540)], fill="#5A3A2A")
    # box
    c.rounded(470, 360, 830, 500, 12, fill="#C97B52", outline=INK, ow=5)
    c.poly([(470, 360), (500, 315), (800, 315), (830, 360)], fill="#D98E63",
           outline=INK, ow=5)
    # items sticking out
    rng = random.Random(12)
    for i in range(7):
        x = 500 + i * 46
        y = 330 - (i % 3) * 10
        if i % 3 == 0:
            c.poly([(x - 18, y - 20), (x + 18, y - 24), (x + 20, y + 6), (x - 16, y + 10)],
                   fill="#FFE9C4", outline=INK, ow=2)
        elif i % 3 == 1:
            c.circle(x, y - 6, 18, fill="#FF9FB4", outline=INK, ow=2)
        else:
            c.line([(x, y + 10), (x, y - 24)], "#6B8F5E", 3)
            for k in range(5):
                a = k / 5 * 6.283
                c.circle(x + math.cos(a) * 8, y - 28 + math.sin(a) * 8, 6,
                         fill="#FFD1DC", outline=INK, ow=1)
    # lid
    c.poly([(460, 320), (840, 320), (850, 350), (450, 350)], fill="#B5653F",
           outline=INK, ow=5)
    draw_heart(c, 650, 420, 18, rgba("#FF6E93", 0.8), "#FFF6EE", 2)
    hearts_float(c, t, 8, 4, (300, 100, 900, 350), ("#FF9FB4",), (5, 12), 14)
def sh_box_tears(c, t, p):
    vgrad(c, [(0, "#2A1B22"), (0.6, "#3A2A30"), (1, "#1A1226")])
    bokeh(c, 0, 0, W, H, 14, ["#FFC98A"], 5, t, 20, 50, 0.18)
    draw_figure(c, "tao", 560, 330, 180, pose="cover_face", expr="cry", tears=1.0,
                blush=0.8, head_tilt=-0.08)
    # a pressed flower in her hands
    hand(c, 860, 560, 1.2, 0.2, -1)
    c.line([(860, 560), (860, 460)], "#6B8F5E", 4)
    for k in range(5):
        a = k / 5 * 6.283
        c.circle(860 + math.cos(a) * 14, 440 + math.sin(a) * 14, 10,
                 fill="#FFC2D1", outline=INK, ow=2)


def sh_scale(c, t, p):
    vgrad(c, [(0, "#1A1226"), (0.6, "#3A2438"), (1, "#120C18")])
    rays(c, 640, 340, 16, "#FFC98A", 0.12, 900, 4, t, 0.02)
    cx, cy = 640, 330
    tilt = math.sin(t * 1.4) * 0.05
    # stand
    c.poly([(cx - 14, cy), (cx + 14, cy), (cx + 34, cy + 300), (cx - 34, cy + 300)],
           fill="#C97B52", outline=INK, ow=5)
    c.ellipse(cx, cy + 300, 120, 22, fill="#C97B52", outline=INK, ow=5)
    c.line([(cx - 360, cy), (cx + 360, cy)], "#FFD166", 14)
    c.circle(cx, cy, 22, fill="#FFD166", outline=INK, ow=4)
    for sd in (-1, 1):
        px = cx + sd * 350
        py = cy + math.sin(tilt) * 290 * 0.5 * sd
        c.line([(px, cy), (px, py + 80)], INK, 4)
        c.ellipse(px, py + 95, 92, 18, fill="#FFF3DC", outline=INK, ow=4)
        if sd < 0:
            soft_glow(c, px, py + 60, 110, "#FF6E93", 0.4)
            draw_heart(c, px, py + 30, 76, "#FF6E93", "#FFF6EE", 5)
            c.text(px, py + 140, "他的心意", 22, rgba("#FFD9E4", 0.9))
        else:
            draw_heart(c, px, py + 60, 30, "#B9A2E8", "#FFF6EE", 3)
            c.text(px, py + 140, "她的不安", 22, rgba("#CBB4F2", 0.7))
    c.text(640, 640, "原来，你一直把我放在更重的那一边", 26, rgba("#FFF6E8", 0.85),
           outline=INK, ow=4)
def sh_thread_hands(c, t, p):
    vgrad(c, [(0, "#2A1B22"), (0.6, "#4A2C34"), (1, "#1A1226")])
    bokeh(c, 0, 0, W, H, 14, ["#FFC98A", "#FF9FB4"], 6, t, 22, 60, 0.18)
    # forearms from the lower corners
    c.capsule((130, 720), (500, 470), 44, fill="#FFF4E6", outline=OUT, ow=5)
    c.capsule((1150, 720), (780, 470), 44, fill="#F5C24F", outline=OUT, ow=5)
    c.capsule((450, 500), (545, 440), 34, fill=SKIN, outline=OUT, ow=4)
    c.capsule((830, 500), (735, 440), 34, fill=SKIN, outline=OUT, ow=4)
    hand(c, 575, 420, 0.9, 0.75, 1)
    hand(c, 705, 420, 0.9, math.pi - 0.75, 1)
    # red thread
    pts = catmull([(500, 520), (560, 455 + math.sin(t * 2) * 4), (640, 440),
                   (720, 455 + math.sin(t * 2 + 1) * 4), (790, 520)], 12)
    c.line(pts, "#FF3D4E", 5)
    c.line(pts, rgba("#FFB3C8", 0.6), 1.6)
    draw_heart(c, 640, 390, 18, "#FF3D4E", "#FFF6EE", 2)
    for i in range(6):
        _spark(c, 280 + i * 140, 300 + (i % 2) * 50, 8, rgba("#FFE9A8", 0.6), t + i)
def sh_messy(c, t, p):
    messy_room(c, t)
    draw_figure(c, "tao", 520, 340, 150, pose="cover_face", expr="surprise",
                blush=0.8, head_tilt=0.1)
    # flying clothes
    for i in range(5):
        x = 300 + i * 160
        y = 300 + math.sin(t * 2 + i) * 30
        c.poly([(x, y), (x + 50, y - 18), (x + 62, y + 24), (x + 8, y + 30)],
               fill=["#7FB3D5", "#E29AB0", "#F4D58D"][i % 3], outline=INK, ow=3)


def sh_puppet(c, t, p):
    messy_room(c, t)
    draw_figure(c, "che", 780, 300, 130, pose="puppet", expr="laugh")
    # sock puppet on his hand
    c.circle(890, 300, 46, fill="#FF9FB4", outline=INK, ow=4)
    c.circle(872, 288, 6, fill=INK); c.circle(908, 288, 6, fill=INK)
    c.poly([(880, 320), (900, 320), (890, 336)], fill="#FFD166", outline=INK, ow=2)
    draw_figure(c, "tao", 440, 340, 130, pose="stand", expr="happy", blush=0.9,
                head_tilt=-0.12)


def sh_laugh(c, t, p):
    rays_warm(c, t)
    bokeh(c, 0, 0, W, H, 18, ["#FFD9A0", "#FFC2D1"], 3, t, 16, 50, 0.25)
    draw_figure(c, "tao", 640, 340, 135, pose="up", expr="laugh", mouth_open=1.0,
                blush=1.0, head_tilt=0.1)
    # confetti
    rng = random.Random(9)
    for i in range(30):
        x = rng.uniform(0, W); y = (rng.uniform(0, 700) + t * 60) % 760
        c.poly([(x, y), (x + 8, y + 3), (x + 5, y + 11)], fill=rgba(
            ["#FF6E93", "#FFD166", "#8ECAE6", "#B9A2E8"][i % 4], 0.8))
    for i, txt in enumerate(("哈", "哈", "哈")):
        c.text(940 + i * 40, 240 - i * 30 + math.sin(t * 3 + i) * 6, txt, 44,
               rgba("#FF6E93", 0.65 - i * 0.1), outline=rgba("#FFF6EE", 0.6), ow=3,
               rot=-0.1)
def sh_dance(c, t, p):
    rays_warm(c, t)
    # disco-ish sunburst
    rays(c, 640, 360, 20, "#FFF6D8", 0.18, 900, 3, t, 0.05)
    draw_figure(c, "che", 500, 350, 120, pose="dance", expr="happy", head_tilt=-0.1)
    draw_figure(c, "tao", 800, 350, 120, pose="dance", expr="laugh",
                head_tilt=0.12, flip=True)
    sparkles(c, t, 20, 4, (100, 80, 1180, 600))


# ------------------------------------------------------------------ ACT 11/12
def sh_imp_morph(c, t, p):
    vgrad(c, [(0, "#2A1B36"), (0.5, "#4A2C4A"), (1, "#1A1226")])
    glow(c, 640, 360, 340, "#FFB3C8", 0.25)
    draw_heart(c, 640, 250, 90, rgba("#FF9FB4", 0.12), rgba("#FFD9E4", 0.2), 4)
    for i in range(7):
        u = clamp((t - i * 0.10) / 0.55)
        x = 170 + i * 158
        y = 320 + math.sin(t * 2 + i) * 22
        if u < 0.5:
            draw_yiyi(c, x, y, 38 * (1 - u * 0.7), "happy", t + i, 0.95)
        draw_heart(c, x, y, 6 + 38 * u, rgba("#FF6E93", u), rgba("#FFF6EE", u),
                   3, rot=0.3 * u)
        if u > 0.65:
            for k in range(2):
                _spark(c, x - 30 + k * 60, y - 40, 7, rgba("#FFF3C4", 0.7), t + i + k)
    draw_figure(c, "tao", 640, 450, 120, pose="heart_hands", expr="happy",
                head_tilt=0.05, blush=0.8)
    sparkles(c, t, 14, 3, (100, 80, 1180, 600))
def sh_mirror(c, t, p):
    vgrad(c, [(0, "#2A1B36"), (1, "#3A2438")])
    # mirror frame
    c.rounded(400, 80, 880, 660, 120, fill="#C97B52", outline=INK, ow=8)
    c.rounded(430, 110, 850, 630, 100, fill="#C9DDE8", outline=INK, ow=3)
    # fogged glass
    c.rounded(430, 110, 850, 630, 100, fill=rgba("#FFFFFF", 0.18))
    # reflection
    draw_figure(c, "tao", 640, 330, 150, pose="stand_shy", expr="shy",
                head_tilt=-0.1, blush=0.8)
    # heart drawn on fog
    draw_heart(c, 640, 200, 44, rgba("#FF6E93", 0.75), rgba("#FFB3C8", 0.6), 3)
    # wipes
    for i in range(3):
        c.line([(500 + i * 30, 560), (700 + i * 30, 520)], rgba("#FFFFFF", 0.15), 10)


def sh_petals(c, t, p):
    vgrad(c, [(0, "#FFC48A"), (0.35, "#FF9FB0"), (0.7, "#FFD8A8"), (1, "#FFE9C9")])
    rays(c, 640, 300, 24, "#FFF6D8", 0.20, 1200, 5, t, 0.01)
    # room dissolving at the edges
    c.poly([(0, 0), (260, 0), (150, 720), (0, 720)], fill=rgba("#3A2C44", 0.35))
    c.poly([(1020, 0), (1280, 0), (1280, 720), (1120, 720)], fill=rgba("#3A2C44", 0.35))
    # portal arch
    c.rounded(470, 90, 810, 520, 170, fill=rgba("#FFF6E8", 0.35))
    c.rounded(470, 90, 810, 520, 170, fill=None, outline=rgba("#FFFFFF", 0.5), ow=5)
    soft_glow(c, 640, 320, 260, "#FFF6E8", 0.35)
    # big petals
    rng = random.Random(5)
    for i in range(60):
        x = rng.uniform(0, W) + math.sin(t * 0.8 + i) * 40
        y = (rng.uniform(-100, 720) + t * rng.uniform(25, 80)) % 820 - 60
        sz = rng.uniform(5, 14)
        c.ellipse(x, y, sz, sz * 0.55, rot=rng.uniform(0, 3) + t * 0.3,
                  fill=rgba(["#FFB3C8", "#FFD9E4", "#FFC2A8"][i % 3], 0.85))
    draw_figure(c, "tao", 640, 380, 115, pose="up", expr="happy", head_tilt=0.05,
                blush=0.9)
    sparkles(c, t, 18, 5, (200, 100, 1080, 600))
def sh_field(c, t, p):
    sunset_field(c, t)
    if p.get("run"):
        x = 380 + (t * 300) % 620
        draw_figure(c, "che", x, 360, 112, pose="run", expr="laugh", lean=0.15)
        draw_figure(c, "tao", x + 130, 382, 106, pose="run2", expr="happy", lean=0.15)
        for i in range(10):
            c.circle(x - i * 36, 650 - i * 14, 3.5, fill=rgba("#FFE9A8", 0.45))
    else:
        draw_figure(c, "che", 585, 360, 118, pose="hold", expr="smile")
        draw_figure(c, "tao", 745, 372, 114, pose="hold_l", expr="happy")
        draw_heart(c, 665, 466, 12, "#FF6E93", "#FFF6EE", 2)
    # foreground flowers bigger
    for i in range(14):
        x = 40 + i * 90 + math.sin(i) * 20
        y = 700 - (i % 3) * 16
        c.line([(x, y), (x + 4, y - 50)], rgba("#3E6B52", 0.8), 3)
        for k in range(5):
            a = k / 5 * 6.283
            c.circle(x + 4 + math.cos(a) * 9, y - 50 + math.sin(a) * 9, 7,
                     fill=rgba(["#FF8FAB", "#FFE28A", "#FFC2D1"][i % 3], 0.9))
def sh_orbit_field(c, t, p):
    sunset_field(c, t)
    # spinning couple
    cx, cy = 640, 420
    a = t * 1.2
    for i, (char, pose, expr) in enumerate((("che", "dance", "laugh"), ("tao", "dance", "happy"))):
        ang = a + i * math.pi
        x = cx + math.cos(ang) * 80
        y = cy + math.sin(ang) * 20
        draw_figure(c, char, x, y, 100, pose=pose, expr=expr,
                    head_tilt=0.1 * math.cos(ang), flip=math.cos(ang) < 0)
    # orbit trails
    c.ellipse(cx, cy + 80, 200, 36, fill=None, outline=rgba("#FFF6D8", 0.35), ow=3)
    sparkles(c, t, 18, 7, (300, 100, 1000, 600))


def sh_jump(c, t, p):
    sunset_field(c, t)
    # jump into arms, slow-mo
    u = ease_out(clamp(t / 0.5))
    draw_figure(c, "che", 600, 380, 115, pose="up", expr="happy", lean=-0.05)
    draw_figure(c, "tao", 760, 300 - 40 * u, 100, pose="jump", expr="laugh",
                lean=0.2, head_tilt=0.15)
    hearts_float(c, t, 22, 8, (300, 100, 1000, 620), ("#FF9FB4", "#FFD1DC"), (8, 22), 30)
    for i in range(18):
        x = 200 + i * 55
        c.line([(x, 0), (x + 30, 200)], rgba("#FFF6D8", 0.10), 2)


def sh_forehead(c, t, p):
    rays_warm(c, t)
    bokeh(c, 0, 0, W, H, 16, ["#FFFFFF", "#FFD9A0"], 4, t, 20, 60, 0.3)
    # him behind, her in front: a back hug
    draw_figure(c, "che", 600, 310, 172, pose="stand", expr="smile", head_tilt=0.10)
    draw_figure(c, "tao", 672, 362, 168, pose="stand_shy", expr="shy",
                head_tilt=-0.10, blush=1.0)
    # his arms around her waist
    c.capsule((598, 470), (528, 596), 0.125 * 168,
              fill="#F5C24F", outline=OUT, ow=4)
    c.capsule((742, 470), (812, 590), 0.125 * 168,
              fill="#F5C24F", outline=OUT, ow=4)
    c.ellipse(522, 606, 0.13 * 168, 0.11 * 168, fill=SKIN, outline=OUT, ow=4)
    c.ellipse(818, 600, 0.13 * 168, 0.11 * 168, fill=SKIN, outline=OUT, ow=4)
    # glowing heart between them
    soft_glow(c, 672, 250, 60, "#FFD9E4", 0.5)
    draw_heart(c, 672, 235, 20, "#FF6E93", "#FFF6EE", 2, rot=0.15)
    hearts_float(c, t, 10, 12, (300, 60, 1000, 400), ("#FF9FB4",), (6, 16), 16)
    sparkles(c, t, 10, 4, (300, 100, 1000, 600))
def sh_hill_pull(c, t, p):
    hill_night(c, t)
    draw_figure(c, "che", 600, 430, 60, pose="hold", expr="smile")
    draw_figure(c, "tao", 720, 438, 58, pose="hold_l", expr="happy")
    draw_heart(c, 660, 520, 10, "#FF8FA8", "#FFF6EE", 1.5)
    soft_glow(c, 660, 480, 120, "#FFD9E4", 0.18)


def sh_hill_title(c, t, p):
    hill_night(c, t)
    draw_figure(c, "che", 575, 365, 80, pose="hold", expr="smile")
    draw_figure(c, "tao", 748, 372, 77, pose="hold_l", expr="happy")
    c.ellipse(650, 565, 190, 24, fill=rgba("#0E0A18", 0.45))


def sh_end_card(c, t, p):
    vgrad(c, [(0, "#0D0816"), (0.55, "#1B1026"), (1, "#08050D")])
    stars(c, 0, 0, W, H, 70, 21, t * 0.4, "#FFF3D6", 0.5, 1.2)
    embers(c, 24, t * 0.5, 31, "#FFE28A", (0, 0, W, H), 8)
    soft_glow(c, 640, 360, 380, "#3A2050", 0.25)
def ui_none(c, t, p):
    pass


def ui_slam(c, t, p):
    u = clamp(t / 0.22)
    s = 1.5 - 0.5 * ease_out_back(u, 2.4)
    a = clamp((0.55 - t) / 0.25) if t > 0.3 else 1.0
    if p.get("text"):
        c.text(640, 300, p["text"], 100 * s, rgba("#FFF6EE", a), outline=rgba(INK, a),
               ow=10, rot=p.get("rot", -0.06), shadow=rgba("#000000", 0.3 * a),
               shadow_off=(6, 8))


def ui_stamp(c, t, p):
    u = clamp(t / 0.18)
    sc = 1.6 - 0.6 * ease_out_back(u, 2.0)
    a = 1.0 if t < 0.5 else clamp((0.8 - t) / 0.3)
    c.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=rgba("#FFFFFF", 0.65 * a * (1 - u)))
    c.text(p.get("x", 640), p.get("y", 300), p["text"], p.get("size", 90) * sc,
           rgba(p.get("color", "#FFF6EE"), a), outline=rgba(INK, a), ow=9,
           rot=p.get("rot", -0.08))


def ui_question(c, t, p):
    for i, (x, y, s) in enumerate(((200, 180, 60), (1080, 250, 40), (980, 540, 30))):
        c.text(x, y + math.sin(t * 2 + i) * 8, "？", s, rgba("#CBB4F2", 0.6),
               outline=rgba("#5E4386", 0.5), ow=4, rot=0.2 * i)


def ui_end_title(c, t, p):
    gt = p.get("_gt", t)
    a = clamp((gt - 34.25) / 0.6)
    if a <= 0:
        return
    c.text(640, 122, "我不会放开手", 88, rgba("#FFF6E8", a), outline=rgba("#3B2A3F", a),
           ow=9, shadow=rgba("#000000", 0.35 * a), shadow_off=(4, 6))
    c.text(640, 200, "— 原创动画 MV —", 26, rgba("#FFD9E4", a),
           outline=rgba("#3B2A3F", 0.8 * a), ow=4)
    c.text(640, 694, "小桃 × 阿澈     音乐：疑心病", 19, rgba("#FFF6E8", 0.8 * a),
           outline=rgba("#3B2A3F", 0.5 * a), ow=3)


def ui_end_card(c, t, p):
    gt = p.get("_gt", t)
    a = clamp((gt - 36.3) / 0.5)
    c.poly([(0, 0), (W, 0), (W, H), (0, H)], fill=rgba("#0E0918", 0.55 * a))
    c.text(640, 290, "疑心病", 100, rgba("#FFF7EA", a), outline=rgba("#3A2430", a), ow=11)
    c.text(640, 372, "原创动画 MV", 28, rgba("#FFD9E4", a),
           outline=rgba("#3A2430", 0.7 * a), ow=4)
    c.line([(520, 408), (760, 408)], rgba("#FF6E93", 0.7 * a), 3)
    c.text(640, 452, "小桃 × 阿澈", 24, rgba("#FFF8EC", 0.9 * a),
           outline=rgba("#3A2430", 0.6 * a), ow=3)
    c.text(640, 500, "动画 / 分镜 / 美术：原创制作", 19, rgba("#FFF8EC", 0.65 * a))
    c.text(640, 530, "音乐：《疑心病》", 19, rgba("#FFF8EC", 0.65 * a))
