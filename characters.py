"""Original chibi characters for the MV: Xiao Tao, A Che, and the doubt imp YiYi."""
import math, random
from mvlib import (Canvas, W, H, hexrgb, mix, darken, lighten, rgba, clamp, lerp,
                   rot_pt, catmull, smooth, ease_out_back)

OUT = "#493440"
SKIN = "#FFCBB1"
SKIN_D = "#E7A68C"
SKIN_L = "#FFF1E7"

TAO = dict(
    hair="#F47C99", hair_d="#D4557A", hair_l="#FFA9BE", hair_sh="#C24A6A",
    cloth="#FFF7EC", cloth_d="#EFD9C3", dress="#A9E5D1", dress_d="#7ACCB3",
    ribbon="#FF5C86", shoe="#8A5A46", sock="#FFFDF7", iris="#7B3E58", iris2="#C4708F",
    accent="#FF4F7B",
)
CHE = dict(
    hair="#33505F", hair_d="#213743", hair_l="#54798A", hair_sh="#1B2C36",
    cloth="#F5C24F", cloth_d="#DFA637", dress="#3E5478", dress_d="#2E3F5C",
    ribbon="#FF8A5C", shoe="#F5F0E6", sock="#F5F0E6", iris="#C98536", iris2="#F0C070",
    accent="#6FD3C7",
)


def _arc_pts(cx, cy, rx, ry, a0, a1, n=16):
    return [(cx + math.cos(a0 + (a1 - a0) * i / n) * rx,
             cy + math.sin(a0 + (a1 - a0) * i / n) * ry) for i in range(n + 1)]


class Fig:
    """Anchored at head centre. local unit = head half-width."""
    def __init__(self, char, x, y, s, flip=False, lean=0.0, head_tilt=0.0,
                 body_dy=0.0, head_dx=0.0):
        self.ch = TAO if char == "tao" else CHE
        self.char = char
        self.x, self.y, self.s = x, y, s
        self.flip = flip
        self.lean = lean
        self.head_tilt = head_tilt
        self.body_dy = body_dy
        self.head_dx = head_dx

    def P(self, x, y):
        y += self.body_dy
        x, y = rot_pt(x, y - 1.1, self.lean)
        y += 1.1
        if self.flip:
            x = -x
        return (self.x + x * self.s, self.y + y * self.s)

    def H(self, x, y):
        x, y = rot_pt(x, y - 0.98, self.head_tilt)
        y += 0.98
        x += self.head_dx
        return self.P(x, y)

    def ground(self):
        return self.y + (2.5 + self.body_dy) * self.s

    def ow(self, v=0.048):
        return max(1.0, v * self.s)


def ik(sx, sy, tx, ty, l1, l2, bend=1.0):
    dx, dy = tx - sx, ty - sy
    d = math.hypot(dx, dy)
    d = min(d, l1 + l2 - 0.001)
    d = max(d, abs(l1 - l2) + 0.001)
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0, l1 * l1 - a * a))
    ux, uy = dx / max(1e-6, math.hypot(dx, dy)), dy / max(1e-6, math.hypot(dx, dy))
    mx, my = sx + ux * a, sy + uy * a
    px, py = -uy, ux
    e1 = (mx + px * h * bend, my + py * h * bend)
    e2 = (mx - px * h * bend, my - py * h * bend)
    # pick outward (larger |x| from body centre)
    if abs(e1[0]) + abs(e1[1]) > abs(e2[0]) + abs(e2[1]):
        pass
    return e2 if abs(e2[0]) >= abs(e1[0]) else e1


# hand targets per pose (local coords)
POSES = {
    "stand":      (dict(l=(-0.94, 1.74), r=(0.94, 1.74)), "stand"),
    "stand_shy":  (dict(l=(-0.18, 1.50), r=(0.18, 1.50)), "stand"),
    "stand_low":  (dict(l=(-0.92, 1.80), r=(0.92, 1.80)), "stand"),
    "phone":      (dict(l=(-0.66, 1.72), r=(0.55, 1.02)), "stand"),
    "phone2":     (dict(l=(-0.18, 1.50), r=(0.44, 1.00)), "stand"),
    "wave":       (dict(l=(-0.70, 1.80), r=(1.02, 0.52)), "stand"),
    "reach":      (dict(l=(-0.66, 1.78), r=(1.22, 1.05)), "stand"),
    "reach_l":    (dict(l=(-1.22, 1.05), r=(0.66, 1.78)), "stand"),
    "hug_air":    (dict(l=(-0.50, 1.22), r=(0.50, 1.22)), "stand"),
    "up":         (dict(l=(-0.80, 0.46), r=(0.80, 0.46)), "stand"),
    "heart_hands": (dict(l=(-0.24, 1.20), r=(0.24, 1.20)), "stand"),
    "cover_face": (dict(l=(-0.42, 0.50), r=(0.42, 0.50)), "stand"),
    "grab":       (dict(l=(-0.62, 1.76), r=(1.24, 1.30)), "stand"),
    "run":        (dict(l=(-0.88, 1.50), r=(0.92, 1.24)), "run"),
    "run2":       (dict(l=(-0.92, 1.20), r=(0.88, 1.52)), "run2"),
    "hold":       (dict(l=(-0.30, 1.72), r=(1.26, 1.28)), "stand"),
    "hold_l":     (dict(l=(-1.26, 1.28), r=(0.30, 1.72)), "stand"),
    "puppet":     (dict(l=(-0.52, 0.72), r=(0.56, 0.60)), "stand"),
    "dance":      (dict(l=(-1.02, 0.92), r=(0.98, 1.52)), "dance"),
    "sit_knees":  (dict(l=(-0.30, 1.62), r=(0.30, 1.62)), "sit"),
    "sit_lap":    (dict(l=(-0.42, 1.80), r=(0.42, 1.80)), "sit2"),
    "sit_hug":    (dict(l=(-0.18, 1.52), r=(0.18, 1.52)), "sit"),
    "jump":       (dict(l=(-0.98, 0.54), r=(0.98, 0.54)), "jump"),
    "point":      (dict(l=(-0.68, 1.78), r=(1.20, 1.02)), "stand"),
    "shrug":      (dict(l=(-0.92, 1.42), r=(0.92, 1.42)), "stand"),
}

