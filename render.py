"""Render the MV: scene -> camera -> transition -> lyrics -> grade -> ffmpeg."""
import os, sys, math, random, argparse, subprocess, bisect, time
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mvlib import (Canvas, W, H, SS, FPS, finish, rgba, clamp, lerp, smooth,
                   ease_in_out, ease_out, hexrgb, soft_glow)
from timeline import SHOTS, LYRICS, TOTAL
from overlays import draw_lyrics, draw_end_card
from characters import heart_pts, OUT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTDIR = os.path.join(ROOT, "out")
os.makedirs(OUTDIR, exist_ok=True)

TW, TH = W * SS, H * SS


def cam_apply(im, cam, u):
    if not cam:
        return im
    e = ease_in_out(u)
    z = lerp(cam["z0"], cam["z1"], e)
    cx = lerp(cam["cx0"], cam["cx1"], e)
    cy = lerp(cam["cy0"], cam["cy1"], e)
    sh = cam.get("shake", 0)
    if sh:
        cx += math.sin(u * 40) * sh
        cy += math.cos(u * 33) * sh * 0.7
    z = max(1.0, z)
    cw, ch = TW / z, TH / z
    left = cx * SS - cw / 2
    top = cy * SS - ch / 2
    left = max(0, min(TW - cw, left))
    top = max(0, min(TH - ch, top))
    box = (left, top, left + cw, top + ch)
    return im.resize((TW, TH), Image.BICUBIC, box=box)


def zoom_img(im, z, cx=W / 2, cy=H / 2, ox=0, oy=0):
    z = max(1.0, z)
    cw, ch = TW / z, TH / z
    left = cx * SS - cw / 2 + ox
    top = cy * SS - ch / 2 + oy
    left = max(0, min(TW - cw, left))
    top = max(0, min(TH - ch, top))
    return im.resize((TW, TH), Image.BICUBIC, box=(left, top, left + cw, top + ch))


def lowmask(fn):
    m = Image.new("L", (320, 180), 0)
    d = ImageDraw.Draw(m)
    fn(d)
    return m.resize((TW, TH), Image.BILINEAR)


def streaks(im, n=40, angle=0.0, color=(255, 250, 245), alpha=90, seed=3):
    d = ImageDraw.Draw(im, "RGBA")
    rng = random.Random(seed)
    for i in range(n):
        y = rng.uniform(0, TH)
        x = rng.uniform(-200, TW)
        ln = rng.uniform(160, 900)
        w = rng.uniform(1, 7)
        d.line([(x, y), (x + math.cos(angle) * ln, y + math.sin(angle) * ln)],
               fill=color + (int(alpha * rng.uniform(0.2, 1)),), width=int(w))
    return im


def t_cut(prev, cur, u, t):
    return cur


def t_fade(prev, cur, u, t):
    a = smooth(clamp((u - 0.15) / 0.85))
    if prev is None:
        return Image.blend(Image.new("RGB", cur.size, (12, 8, 18)), cur, a)
    return Image.blend(prev, cur, a)


def t_flash(prev, cur, u, t):
    base = Image.blend(prev, cur, smooth(u)) if prev is not None else cur
    a = math.sin(math.pi * clamp(u)) ** 0.65
    return Image.blend(base, Image.new("RGB", cur.size, (255, 247, 238)), a * 0.92)


def t_white(prev, cur, u, t):
    a = math.sin(math.pi * clamp(u)) ** 0.5
    base = Image.blend(prev, cur, smooth(u)) if prev is not None else cur
    return Image.blend(base, Image.new("RGB", cur.size, (255, 252, 246)), a * 0.98)


def t_whip_lr(prev, cur, u, t):
    return _whip(prev, cur, u, -1)


def t_whip_rl(prev, cur, u, t):
    return _whip(prev, cur, u, 1)