SHOULDER_L = (-0.56, 1.14)
SHOULDER_R = (0.56, 1.14)
ARM_L = (0.40, 0.38)


def draw_arm(c, f, side, hand, bend=1.0, sleeve=True, sleeve_short=False):
    sh = SHOULDER_L if side < 0 else SHOULDER_R
    el = ik(sh[0], sh[1], hand[0], hand[1], ARM_L[0], ARM_L[1], bend)
    ch = f.ch
    wr = (el[0] + (hand[0] - el[0]) * 0.72, el[1] + (hand[1] - el[1]) * 0.72)
    if sleeve:
        c.capsule(f.P(*sh), f.P(*el), 0.145 * f.s, fill=ch["cloth"], outline=OUT, ow=f.ow())
        c.capsule(f.P(*el), f.P(*wr), 0.125 * f.s, fill=ch["cloth"], outline=OUT, ow=f.ow())
        # cuff
        c.ellipse(*f.P(*wr), 0.115 * f.s, 0.09 * f.s, rot=math.atan2(hand[1]-el[1], hand[0]-el[0]),
                  fill=ch["cloth_d"], outline=OUT, ow=f.ow(0.035))
    else:
        c.capsule(f.P(*sh), f.P(*el), 0.10 * f.s, fill=SKIN, outline=OUT, ow=f.ow())
        c.capsule(f.P(*el), f.P(*wr), 0.095 * f.s, fill=SKIN, outline=OUT, ow=f.ow())
    # hand: palm + thumb
    hx, hy = f.P(*hand)
    ang = math.atan2(hand[1] - el[1], hand[0] - el[0])
    c.ellipse(hx, hy, 0.115 * f.s, 0.095 * f.s, rot=ang, fill=SKIN, outline=OUT, ow=f.ow(0.042))
    tx = hand[0] - math.sin(ang) * 0.09 * side
    ty = hand[1] + math.cos(ang) * 0.09 * side
    c.ellipse(*f.P(tx, ty), 0.045 * f.s, 0.062 * f.s, rot=ang, fill=SKIN, outline=OUT, ow=f.ow(0.03))
    return el


def draw_leg(c, f, side, mode="stand"):
    hip = (0.23 * side, 1.80)
    if mode in ("stand", "run", "run2", "dance", "jump"):
        if mode == "stand":
            knee = (0.25 * side, 2.12); foot = (0.28 * side, 2.40)
        elif mode == "run":
            if side > 0:
                knee = (0.52, 2.05); foot = (0.62, 2.30)
            else:
                knee = (-0.20, 2.14); foot = (-0.38, 2.38)
        elif mode == "run2":
            if side > 0:
                knee = (0.22, 2.14); foot = (0.40, 2.40)
            else:
                knee = (-0.50, 2.02); foot = (-0.62, 2.32)
        elif mode == "jump":
            knee = (0.46 * side, 2.06); foot = (0.50 * side, 2.24)
        else:
            knee = (0.42 * side, 2.08); foot = (0.56 * side, 2.38)
    else:  # sit
        knee = (0.42 * side, 2.22); foot = (0.66 * side, 2.34)
    # thigh (dress colour) / shin skin
    c.capsule(f.P(*hip), f.P(*knee), 0.135 * f.s,
              fill=(f.ch["dress"] if mode in ("sit", "sit2") else SKIN), outline=OUT, ow=f.ow())
    if mode in ("sit", "sit2"):
        c.capsule(f.P(*knee), f.P(*foot), 0.10 * f.s, fill=SKIN, outline=OUT, ow=f.ow())
        # sock
        c.capsule(f.P(knee[0] * .6 + foot[0] * .4, knee[1] * .6 + foot[1] * .4), f.P(*foot),
                  0.105 * f.s, fill=f.ch["sock"], outline=OUT, ow=f.ow())
    else:
        c.capsule(f.P(*knee), f.P(foot[0], foot[1] - 0.06), 0.10 * f.s, fill=SKIN, outline=OUT, ow=f.ow())
        c.capsule(f.P(foot[0], foot[1] - 0.12), f.P(foot[0], foot[1] - 0.02), 0.106 * f.s,
                  fill=f.ch["sock"], outline=OUT, ow=f.ow())
    # shoe
    sh = (foot[0] + 0.07 * side, foot[1] + 0.03)
    c.ellipse(*f.P(*sh), 0.16 * f.s, 0.095 * f.s, rot=0,
              fill=f.ch["shoe"], outline=OUT, ow=f.ow())


def draw_body(c, f, legs="stand"):
    ch = f.ch
    # legs
    draw_leg(c, f, -1, legs)
    draw_leg(c, f, +1, legs)
    # skirt
    if legs in ("sit", "sit2"):
        pts = catmull([(-0.55, 1.58), (-0.86, 2.02), (-0.55, 2.26), (0, 2.30),
                       (0.55, 2.26), (0.86, 2.02), (0.55, 1.58)], 10, closed=True)
    else:
        pts = catmull([(-0.50, 1.55), (-0.80, 1.98), (-0.55, 2.05), (0, 2.07),
                       (0.55, 2.05), (0.80, 1.98), (0.50, 1.55)], 10, closed=True)
    c.poly([f.P(*p) for p in pts], fill=ch["dress"], outline=OUT, ow=f.ow())
    # skirt hem shade
    if legs not in ("sit", "sit2"):
        c.line([f.P(-0.66, 1.965), f.P(0, 2.035), f.P(0.66, 1.965)], rgba(OUT, 0.14), 0.09 * f.s)
    # pleats
    for x in (-0.42, -0.14, 0.14, 0.42):
        c.line([f.P(x * 0.55, 1.62), f.P(x, 2.0)], rgba(ch["dress_d"], 0.75), 0.02 * f.s)
    # torso: cardigan
    torso = catmull([(-0.66, 1.06), (-0.63, 1.38), (-0.55, 1.66), (0, 1.70),
                     (0.55, 1.66), (0.63, 1.38), (0.66, 1.06)], 10, closed=True)
    c.poly([f.P(*p) for p in torso], fill=ch["cloth"], outline=OUT, ow=f.ow())
    # dress V panel
    panel = catmull([(-0.30, 1.04), (-0.34, 1.38), (-0.14, 1.66), (0, 1.68),
                     (0.14, 1.66), (0.34, 1.38), (0.30, 1.04)], 8, closed=True)
    c.poly([f.P(*p) for p in panel], fill=ch["dress"], outline=OUT, ow=f.ow(0.032))
    # soft fold shading beside the V
    for sd in (-1, 1):
        c.line([f.P(0.36 * sd, 1.12), f.P(0.30 * sd, 1.40), f.P(0.20 * sd, 1.62)],
               rgba(ch["cloth_d"], 0.85), 0.055 * f.s)
        c.line([f.P(0.56 * sd, 1.30), f.P(0.52 * sd, 1.55)], rgba(ch["cloth_d"], 0.5), 0.035 * f.s)
    # collar band
    c.line([f.P(-0.44, 1.07), f.P(-0.18, 1.10), f.P(0, 1.16), f.P(0.18, 1.10), f.P(0.44, 1.07)],
           ch["cloth_d"], 0.11 * f.s)
    # buttons
    for yy in (1.26, 1.44):
        c.circle(*f.P(0.30, yy), 0.030 * f.s, fill=ch["cloth_d"], outline=OUT, ow=f.ow(0.018))
    # hem shadow
    c.line([f.P(-0.48, 1.63), f.P(0, 1.68), f.P(0.48, 1.63)], rgba(OUT, 0.14), 0.06 * f.s)
    # neck
    c.poly([f.P(-0.15, 0.88), f.P(0.15, 0.88), f.P(0.17, 1.12), f.P(-0.17, 1.12)],
           fill=SKIN_D, outline=OUT, ow=f.ow(0.03))
    # collar ribbon / hoodie strings
    if f.char == "tao":
        for sd in (-1, 1):
            bow = [(0, 1.14), (0.18 * sd, 1.04), (0.22 * sd, 1.22), (0.02 * sd, 1.18)]
            c.poly([f.P(*p) for p in bow], fill=ch["ribbon"], outline=OUT, ow=f.ow(0.028))
        c.circle(*f.P(0, 1.14), 0.045 * f.s, fill=lighten(ch["ribbon"], 0.15), outline=OUT, ow=f.ow(0.022))
    else:
        for sd in (-1, 1):
            c.line([f.P(0.20 * sd, 1.10), f.P(0.26 * sd, 1.34), f.P(0.22 * sd, 1.48)],
                   ch["cloth_d"], 0.045 * f.s, caps=False)
            c.ellipse(*f.P(0.22 * sd, 1.50), 0.035 * f.s, 0.05 * f.s, fill=ch["cloth_d"],
                      outline=OUT, ow=f.ow(0.02))
        c.line([f.P(0.30, 1.05), f.P(0, 1.18), f.P(-0.30, 1.05)], rgba(OUT, 0.2), 0.06 * f.s)