def _whip(prev, cur, u, d):
    if prev is None:
        return cur
    e = ease_in_out(u)
    off = int(TW * 1.05 * e) * d
    im = Image.new("RGB", (TW, TH), (255, 248, 240))
    im.paste(prev, (-off, 0))
    im.paste(cur, (TW * d - off, 0))
    im = streaks(im, 50, 0.0, (255, 250, 244), 80, 5)
    return im.filter(ImageFilter.GaussianBlur(2.0))


def t_punch(prev, cur, u, t):
    e = ease_in_out(u)
    if prev is None:
        return zoom_img(cur, 1 + 0.22 * (1 - e))
    a = int(255 * (1 - e))
    im = zoom_img(prev, 1 + 0.24 * e)
    im2 = zoom_img(cur, 1.28 - 0.28 * e)
    return Image.blend(im, im2, e)


def t_zoom(prev, cur, u, t):
    e = ease_in_out(u)
    if prev is None:
        return zoom_img(cur, 1.35 - 0.35 * e)
    im = zoom_img(prev, 1 + 0.18 * e)
    im2 = zoom_img(cur, 1.4 - 0.4 * e)
    return Image.blend(im, im2, smooth(e))


def t_iris(prev, cur, u, t):
    if prev is None:
        return cur
    r = 30 + ease_in_out(u) * 1600
    m = lowmask(lambda d: d.ellipse([640 - r, 360 - r, 640 + r, 360 + r], fill=255))
    return Image.composite(cur, prev, m)


def t_heart(prev, cur, u, t):
    if prev is None:
        return cur
    r = 40 + ease_in_out(u) * 900
    pts = heart_pts(160, 78, r / 4, 0.0, 1.0)
    m = lowmask(lambda d: d.polygon(pts, fill=255))
    return Image.composite(cur, prev, m)


def t_blinds(prev, cur, u, t):
    if prev is None:
        return cur
    e = ease_in_out(u)
    im = prev.copy()
    n = 7
    for i in range(n):
        y0 = i * TH / n
        h = TH / n
        hh = h * e
        band = cur.crop((0, int(y0), TW, int(y0 + h)))
        band = band.resize((TW, max(1, int(hh))), Image.BILINEAR)
        im.paste(band, (0, int(y0 + (h - hh) / 2)))
    return im


def t_glitch(prev, cur, u, t):
    if prev is None:
        return cur
    e = smooth(u)
    im = Image.blend(prev, cur, e)
    arr = np.asarray(im).copy()
    rng = random.Random(int(t * 30) + 5)
    for k in range(10):
        y = rng.randrange(0, TH - 20)
        h = rng.randrange(4, 34)
        dx = int(rng.uniform(-70, 70) * (1 - abs(e - 0.5) * 1.2))
        arr[y:y + h] = np.roll(arr[y:y + h], dx, axis=1)
    out = Image.fromarray(arr)
    # rgb split
    r, g, b = out.split()
    r = ImageChops.offset(r, int(6 * (1 - e)), 0)
    b = ImageChops.offset(b, -int(6 * (1 - e)), 0)
    return Image.merge("RGB", (r, g, b))


def t_tear(prev, cur, u, t):
    if prev is None:
        return cur
    e = ease_in_out(u)
    m = Image.new("L", (320, 180), 0)
    d = ImageDraw.Draw(m)
    pts = [(0, 0), (320, 0)]
    edge = int(320 * e)
    for i in range(0, 181, 10):
        pts.append((edge + math.sin(i * 0.4) * 14 + 20, i))
    pts.append((0, 180))
    d.polygon(pts, fill=255)
    m = m.resize((TW, TH), Image.BILINEAR)
    return Image.composite(cur, prev, m)


def t_ink(prev, cur, u, t):
    if prev is None:
        return cur
    e = ease_in_out(u)
    r = 40 + e * 1200
    pts = []
    for i in range(26):
        a = i / 26 * 6.283
        rr = r * (0.72 + 0.28 * math.sin(a * 3 + 1.3))
        pts.append((160 + math.cos(a) * rr / 4, 90 + math.sin(a) * rr / 4))
    m = lowmask(lambda d: d.polygon(pts, fill=255))
    return Image.composite(cur, prev, m)