def draw_hair_back(c, f):
    ch = f.ch
    if f.char == "tao":
        pts = catmull([(-1.02, -0.05), (-1.10, -0.62), (-0.82, -1.05), (-0.30, -1.20),
                       (0.30, -1.20), (0.82, -1.05), (1.10, -0.62), (1.02, -0.05),
                       (1.14, 0.55), (1.02, 1.02), (0.72, 1.10), (0.50, 0.86),
                       (-0.50, 0.86), (-0.72, 1.10), (-1.02, 1.02), (-1.14, 0.55)],
                      10, closed=True)
    else:
        pts = catmull([(-1.00, -0.05), (-1.06, -0.58), (-0.80, -1.00), (-0.28, -1.13),
                       (0.28, -1.13), (0.80, -1.00), (1.06, -0.58), (1.00, -0.05),
                       (1.05, 0.42), (0.80, 0.62), (0.50, 0.50),
                       (-0.50, 0.50), (-0.80, 0.62), (-1.05, 0.42)], 10, closed=True)
    c.poly([f.H(*p) for p in pts], fill=ch["hair_d"], outline=OUT, ow=f.ow(0.055))


def draw_head(c, f, expr="neutral", blink=0.0, look=(0, 0), tears=0.0,
              blush=0.55, mouth_open=0.0, sweat=False, sparkle_eyes=False):
    ch = f.ch
    # ears
    for s in (-1, 1):
        c.ellipse(*f.H(0.94 * s, 0.10), 0.13 * f.s, 0.19 * f.s,
                  fill=SKIN, outline=OUT, ow=f.ow())
    # face
    face = catmull([(-0.96, -0.10), (-0.94, -0.60), (-0.66, -0.94), (-0.22, -1.04),
                    (0.22, -1.04), (0.66, -0.94), (0.94, -0.60), (0.96, -0.10),
                    (0.90, 0.34), (0.68, 0.72), (0.34, 0.90), (0, 0.97),
                    (-0.34, 0.90), (-0.68, 0.72), (-0.90, 0.34)], 12, closed=True)
    c.poly([f.H(*p) for p in face], fill=SKIN, outline=OUT, ow=f.ow(0.052))
    # cheek shade
    c.ellipse(*f.H(0.0, 0.72), 0.46 * f.s, 0.22 * f.s, fill=rgba(SKIN_D, 0.30))
    # soft shadow cast by the fringe
    c.poly([f.H(*q) for q in [(-0.94, -0.06), (-0.9, -0.30), (-0.62, -0.14),
                              (-0.32, -0.26), (0, -0.12), (0.32, -0.26),
                              (0.62, -0.14), (0.9, -0.30), (0.94, -0.06),
                              (0.62, 0.04), (0.3, -0.04), (0, 0.04),
                              (-0.3, -0.04), (-0.62, 0.04)]],
           fill=rgba("#E39A82", 0.13))
    # cheek highlight
    c.ellipse(*f.H(-0.58, 0.30), 0.12 * f.s, 0.06 * f.s, fill=rgba("#FFF6EE", 0.35), rot=-0.4)
    # soft modelling: cool side shadow + warm key
    c.ellipse(*f.H(-0.55, 0.20), 0.40 * f.s, 0.55 * f.s, fill=rgba("#D98F7A", 0.10))
    c.ellipse(*f.H(0.42, -0.02), 0.30 * f.s, 0.40 * f.s, fill=rgba("#FFF6EC", 0.16))
    c.line([f.H(-0.04, 0.30), f.H(-0.02, 0.36)], rgba("#FFF6EC", 0.35), 0.02 * f.s)
    # blush
    if blush > 0:
        for s in (-1, 1):
            c.ellipse(*f.H(0.57 * s, 0.40), 0.17 * f.s, 0.10 * f.s,
                      fill=rgba("#FF8FA8", 0.50 * blush))
            for k in range(3):
                x = 0.50 * s + k * 0.055 * s
                c.line([f.H(x, 0.35), f.H(x - 0.02 * s, 0.45)],
                       rgba("#FF6E90", 0.35 * blush), 0.014 * f.s)
    # nose
    c.line([f.H(-0.018, 0.39), f.H(0.022, 0.40)], rgba(darken(SKIN, 0.30), 0.6), 0.02 * f.s)
    c.ellipse(*f.H(0.0, 0.41), 0.035 * f.s, 0.018 * f.s, fill=rgba("#F0B49C", 0.35))
    # chin shade
    c.ellipse(*f.H(0.0, 0.80), 0.34 * f.s, 0.12 * f.s, fill=rgba("#F3C0A9", 0.22))
    # eyes / brows / mouth
    _eyes(c, f, expr, blink, look, tears, sparkle_eyes)
    _brows(c, f, expr, look)
    _mouth(c, f, expr, mouth_open)
    if tears > 0:
        _tears(c, f, tears)
    if sweat:
        c.ellipse(*f.H(0.78, -0.30), 0.075 * f.s, 0.11 * f.s, fill=rgba("#BFE9FF", 0.9),
                  outline=OUT, ow=f.ow(0.025))
        c.ellipse(*f.H(0.755, -0.33), 0.025 * f.s, 0.03 * f.s, fill=rgba("#FFFFFF", 0.9))


def _eyes(c, f, expr, blink, look, tears, sparkle_eyes):
    ch = f.ch
    base_open = 1.0
    happy_closed = expr in ("happy", "laugh", "love", "shy")
    wide = expr in ("surprise", "worried")
    squeezed = expr in ("cry", "squeeze")
    wink = expr == "wink"
    half = expr == "sleepy"
    if happy_closed:
        base_open = 0.0
    if squeezed:
        base_open = 0.0
    for s in (-1, 1):
        ex, ey = 0.34 * s, 0.14
        if (wink and s > 0):
            # open
            pass
        if happy_closed or (squeezed) or (wink and s < 0):
            if squeezed:
                c.line([f.H(ex - 0.14, ey - 0.02), f.H(ex, ey + 0.10), f.H(ex + 0.14, ey - 0.02)],
                       OUT, 0.045 * f.s)
                c.line([f.H(ex - 0.12, ey + 0.13), f.H(ex + 0.12, ey + 0.13)],
                       rgba(OUT, 0.0), 0.01 * f.s)
            else:
                # happy closed arch
                pts = _arc_pts(ex, ey + 0.02, 0.175, 0.15, math.pi * 1.15, math.pi * 1.85, 12)
                c.line([f.H(*p) for p in pts], OUT, 0.05 * f.s)
            continue
        if half:
            base_open = 0.45
        hgt = (0.235 if not wide else 0.27) * base_open
        if blink > 0.6:
            c.line([f.H(ex - 0.16, ey), f.H(ex + 0.16, ey)], OUT, 0.05 * f.s)
            continue
        # sclera (no heavy ring)
        c.ellipse(*f.H(ex, ey), 0.192 * f.s, hgt * f.s, fill="#FFF4EC",
                  outline=rgba(OUT, 0.22), ow=f.ow(0.012))
        # iris
        ir = 0.142
        ix = ex + look[0] * 0.05
        iy = ey + look[1] * 0.045 - 0.005
        c.ellipse(*f.H(ix, iy), ir * f.s, min(ir * 1.10, hgt * 0.98) * f.s, fill=ch["iris"])
        c.ellipse(*f.H(ix, iy + 0.032), ir * 0.80 * f.s, min(ir * 1.1, hgt * 0.98) * 0.52 * f.s,
                  fill=rgba(ch["iris2"], 0.9))
        # limbal ring
        c.ellipse(*f.H(ix, iy), ir * 0.98 * f.s, min(ir * 1.10, hgt * 0.98) * 0.98 * f.s,
                  fill=None, outline=rgba("#3A1B2A", 0.65), ow=f.ow(0.014))
        # pupil
        c.ellipse(*f.H(ix, iy + 0.005), 0.052 * f.s, min(0.058, hgt * 0.5) * f.s, fill="#2B1622")
        # highlights
        c.ellipse(*f.H(ix - 0.045, iy - 0.062), 0.038 * f.s, 0.034 * f.s, fill="#FFFFFF")
        c.ellipse(*f.H(ix + 0.055, iy + 0.06), 0.020 * f.s, 0.020 * f.s, fill=rgba("#FFFFFF", 0.95))
        c.ellipse(*f.H(ix - 0.02, iy + 0.085), 0.022 * f.s, 0.012 * f.s, fill=rgba("#FFE0EA", 0.8))
        # lid shadow
        lid = _arc_pts(ex, ey - 0.02, 0.175, hgt * 0.94, math.pi * 1.02, math.pi * 1.98, 12)
        c.line([f.H(*p) for p in lid], rgba(OUT, 0.10), 0.07 * f.s)
        # upper lash: filled crescent
        top = _arc_pts(ex, ey, 0.196, hgt * 1.02, math.pi * 1.00, math.pi * 2.00, 18)
        inner = _arc_pts(ex, ey + 0.030, 0.172, hgt * 0.93, math.pi * 1.98, math.pi * 1.02, 18)
        c.poly([f.H(*p) for p in top] + [f.H(*p) for p in inner], fill=OUT)
        # lash wing at outer corner
        ox = ex + 0.178 * s
        c.poly([f.H(ox - 0.02 * s, ey - 0.13), f.H(ox + 0.072 * s, ey - 0.21),
                f.H(ox + 0.042 * s, ey - 0.07)], fill=OUT)
        # crease
        crease = _arc_pts(ex, ey - 0.055, 0.185, hgt * 1.05, math.pi * 1.06, math.pi * 1.94, 10)
        c.line([f.H(*p) for p in crease], rgba(OUT, 0.22), 0.018 * f.s)
        if wide:
            c.line([f.H(ex - 0.20, ey - 0.10), f.H(ex - 0.26, ey - 0.17)], OUT, 0.028 * f.s)
        # lower lid
        pts = _arc_pts(ex, ey + 0.02, 0.168, hgt * 0.95, math.pi * 0.10, math.pi * 0.90, 10)
        c.line([f.H(*p) for p in pts], rgba(OUT, 0.30), 0.016 * f.s)
        # waterline glint
        c.line([f.H(ex - 0.11, ey + hgt * 0.62), f.H(ex + 0.06, ey + hgt * 0.72)],
               rgba("#FFFFFF", 0.55), 0.014 * f.s)