def t_spin(prev, cur, u, t):
    if prev is None:
        return cur
    e = ease_in_out(u)
    im = prev.rotate(-30 * e, resample=Image.BICUBIC)
    im = ZoomFill(im)
    im2 = cur.rotate(25 * (1 - e), resample=Image.BICUBIC)
    im2 = ZoomFill(im2)
    return Image.blend(im, im2, smooth(e))


def ZoomFill(im):
    # scale to fill 2560x1440 then center crop
    s = max(TW / im.width, TH / im.height) * 1.02
    im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
    x = (im.width - TW) // 2
    y = (im.height - TH) // 2
    return im.crop((x, y, x + TW, y + TH))


def t_dissolve(prev, cur, u, t):
    if prev is None:
        return cur
    rng = np.random.default_rng(11)
    n = rng.random((180, 320)).astype(np.float32)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((320, 180)))
    m = Image.fromarray(((n.astype(np.float32) / 255) < smooth(u)).astype(np.uint8) * 255, "L")
    m = m.resize((TW, TH), Image.BILINEAR)
    return Image.composite(cur, prev, m)


def t_ripple(prev, cur, u, t):
    if prev is None:
        return cur
    e = ease_in_out(u)
    r = 20 + e * 1700
    m = Image.new("L", (320, 180), 0)
    d = ImageDraw.Draw(m)
    for k in range(3):
        rr = (r - k * 90) / 4
        if rr > 1:
            d.ellipse([160 - rr, 90 - rr, 160 + rr, 90 + rr], outline=255, width=40)
    m = m.filter(ImageFilter.GaussianBlur(6)).resize((TW, TH), Image.BILINEAR)
    return Image.composite(cur, prev, m)


TRANS = {
    "cut": t_cut, "fade": t_fade, "flash": t_flash, "white": t_white,
    "whip_lr": t_whip_lr, "whip_rl": t_whip_rl, "punch": t_punch, "zoom": t_zoom,
    "iris": t_iris, "heart": t_heart, "blinds": t_blinds, "glitch": t_glitch,
    "tear": t_tear, "ink": t_ink, "spin": t_spin, "dissolve": t_dissolve,
    "ripple": t_ripple,
}
TRANS_DUR = {
    "cut": 0.0, "fade": 0.5, "flash": 0.18, "white": 0.20, "whip_lr": 0.19,
    "whip_rl": 0.19, "punch": 0.20, "zoom": 0.22, "iris": 0.26, "heart": 0.28,
    "blinds": 0.26, "glitch": 0.24, "tear": 0.26, "ink": 0.28, "spin": 0.28,
    "dissolve": 0.30, "ripple": 0.28,
}

STARTS = [s["t0"] for s in SHOTS]


def shot_index(t):
    return max(0, bisect.bisect_right(STARTS, t) - 1)


def lyric_at(t):
    for ln in LYRICS:
        if ln[1] - 0.30 <= t <= ln[2] + 0.25:
            return ln
    return None


def render_scene(i, t):
    s = SHOTS[i]
    t0, t1 = s["t0"], s["t1"]
    local = t - t0
    u = clamp(local / max(1e-3, t1 - t0))
    c = Canvas()
    s["fn"](c, local, s["p"])
    im = cam_apply(c.im, s.get("cam"), u)
    return im


def compose_frame(t, prev_finished=None, trans_prev=None, cur_shot=None):
    i = shot_index(t)
    s = SHOTS[i]
    local = t - s["t0"]
    base = render_scene(i, t)
    tr = s["tr"]
    dur = TRANS_DUR.get(tr, 0.2)
    if tr != "cut" and local < dur and trans_prev is not None:
        u = clamp(local / dur)
        base = TRANS[tr](trans_prev, base, u, t)
    return base, i