_HEART_GLINT = None
def _heart_glint():
    from mvlib import tint_sprite
    return tint_sprite("heart", "#FFF2F6", 128)


def _brows(c, f, expr, look):
    for s in (-1, 1):
        bx, by = 0.34 * s, -0.26
        if expr in ("sad", "worried", "cry"):
            a, b = (bx - 0.13 * s, by + 0.045), (bx + 0.13 * s, by - 0.05)
        elif expr in ("pout", "determined"):
            a, b = (bx - 0.13 * s, by - 0.04), (bx + 0.13 * s, by + 0.03)
        elif expr in ("surprise",):
            a, b = (bx - 0.12 * s, by - 0.09), (bx + 0.12 * s, by - 0.09)
        else:
            a, b = (bx - 0.13 * s, by), (bx + 0.13 * s, by - 0.02)
        c.line([f.H(*a), f.H(*b)], rgba(f.ch["hair_d"], 0.95), 0.04 * f.s)


def _mouth(c, f, expr, open_amt=0.0):
    y = 0.60
    if expr in ("happy", "laugh", "love"):
        o = 0.09 if expr == "happy" else 0.14
        o = max(o, open_amt * 0.14)
        mouth = [(-0.115, y), (-0.07, y - 0.03), (0.07, y - 0.03), (0.115, y),
                 (0.095, y + o * 0.75), (0, y + o), (-0.095, y + o * 0.75)]
        c.poly([f.H(*q) for q in mouth], fill="#A83A52", outline=OUT, ow=f.ow(0.032))
        c.ellipse(*f.H(0, y + o * 0.72), 0.065 * f.s, o * 0.34 * f.s, fill="#FF8FA8")
        c.poly([f.H(*q) for q in [(-0.08, y - 0.01), (0.08, y - 0.01),
                                  (0.07, y + 0.025), (-0.07, y + 0.025)]], fill="#FFF6EE")
    elif expr == "surprise":
        c.ellipse(*f.H(0, y + 0.03), 0.055 * f.s, 0.07 * f.s, fill="#B8465E", outline=OUT, ow=f.ow(0.025))
    elif expr in ("sad", "worried"):
        pts = [f.H(-0.085, y + 0.035), f.H(-0.03, y - 0.005), f.H(0.03, y + 0.03), f.H(0.085, y - 0.01)]
        c.line(pts, OUT, 0.030 * f.s)
        c.ellipse(*f.H(0, y + 0.075), 0.09 * f.s, 0.022 * f.s, fill=rgba("#F2B6A4", 0.5))
    elif expr in ("cry",):
        c.ellipse(*f.H(0, y + 0.03), 0.08 * f.s, 0.075 * f.s, fill="#B8465E", outline=OUT, ow=f.ow(0.025))
    elif expr == "pout":
        pts = [f.H(-0.10, y), f.H(-0.03, y - 0.035), f.H(0.04, y - 0.03), f.H(0.10, y - 0.06)]
        c.line(pts, OUT, 0.035 * f.s)
    elif expr == "shy":
        pts = [f.H(-0.08, y + 0.01), f.H(0, y + 0.045), f.H(0.08, y + 0.01)]
        c.line(pts, OUT, 0.033 * f.s)
    elif expr == "sleepy":
        c.ellipse(*f.H(0, y + 0.02), 0.045 * f.s, 0.035 * f.s, fill="#B8465E", outline=OUT, ow=f.ow(0.022))
    else:
        pts = [f.H(-0.085, y), f.H(0, y + 0.045), f.H(0.085, y)]
        c.line(pts, OUT, 0.035 * f.s)
        if open_amt > 0.1:
            c.ellipse(*f.H(0, y + 0.02), 0.085 * f.s, (0.02 + 0.06 * open_amt) * f.s,
                      fill="#B8465E", outline=OUT, ow=f.ow(0.022))


def _tears(c, f, amt):
    for s in (-1, 1):
        x = 0.34 * s
        # curved stream along cheek
        pts = [f.H(x, 0.30), f.H(x + 0.035 * s, 0.38), f.H(x + 0.045 * s, 0.48),
               f.H(x + 0.025 * s, 0.56)]
        c.line(pts, rgba("#CFEEFF", 0.65 * amt), 0.05 * f.s, caps=False)
        c.line([(p[0] - 1.2, p[1] - 1.2) for p in pts], rgba("#FFFFFF", 0.75 * amt), 0.016 * f.s, caps=False)
        # droplets travelling
        for k, (dy, rr) in enumerate(((0.50, 0.034), (0.60, 0.046), (0.70, 0.030))):
            if k == 1 or amt > 0.8:
                c.ellipse(*f.H(x + 0.05 * s + 0.01 * k * s, dy), rr * f.s, rr * 1.35 * f.s,
                          fill=rgba("#CFEEFF", 0.9 * amt),
                          outline=rgba("#8FCBE8", 0.55 * amt), ow=f.ow(0.012))
                c.ellipse(*f.H(x + 0.042 * s + 0.01 * k * s, dy - 0.012), rr * 0.28 * f.s,
                          rr * 0.4 * f.s, fill=rgba("#FFFFFF", 0.95 * amt))


def draw_hair_front(c, f):
    ch = f.ch
    if f.char == "tao":
        # bangs with scalloped edge
        outer = [(-1.02, -0.06), (-1.04, -0.55), (-0.86, -0.94), (-0.50, -1.10),
                 (0, -1.16), (0.50, -1.10), (0.86, -0.94), (1.04, -0.55), (1.02, -0.06)]
        inner = [(0.98, 0.08), (0.82, -0.10), (0.62, 0.00), (0.42, -0.13),
                 (0.20, -0.02), (0.0, -0.14), (-0.20, -0.02), (-0.42, -0.13),
                 (-0.62, 0.00), (-0.82, -0.10), (-0.98, 0.08)]
        # side locks behind the fringe
        for sd in (-1, 1):
            lock = catmull([(0.84 * sd, -0.55), (1.06 * sd, 0.02), (1.00 * sd, 0.55),
                            (0.86 * sd, 0.80), (0.74 * sd, 0.55), (0.76 * sd, 0.12),
                            (0.80 * sd, -0.25)], 8, closed=True)
            c.poly([f.H(*p) for p in lock], fill=ch["hair"], outline=OUT, ow=f.ow(0.045))
            c.poly([f.H(*p) for p in [(0.80 * sd, 0.46), (0.94 * sd, 0.72), (0.84 * sd, 0.74)]],
                   fill=rgba(ch["hair_d"], 0.45))
        pts = catmull(outer + inner, 8, closed=True)
        c.poly([f.H(*p) for p in pts], fill=ch["hair"], outline=OUT, ow=f.ow(0.055))
        # shine
        for (a, b) in (((-0.66, -0.78), (-0.22, -0.94)), ((-0.12, -0.99), (0.26, -0.96)),
                       ((0.42, -0.90), (0.68, -0.78))):
            c.line([f.H(*a), f.H(*b)], rgba(ch["hair_l"], 0.65), 0.05 * f.s)
        # rim light along the crown
        c.line([f.H(-0.92, -0.46), f.H(-0.72, -0.82), f.H(-0.35, -1.02), f.H(0.05, -1.10)],
               rgba("#FFD9E4", 0.55), 0.035 * f.s)
        # ahoge
        pts = catmull([(-0.05, -1.14), (-0.03, -1.36), (0.18, -1.44), (0.30, -1.32),
                       (0.16, -1.26), (0.08, -1.16)], 8, closed=True)
        c.poly([f.H(*p) for p in pts], fill=ch["hair"], outline=OUT, ow=f.ow(0.04))
        # heart hair clip
        hx, hy = f.H(0.74, -0.58)
        draw_heart(c, hx, hy, 0.26 * f.s, "#FF4F7B", OUT, f.ow(0.035), rot=0.18)
    else:
        outer = [(-1.02, -0.02), (-1.05, -0.52), (-0.86, -0.92), (-0.50, -1.08),
                 (0, -1.15), (0.50, -1.08), (0.86, -0.92), (1.05, -0.52), (1.02, -0.02)]
        inner = [(0.98, 0.02), (0.78, -0.20), (0.56, -0.02), (0.34, -0.24),
                 (0.14, -0.02), (-0.10, -0.24), (-0.30, -0.02), (-0.55, -0.24),
                 (-0.78, -0.02), (-0.98, 0.02)]
        # side locks behind the fringe
        for sd in (-1, 1):
            lock = catmull([(0.84 * sd, -0.55), (1.06 * sd, 0.02), (1.00 * sd, 0.55),
                            (0.86 * sd, 0.80), (0.74 * sd, 0.55), (0.76 * sd, 0.12),
                            (0.80 * sd, -0.25)], 8, closed=True)
            c.poly([f.H(*p) for p in lock], fill=ch["hair"], outline=OUT, ow=f.ow(0.045))
            c.poly([f.H(*p) for p in [(0.80 * sd, 0.46), (0.94 * sd, 0.72), (0.84 * sd, 0.74)]],
                   fill=rgba(ch["hair_d"], 0.45))
        pts = catmull(outer + inner, 8, closed=True)
        c.poly([f.H(*p) for p in pts], fill=ch["hair"], outline=OUT, ow=f.ow(0.055))
        for s in (-1, 1):
            lock = catmull([(0.88 * s, -0.60), (1.06 * s, -0.10), (0.98 * s, 0.38),
                            (0.82 * s, 0.30), (0.82 * s, -0.20)], 8, closed=True)
            c.poly([f.H(*p) for p in lock], fill=ch["hair_d"], outline=OUT, ow=f.ow(0.04))
        pts = catmull([(-0.2, -1.10), (-0.35, -1.35), (-0.10, -1.40), (0.05, -1.28),
                       (0.0, -1.14)], 8, closed=True)
        c.poly([f.H(*p) for p in pts], fill=ch["hair"], outline=OUT, ow=f.ow(0.04))
        # star clip
        sx, sy = f.H(0.82, -0.56)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = 0.19 * f.s if i % 2 == 0 else 0.07 * f.s
            pts.append((sx + math.cos(a) * rr, sy + math.sin(a) * rr))
        c.poly(pts, fill="#FFE066", outline=OUT, ow=f.ow(0.03))