def add_ui(img, t, i):
    s = SHOTS[i]
    c = Canvas()
    c.im = img
    c.d = ImageDraw.Draw(c.im, "RGBA")
    if s.get("ui"):
        s["p"]["_gt"] = t
        s["ui"](c, t - s["t0"], s["p"])
    if t < 34.4:
        ln = lyric_at(t)
        if ln:
            draw_lyrics(c, t, ln)
    return c


def grade_night(im, amt=0.0):
    if amt <= 0:
        return im
    a = np.asarray(im).astype(np.float32)
    a[:, :, 0] *= (1 - 0.06 * amt)
    a[:, :, 1] *= (1 - 0.02 * amt)
    a[:, :, 2] *= (1 + 0.10 * amt)
    a[:, :, :3] += np.array([4, 6, 14], dtype=np.float32) * amt
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def render_frame(t):
    i = shot_index(t)
    s = SHOTS[i]
    scene = render_scene(i, t)
    return scene


def run_ffmpeg(out_path, frames_iter, nframes):
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", os.path.join(ROOT, "ref_analysis", "bgm.wav"),
           "-c:v", "libx264", "-preset", "medium", "-crf", "16",
           "-pix_fmt", "yuv420p", "-profile:v", "high", "-level", "4.1",
           "-c:a", "aac", "-b:a", "192k", "-ac", "2",
           "-shortest", "-movflags", "+faststart", out_path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    for k, frame in enumerate(frames_iter):
        proc.stdin.write(frame.tobytes())
        if k % 60 == 0:
            el = time.time() - t_start
            print(f"  frame {k}/{nframes}  {el:.0f}s  ({k / max(1, el):.2f} fps)", flush=True)
    proc.stdin.close()
    proc.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", type=str, default="")
    ap.add_argument("--out", type=str, default=os.path.join(OUTDIR, "mv_test.mp4"))
    ap.add_argument("--fps", type=int, default=FPS)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=TOTAL)
    args = ap.parse_args()
    if args.frames:
        for f in args.frames.split(","):
            t = float(f)
            i = shot_index(t)
            s = SHOTS[i]
            scene = render_scene(i, t)
            c = add_ui(scene, t, i)
            im = finish(c, vig=s["p"].get("vig", 0.45), grain_amt=0.04,
                        bloom_gain=s["p"].get("bloom", 0.16))
            im = grade_night(im, s["p"].get("night", 0.0))
            im.resize((W, H)).save(os.path.join(ROOT, "frames", f"f_{t:06.2f}.png"))
            print("frame", t, "shot", i, s["fn"].__name__)
        return

    nframes = int(round((args.end - args.start) * args.fps))
    last_scene = None
    trans_prev = None
    cur_i = -1

    def gen():
        nonlocal last_scene, trans_prev, cur_i
        for k in range(nframes):
            t = args.start + k / args.fps
            i = shot_index(t)
            if i != cur_i:
                cur_i = i
                tr = SHOTS[i]["tr"]
                if tr != "cut" and last_scene is not None:
                    trans_prev = last_scene
                else:
                    trans_prev = None
            s = SHOTS[i]
            scene = render_scene(i, t)
            local = t - s["t0"]
            tr = s["tr"]
            dur = TRANS_DUR.get(tr, 0.2)
            if tr != "cut" and local < dur and trans_prev is not None:
                u = clamp(local / dur)
                scene = TRANS[tr](trans_prev, scene, u, t)
            last_scene = scene.copy()
            c = add_ui(scene, t, i)
            im = finish(c, vig=s["p"].get("vig", 0.45), grain_amt=0.04,
                        bloom_gain=s["p"].get("bloom", 0.16))
            im = grade_night(im, s["p"].get("night", 0.0))
            yield im.resize((W, H), Image.LANCZOS)

    run_ffmpeg(args.out, gen(), nframes)
    print("done", args.out)


if __name__ == "__main__":
    main()