def heart_pts(cx, cy, r, rot=0.0, squash=1.0):
    pts = []
    for i in range(60):
        t = 2 * math.pi * i / 60
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        x, y = x / 17 * r, y / 17 * r * squash
        x, y = rot_pt(x, y, rot)
        pts.append((cx + x, cy + y))
    return pts

def draw_heart(c, cx, cy, r, fill, outline=OUT, ow=0.04, rot=0.0, shine=True):
    c.poly(heart_pts(cx, cy, r, rot), fill=fill, outline=outline, ow=ow)
    if shine:
        c.ellipse(cx - r * 0.35, cy - r * 0.30, r * 0.17, r * 0.11,
                  fill=rgba("#FFFFFF", 0.75), rot=-0.5)

def _heart_clip():
    return None

def _star_clip():
    return None


def draw_figure(c, char, x, y, s, pose="stand", expr="neutral", flip=False,
                lean=0.0, head_tilt=0.0, body_dy=0.0, head_dx=0.0, look=(0, 0),
                blink=0.0, tears=0.0, blush=0.55, mouth_open=0.0, t=0.0,
                head_only=False, show_arms=True, sparkle_eyes=False, sweat=False):
    f = Fig(char, x, y, s, flip=flip, lean=lean, head_tilt=head_tilt,
            body_dy=body_dy, head_dx=head_dx)
    hands, legs = POSES.get(pose, POSES["stand"])
    draw_hair_back(c, f)
    if not head_only:
        draw_body(c, f, legs)
        if show_arms:
            draw_arm(c, f, -1, hands["l"], bend=1.0)
            draw_arm(c, f, +1, hands["r"], bend=-1.0)
    draw_head(c, f, expr=expr, blink=blink, look=look, tears=tears, blush=blush,
              mouth_open=mouth_open, sweat=sweat, sparkle_eyes=sparkle_eyes)
    draw_hair_front(c, f)
    return f


# ---------------------------------------------------------------- imp
def draw_yiyi(c, x, y, s=30, expr="neutral", t=0.0, alpha=1.0, flip=False):
    """A little doubt blob with one big eye and a question-mark tail."""
    bob = math.sin(t * 2.4) * 0.08
    yy = y + bob * s
    body = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        r = 1 + 0.10 * math.sin(a * 3 + t * 1.6) + 0.05 * math.sin(a * 5 - t * 2)
        body.append((x + math.cos(a) * s * 1.02 * r, yy + math.sin(a) * s * 0.9 * r))
    # tail question mark
    c.line([(x + s * 0.75, yy + s * 0.15), (x + s * 1.05, yy - s * 0.35),
            (x + s * 0.92, yy - s * 0.78), (x + s * 0.55, yy - s * 0.92)],
           rgba("#8A6BC4", 0.9 * alpha), max(2, s * 0.13))
    c.poly(body, fill=rgba("#C4A8F0", alpha), outline=rgba("#5E4386", alpha), ow=max(1.5, s * 0.075))
    # highlight
    c.ellipse(x - s * 0.35, yy - s * 0.35, s * 0.28, s * 0.20,
              fill=rgba("#E6D8FF", 0.8 * alpha), rot=-0.5)
    # eye
    c.ellipse(x + s * 0.12, yy, s * 0.30, s * 0.34, fill=rgba("#FFFDF6", alpha),
              outline=rgba("#5E4386", alpha), ow=max(1.2, s * 0.06))
    c.ellipse(x + s * 0.16, yy + s * 0.02, s * 0.15, s * 0.19, fill=rgba("#4A3160", alpha))
    c.circle(x + s * 0.10, yy - s * 0.09, s * 0.06, fill=rgba("#FFFFFF", alpha))
    if expr == "sad":
        c.line([(x - s * 0.55, yy - s * 0.30), (x - s * 0.28, yy - s * 0.18)],
               rgba("#5E4386", alpha), max(1.2, s * 0.05))
    # tiny arms
    for sd in (-1, 1):
        c.capsule((x + sd * s * 0.92, yy + s * 0.10), (x + sd * s * 1.15, yy + s * 0.30),
                  s * 0.09, fill=rgba("#C4A8F0", alpha), outline=rgba("#5E4386", alpha),
                  ow=max(1.0, s * 0.05))
    if expr == "happy":
        c.line([(x - s * 0.12, yy + s * 0.42), (x + s * 0.02, yy + s * 0.5), (x + s * 0.16, yy + s * 0.42)],
               rgba("#5E4386", alpha), max(1.2, s * 0.05))
