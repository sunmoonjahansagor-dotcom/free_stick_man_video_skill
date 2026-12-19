#!/usr/bin/env python3
"""ZunuTales — "The Stain Nobody Saw" — 9:16 stickman Short renderer.

Pure code: PIL drawing at 2x supersampling, piped to FFmpeg.
Usage:
  python3 render.py frames [--fps 30] [--only 0-42] [--still 12.5 out.png]
  python3 render.py video out_silent.mp4
All story timing comes from timeline.json, so the cut can be re-timed to a
recorded voiceover without touching scene code.
"""
import json, math, os, sys, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
W, H = TL["format"]["width"], TL["format"]["height"]
FPS = TL["format"]["fps"]
DUR = TL["format"]["duration"]
SS = 2  # supersample factor

# ---------------------------------------------------------------- brand palette
PAPER = (251, 247, 239)
INK = (30, 30, 36)
ORANGE = (255, 122, 26)      # Zunu's scarf + caption accent (brand colour)
TEAL = (22, 160, 150)        # Mira's scarf
COFFEE = (122, 74, 38)
KETCHUP = (214, 48, 49)
SPOT = (255, 214, 102)
NIGHT = (28, 36, 60)
WHITE = (255, 255, 255)
GREY = (160, 160, 168)
SHIRT = (255, 255, 255)

FONT_DIR = os.path.join(HERE, "fonts")
def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), int(size * SS))

# ---------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_back(t, s=1.7):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def mix(c1, c2, t): return tuple(int(lerp(a, b, clamp(t))) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- canvas w/ camera
class Canvas:
    def __init__(self, bg):
        self.img = Image.new("RGBA", (W * SS, H * SS), bg + (255,))
        self.d = ImageDraw.Draw(self.img)
        self.cx, self.cy, self.z = W / 2, H / 2, 1.0

    def cam(self, cx, cy, z):
        self.cx, self.cy, self.z = cx, cy, z

    def P(self, x, y):
        return ((x - self.cx) * self.z + W / 2) * SS, ((y - self.cy) * self.z + H / 2) * SS

    def L(self, w):  # line width
        return max(1, int(w * self.z * SS))

    def line(self, pts, col=INK, w=10, joint=True):
        pp = [self.P(*p) for p in pts]
        lw = self.L(w)
        self.d.line(pp, fill=col, width=lw, joint="curve" if joint else None)
        r = lw / 2
        for (x, y) in (pp[0], pp[-1]):  # round caps
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    def circle(self, x, y, r, fill=None, outline=INK, w=10):
        X, Y = self.P(x, y); R = r * self.z * SS
        self.d.ellipse([X - R, Y - R, X + R, Y + R], fill=fill,
                       outline=outline, width=self.L(w) if outline else 0)

    def ellipse(self, x, y, rx, ry, fill=None, outline=INK, w=10):
        X, Y = self.P(x, y)
        self.d.ellipse([X - rx * self.z * SS, Y - ry * self.z * SS, X + rx * self.z * SS, Y + ry * self.z * SS],
                       fill=fill, outline=outline, width=self.L(w) if outline else 0)

    def poly(self, pts, fill=None, outline=INK, w=10):
        pp = [self.P(*p) for p in pts]
        if fill: self.d.polygon(pp, fill=fill)
        if outline: self.line(pts + [pts[0]], outline, w)

    def rrect(self, x0, y0, x1, y1, r, fill=None, outline=INK, w=10):
        a, b = self.P(x0, y0); c, d = self.P(x1, y1)
        self.d.rounded_rectangle([a, b, c, d], radius=r * self.z * SS, fill=fill,
                                 outline=outline, width=self.L(w) if outline else 0)

    def arc(self, x, y, r, a0, a1, col=INK, w=8):
        X, Y = self.P(x, y); R = r * self.z * SS
        self.d.arc([X - R, Y - R, X + R, Y + R], a0, a1, fill=col, width=self.L(w))

    def text(self, x, y, s, f, col=INK, anchor="mm", stroke=0, stroke_col=INK, world=True):
        X, Y = self.P(x, y) if world else (x * SS, y * SS)
        self.d.text((X, Y), s, font=f, fill=col, anchor=anchor,
                    stroke_width=int(stroke * SS), stroke_fill=stroke_col)

    def overlay(self, fn, alpha=1.0):
        """Draw translucent shapes: fn(draw_canvas) onto a transparent layer."""
        layer = Canvas.__new__(Canvas)
        layer.img = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        layer.d = ImageDraw.Draw(layer.img)
        layer.cx, layer.cy, layer.z = self.cx, self.cy, self.z
        fn(layer)
        if alpha < 1.0:
            a = layer.img.getchannel("A").point(lambda v: int(v * alpha))
            layer.img.putalpha(a)
        self.img.alpha_composite(layer.img)
        self.d = ImageDraw.Draw(self.img)

    def vignette(self, strength, col=(0, 0, 0)):
        if strength <= 0: return
        small = Image.new("L", (108, 192), 0)
        sd = ImageDraw.Draw(small)
        for i in range(40):
            k = i / 40
            sd.ellipse([-30 + k * 50, -20 + k * 70, 138 - k * 50, 212 - k * 70], fill=int(255 * k))
        mask = small.filter(ImageFilter.GaussianBlur(8)).resize(self.img.size)
        mask = mask.point(lambda v: int((255 - v) * strength))
        shade = Image.new("RGBA", self.img.size, col + (255,))
        shade.putalpha(mask)
        self.img.alpha_composite(shade)
        self.d = ImageDraw.Draw(self.img)

    def final(self):
        return self.img.convert("RGB").resize((W, H), Image.LANCZOS)

# ---------------------------------------------------------------- character rig
def limb(c, x, y, a1, a2, l1, l2, w, col=INK):
    """a1: angle from straight-down (deg, + = towards screen-right); a2 relative bend."""
    r1 = math.radians(a1); r2 = math.radians(a1 + a2)
    ex, ey = x + math.sin(r1) * l1, y + math.cos(r1) * l1
    hx, hy = ex + math.sin(r2) * l2, ey + math.cos(r2) * l2
    c.line([(x, y), (ex, ey), (hx, hy)], col, w)
    return (hx, hy)

DEFAULT_POSE = dict(la=(-18, -8), ra=(18, 8), ll=(-8, 4), rl=(8, -4))

def stickman(c, x, y, h, pose=None, face="neutral", look=(0, 0), who="zunu",
             stain=0.0, stain_col=COFFEE, scarf=True, tilt=0.0, blink=0.0,
             shirt=SHIRT, extra=None, cover=None, sweat=0.0, line_col=INK):
    """Draw a ZunuTales figure with feet at (x, y), total height h.
    Returns dict of useful anchor points."""
    p = dict(DEFAULT_POSE); p.update(pose or {})
    u = h / 1.0
    w = 0.03 * u
    hip = (x, y - 0.40 * u)
    sh_y = y - 0.70 * u
    neck = (x, y - 0.75 * u)
    head = (x + tilt * 0.04 * u, y - 0.88 * u)
    hr = 0.125 * u
    # legs
    limb(c, hip[0] - 0.04 * u, hip[1], *p["ll"], 0.2 * u, 0.2 * u, w, line_col)
    limb(c, hip[0] + 0.04 * u, hip[1], *p["rl"], 0.2 * u, 0.2 * u, w, line_col)
    # torso (shirt bean)
    c.rrect(x - 0.11 * u, sh_y - 0.03 * u, x + 0.11 * u, hip[1] + 0.02 * u, 0.06 * u, fill=shirt, outline=line_col, w=w * 0.8)
    chest = (x, y - 0.58 * u)
    if stain > 0:
        s = stain
        c.ellipse(chest[0] + 0.01 * u, chest[1], 0.045 * u * s, 0.04 * u * s, fill=stain_col, outline=None)
        c.circle(chest[0] - 0.035 * u * s, chest[1] - 0.03 * u * s, 0.014 * u * s, fill=stain_col, outline=None)
        c.circle(chest[0] + 0.05 * u * s, chest[1] + 0.035 * u * s, 0.011 * u * s, fill=stain_col, outline=None)
        c.line([(chest[0] + 0.012 * u, chest[1] + 0.03 * u * s), (chest[0] + 0.012 * u, chest[1] + 0.075 * u * s)], stain_col, 0.012 * u * s + 1)
    if who == "zunu":  # tie
        c.poly([(x - 0.012 * u, sh_y - 0.02 * u), (x + 0.012 * u, sh_y - 0.02 * u), (x + 0.018 * u, sh_y + 0.07 * u), (x, sh_y + 0.09 * u), (x - 0.018 * u, sh_y + 0.07 * u)], fill=(52, 73, 120), outline=None)
    # scarf
    if scarf:
        col = ORANGE if who == "zunu" else TEAL if who == "mira" else (190, 190, 196)
        c.rrect(x - 0.09 * u, neck[1] - 0.02 * u, x + 0.09 * u, neck[1] + 0.045 * u, 0.02 * u, fill=col, outline=None)
        if who in ("zunu", "mira"):
            c.poly([(x + 0.04 * u, neck[1] + 0.03 * u), (x + 0.085 * u, neck[1] + 0.03 * u), (x + 0.10 * u, neck[1] + 0.15 * u), (x + 0.06 * u, neck[1] + 0.15 * u)], fill=col, outline=None)
    if cover:
        cover(c, chest, u)
    # arms
    hands = {}
    hands["l"] = limb(c, x - 0.10 * u, sh_y + 0.01 * u, *p["la"], 0.17 * u, 0.17 * u, w, line_col)
    hands["r"] = limb(c, x + 0.10 * u, sh_y + 0.01 * u, *p["ra"], 0.17 * u, 0.17 * u, w, line_col)
    for hx, hy in hands.values():
        c.circle(hx, hy, 0.02 * u, fill=line_col, outline=None)
    # head
    c.circle(head[0], head[1], hr, fill=WHITE, outline=line_col, w=w)
    if who == "zunu":  # signature curl
        hx, hy = head[0] + 0.01 * u, head[1] - hr
        pts = []
        for i in range(28):
            a = math.radians(200 + i * 14); rr = 0.045 * u * (1 - i / 40)
            pts.append((hx + 0.02 * u + math.cos(a) * rr, hy - 0.035 * u + math.sin(a) * rr))
        c.line([(hx - 0.01 * u, hy + 0.005 * u)] + pts, line_col, w * 0.75)
    elif who == "mira":
        c.circle(head[0] - 0.02 * u, head[1] - hr - 0.03 * u, 0.05 * u, fill=line_col, outline=None)
        c.arc(head[0], head[1], hr * 1.0, 190, 350, line_col, w * 1.6)
    elif who == "guy":  # passerby: flat cap
        c.poly([(head[0] - hr, head[1] - 0.04 * u), (head[0] + hr * 1.3, head[1] - 0.04 * u), (head[0] + hr * 0.7, head[1] - hr - 0.01 * u), (head[0] - hr * 0.8, head[1] - hr)], fill=(90, 90, 110), outline=None)
    elif who == "boss":
        c.line([(head[0] - 0.07 * u, head[1] - 0.02 * u), (head[0] + 0.07 * u, head[1] - 0.02 * u)], line_col, w * 0.6)
    # face
    ex = 0.045 * u; ey = head[1] - 0.01 * u
    lx, ly = look[0] * 0.025 * u + tilt * 0.03 * u, look[1] * 0.02 * u
    if face in ("wide", "shock"):
        for s in (-1, 1):
            c.circle(head[0] + s * ex + lx * 0.4, ey, 0.032 * u, fill=WHITE, outline=line_col, w=w * 0.5)
            c.circle(head[0] + s * ex + lx, ey + ly, 0.013 * u, fill=line_col, outline=None)
    elif blink > 0.5 or face == "closed":
        for s in (-1, 1):
            c.line([(head[0] + s * ex - 0.018 * u, ey), (head[0] + s * ex + 0.018 * u, ey)], line_col, w * 0.5)
    else:
        for s in (-1, 1):
            c.circle(head[0] + s * ex + lx, ey + ly, 0.014 * u, fill=line_col, outline=None)
    my = head[1] + 0.055 * u
    mx = head[0] + lx * 0.5
    if face == "smile":
        c.arc(mx, my - 0.03 * u, 0.04 * u, 20, 160, line_col, w * 0.55)
    elif face == "shock":
        c.ellipse(mx, my, 0.02 * u, 0.028 * u, fill=line_col, outline=None)
    elif face == "worried":
        c.arc(mx, my + 0.03 * u, 0.035 * u, 205, 335, line_col, w * 0.55)
        c.line([(head[0] - 0.07 * u, ey - 0.045 * u), (head[0] - 0.025 * u, ey - 0.06 * u)], line_col, w * 0.4)
        c.line([(head[0] + 0.07 * u, ey - 0.045 * u), (head[0] + 0.025 * u, ey - 0.06 * u)], line_col, w * 0.4)
    elif face == "wobbly":
        pts = [(mx - 0.04 * u + i * 0.01 * u, my + (0.006 * u if i % 2 else -0.006 * u)) for i in range(9)]
        c.line(pts, line_col, w * 0.45)
    elif face == "wide":
        c.line([(mx - 0.02 * u, my), (mx + 0.02 * u, my)], line_col, w * 0.5)
    else:
        c.line([(mx - 0.025 * u, my), (mx + 0.025 * u, my)], line_col, w * 0.5)
    if sweat > 0:
        sx, sy = head[0] + hr * 0.95, head[1] - hr * 0.3 + sweat * 0.05 * u
        c.poly([(sx, sy - 0.03 * u), (sx + 0.016 * u, sy), (sx, sy + 0.012 * u), (sx - 0.016 * u, sy)], fill=(110, 190, 240), outline=None)
    return dict(head=head, hr=hr, chest=chest, hands=hands, neck=neck, u=u)

# ---------------------------------------------------------------- props
def coffee_cup(c, x, y, s, tilt=0.0):
    """Paper cup, bottom-center (x,y), height s. tilt in degrees (rotate around bottom)."""
    def R(px, py):
        a = math.radians(tilt)
        dx, dy = px - x, py - y
        return (x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a))
    body = [R(x - 0.30 * s, y), R(x + 0.30 * s, y), R(x + 0.38 * s, y - s), R(x - 0.38 * s, y - s)]
    c.poly(body, fill=WHITE, outline=INK, w=0.035 * s)
    sleeve = [R(x - 0.33 * s, y - 0.35 * s), R(x + 0.33 * s, y - 0.35 * s), R(x + 0.36 * s, y - 0.7 * s), R(x - 0.36 * s, y - 0.7 * s)]
    c.poly(sleeve, fill=ORANGE, outline=INK, w=0.03 * s)
    lid = [R(x - 0.42 * s, y - s), R(x + 0.42 * s, y - s), R(x + 0.38 * s, y - 1.1 * s), R(x - 0.38 * s, y - 1.1 * s)]
    c.poly(lid, fill=(240, 236, 228), outline=INK, w=0.03 * s)
    lx, ly = R(x, y - 0.53 * s)
    c.text(lx, ly, "Z", font("Poppins-ExtraBold.ttf", 0.28 * s * c.z), col=WHITE)
    return R(x + 0.40 * s, y - 1.08 * s)  # spout/lip point

def spotlight(c, x_top, y_top, x_bot, y_bot, half_w, alpha):
    if alpha <= 0: return
    def f(l):
        l.poly([(x_top - 30, y_top), (x_top + 30, y_top), (x_bot + half_w, y_bot), (x_bot - half_w, y_bot)], fill=SPOT + (120,), outline=None)
        l.ellipse(x_bot, y_bot, half_w, half_w * 0.22, fill=SPOT + (150,), outline=None)
    c.overlay(f, alpha)

def eye(c, x, y, r, open_, look_x, look_y, col=INK, fill=WHITE):
    if open_ <= 0.02:
        c.line([(x - r, y), (x + r, y)], col, r * 0.18); return
    ry = r * 0.62 * open_
    c.ellipse(x, y, r, ry, fill=fill, outline=col, w=r * 0.14)
    pr = min(ry * 0.85, r * 0.42)
    dx, dy = look_x - x, look_y - y
    d = math.hypot(dx, dy) or 1
    c.circle(x + dx / d * r * 0.4, y + dy / d * ry * 0.35, pr, fill=col, outline=None)

def bubble(c, x, y, w_, h_, txt, f, tail=(0, 1), col=WHITE, txt_col=INK, scale=1.0):
    if scale <= 0.01: return
    w_ *= scale; h_ *= scale
    tx = x + tail[0] * w_ * 0.25
    c.poly([(tx - 26 * scale, y + h_ / 2 - 6), (tx + 26 * scale, y + h_ / 2 - 6), (tx + tail[0] * 50 * scale, y + h_ / 2 + 60 * scale)], fill=col, outline=None)
    c.rrect(x - w_ / 2, y - h_ / 2, x + w_ / 2, y + h_ / 2, 40 * scale, fill=col, outline=INK, w=7)
    c.line([(tx - 26 * scale, y + h_ / 2), (tx + tail[0] * 50 * scale, y + h_ / 2 + 60 * scale), (tx + 26 * scale, y + h_ / 2)], INK, 7)
    if scale > 0.6:
        c.text(x, y, txt, f, col=txt_col)

def tag(c, x, y, txt, f, col=INK, bg=WHITE, s=1.0, rot_box=True):
    if s <= 0.01: return
    tw = f.getlength(txt) / SS / c.z
    c.rrect(x - (tw / 2 + 28) * s, y - 48 * s, x + (tw / 2 + 28) * s, y + 48 * s, 22 * s, fill=bg, outline=INK, w=6)
    if s > 0.7:
        c.text(x, y + 2, txt, f, col=col)

def paper_bg(c, col=PAPER, grid=True):
    if grid:
        for gx in range(0, W + 1, 90):
            c.d.line([(gx * SS, 0), (gx * SS, H * SS)], fill=mix(col, (215, 210, 200), 0.35), width=2)
        for gy in range(0, H + 1, 90):
            c.d.line([(0, gy * SS), (W * SS, gy * SS)], fill=mix(col, (215, 210, 200), 0.35), width=2)

# ---------------------------------------------------------------- scenes
def S1(t):  # 0-3  drop + splat + spotlight
    c = Canvas(PAPER); paper_bg(c)
    z = lerp(1.0, 1.25, ease(t / 3.0))
    shake = 10 * math.sin(t * 80) * max(0, 1 - (t - 1.05) / 0.25) if t > 1.05 else 0
    c.cam(540 + shake, 980, z)
    # Zunu big, chest centred
    st = ease_back(prog(t, 1.05, 1.3)) if t > 1.05 else 0
    face = "neutral" if t < 1.05 else "shock"
    pose = dict(DEFAULT_POSE)
    pose["ra"] = (lerp(120, 135, ease(prog(t, 0, 0.5))), -95)
    if t > 1.2: pose.update(la=(-40, -60))
    info = stickman(c, 540, 1900, 1500, pose, face=face, look=(0, 1) if t > 0.4 else (0.8, -0.6), stain=st, sweat=prog(t, 1.6, 2.8))
    # cup held in right hand, tipping toward chest, drop falling
    tilt = lerp(-5, -38, ease(prog(t, 0.0, 0.5)))
    hx, hy = info["hands"]["r"]
    lip = coffee_cup(c, hx - 20, hy + 60, 200, tilt=tilt)
    chest = info["chest"]
    if t < 1.05:
        k = prog(t, 0.15, 1.05)
        dx, dy = lerp(lip[0], chest[0], k), lerp(lip[1], chest[1], k * k)
        c.poly([(dx, dy - 38), (dx + 20, dy), (dx, dy + 18), (dx - 20, dy)], fill=COFFEE, outline=None)
    elif t < 1.5:  # splash droplets
        k = prog(t, 1.05, 1.5)
        for i in range(7):
            a = math.radians(200 + i * 22)
            c.circle(chest[0] + math.cos(a) * 160 * k, chest[1] + math.sin(a) * 120 * k + 200 * k * k, 14 * (1 - k), fill=COFFEE, outline=None)
    # spotlight slam + vignette
    if t > 1.15:
        a = prog(t, 1.15, 1.25)
        c.vignette(0.55 * a)
        spotlight(c, 540, -100, 540, 1880, 520, 0.85 * a)
    return c

def S2(t):  # 3-6.4  label shot
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, lerp(1000, 960, ease(t / 3.4)), lerp(1.0, 1.08, ease(t / 3.4)))
    fid = math.sin(t * 9) * 4
    pose = dict(la=(-25 + fid, -20), ra=(25 - fid, 20))
    info = stickman(c, 540, 1560, 1050, pose, face="worried", look=(0, 1), stain=1.0, sweat=(t * 0.6) % 1)
    f = font("Poppins-ExtraBold.ttf", 46)
    s1 = ease_back(prog(t, 0.3, 0.55)); s2 = ease_back(prog(t, 1.15, 1.4))
    tag(c, 250, 560, "WHITE SHIRT", f, s=s1)
    # clock tag
    if s2 > 0:
        c.circle(840, 560, 95 * s2, fill=WHITE, outline=INK, w=8)
        if s2 > 0.7:
            c.line([(840, 560), (840, 495)], INK, 10)
            c.line([(840, 560), (885, 560)], INK, 10)
            c.text(840, 690, "MEETING 9:00", f, col=KETCHUP)
    # red marker circle drawn around stain
    k = prog(t, 2.5, 3.1)
    if k > 0:
        ch = info["chest"]
        pts = [(ch[0] + math.cos(math.radians(a)) * 120, ch[1] + math.sin(math.radians(a)) * 95) for a in range(-80, int(-80 + 380 * k), 8)]
        if len(pts) > 1: c.line(pts, KETCHUP, 12)
        if k > 0.9:
            c.text(ch[0] + 260, ch[1] - 120, "dead center", font("Caveat.ttf", 80), col=KETCHUP)
    return c

def train_bg(c, dark):
    c.d.rectangle([0, 0, W * SS, H * SS], fill=mix(PAPER, (205, 214, 220), 0.5 + dark * 0.3))
    for i, wx in enumerate([60, 420, 780]):
        c.rrect(wx, 380, wx + 260, 760, 30, fill=mix((190, 220, 235), NIGHT, dark * 0.6), outline=INK, w=8)
    c.line([(0, 820), (2000, 820)], INK, 8)
    for px in (300, 760):
        c.line([(px, 0), (px, 1500)], (150, 150, 160), 14)
    c.rrect(-20, 1480, 1100, 1560, 10, fill=(120, 130, 150), outline=INK, w=8)

PASSENGERS = [(150, 1500, 640), (330, 1500, 600), (790, 1500, 620), (960, 1500, 660)]

def S3(t):  # 6.4-9.4 train, everyone staring
    c = Canvas(PAPER)
    dark = prog(t, 1.5, 2.6)
    sway = math.sin(t * 6) * 6
    c.cam(540 + sway, 1000, lerp(1.0, 1.12, ease(t / 3)))
    train_bg(c, dark)
    turned = ease_out(prog(t, 1.7, 1.9))
    for i, (px, py, ph) in enumerate(PASSENGERS):
        lk = (1 if px < 540 else -1) * turned
        stickman(c, px, py, ph, face="wide" if turned > 0.5 else "neutral", look=(lk, 0), who="other", scarf=False,
                 shirt=[(200, 220, 255), (255, 220, 200), (220, 255, 220), (240, 230, 255)][i], tilt=lk * 0.5)
    spotlight(c, 540, -100, 540, 1500, 260, 0.9 * prog(t, 1.6, 1.9))
    zi = stickman(c, 540, 1500, 760, dict(la=(-25, -10), ra=(160, 20)), face="worried", look=(-0.6 + math.sin(t * 8) * 0.8, 0), stain=1.0, sweat=(t * 0.8) % 1)
    hx, hy = zi["hands"]["r"]
    c.line([(hx, 820), (hx, hy - 30)], (150, 150, 160), 8); c.circle(hx, hy - 12, 22, outline=(150, 150, 160), w=8)
    c.vignette(0.5 * dark)
    # wall eyes
    o = ease_back(prog(t, 2.2, 2.45))
    for (ex, ey, r) in [(190, 570, 70), (550, 560, 80), (910, 570, 70), (110, 1000, 55), (980, 1010, 60), (540, 260, 60)]:
        if o > 0: eye(c, ex, ey, r * min(o, 1.2), 1.0, 540, 1100)
    return c

def S4(t):  # 9.4-14.2 hide it: folder, hand, whole arm
    c = Canvas(PAPER)
    c.cam(540, lerp(1060, 1000, ease(t / 4.8)), lerp(1.15, 1.35, ease(t / 4.8)))
    train_bg(c, 0.8)
    for i, (px, py, ph) in enumerate(PASSENGERS):
        lk = 1 if px < 540 else -1
        stickman(c, px, py, ph, face="wide", look=(lk, 0), who="other", scarf=False,
                 shirt=[(200, 220, 255), (255, 220, 200), (220, 255, 220), (240, 230, 255)][i], tilt=lk * 0.5)
    spotlight(c, 540, -100, 540, 1500, 260, 0.9)
    c.vignette(0.4)
    stage = 0 if t < 1.2 else 1 if t < 2.35 else 2 if t < 3.7 else 3
    pop = ease_back(prog(t, [0, 1.2, 2.35, 3.7][stage], [0, 1.2, 2.35, 3.7][stage] + 0.2)) if stage else 1
    def folder(cc, ch, u):
        if stage == 1:
            s = pop
            cc.rrect(ch[0] - 0.14 * u * s, ch[1] - 0.12 * u * s, ch[0] + 0.14 * u * s, ch[1] + 0.12 * u * s, 0.02 * u, fill=(70, 120, 200), outline=INK, w=0.02 * u)
            cc.text(ch[0], ch[1], "REPORT", font("Poppins-ExtraBold.ttf", 0.05 * u * cc.z), col=WHITE)
    if stage == 0:
        pose = dict(la=(-25, -10), ra=(25, 10)); face = "worried"
    elif stage == 1:
        pose = dict(la=(-40, 120), ra=(40, -120)); face = "worried"
    elif stage == 2:
        pose = dict(la=(-25, -10), ra=(30, -150)); face = "wobbly"
    else:  # whole arm wrapped absurdly around the torso, other arm over it
        pose = dict(la=(-70, 155), ra=(80, -160), ll=(-15, 10), rl=(20, -10)); face = "wobbly"
    info = stickman(c, 540, 1500, 900, pose, face=face, look=(-1 if int(t * 3) % 2 else 1, 0), stain=1.0, cover=folder, sweat=(t * 0.9) % 1)
    if stage >= 2:  # big hand blob
        ch = info["chest"]; u = info["u"]
        sc = (pop if stage == 2 else 1.0)
        if stage == 3:  # left arm wrapped all the way round the torso
            c.line([(ch[0] - 0.10 * u, ch[1] - 0.12 * u), (ch[0] - 0.16 * u, ch[1] - 0.02 * u), (ch[0] - 0.05 * u, ch[1] + 0.05 * u), (ch[0] + 0.14 * u, ch[1] + 0.02 * u), (ch[0] + 0.16 * u, ch[1] - 0.06 * u)], INK, 0.03 * u)
        px, py = ch[0] + 0.01 * u, ch[1]
        c.ellipse(px, py, 0.055 * u * sc, 0.05 * u * sc, fill=WHITE, outline=INK, w=0.02 * u)
        for k in range(4):
            fx = px - 0.04 * u * sc + k * 0.027 * u * sc
            c.line([(fx, py - 0.035 * u * sc), (fx, py - 0.085 * u * sc)], INK, 0.018 * u)
        c.line([(px + 0.05 * u * sc, py), (px + 0.09 * u * sc, py - 0.03 * u * sc)], INK, 0.018 * u)
    # counter: 1 2 3
    f = font("Poppins-ExtraBold.ttf", 60)
    for i in range(1, 4):
        if stage >= i:
            s = ease_back(prog(t, [1.2, 2.35, 3.7][i - 1], [1.2, 2.35, 3.7][i - 1] + 0.2))
            tag(c, 300 + (i - 1) * 240, 330, ["FOLDER", "HAND", "ARM?!"][i - 1], font("Poppins-ExtraBold.ttf", 44), s=s,
                bg=ORANGE if i == stage else WHITE, col=WHITE if i == stage else INK)
    return c

def S5(t):  # 14.2-19.6 meeting, idea trapped
    c = Canvas(PAPER); paper_bg(c)
    c.cam(lerp(560, 600, ease(t / 5.4)), lerp(1050, 1020, ease(t / 5.4)), lerp(1.0, 1.18, ease(prog(t, 2.2, 4.9))))
    # whiteboard + boss
    c.rrect(80, 420, 640, 820, 16, fill=WHITE, outline=INK, w=8)
    c.line([(140, 760), (260, 680), (380, 720), (560, 520)], KETCHUP, 10)
    c.text(360, 470, "IDEAS?", font("Caveat.ttf", 72), col=INK)
    stickman(c, 760, 1180, 640, dict(ra=(-150, 10), la=(-20, -10)), face="neutral", look=(-1, 0), who="boss", scarf=False,
             shirt=(230, 230, 240), blink=1.0 if 2.0 < t < 2.15 else 0)
    # table + coworkers
    c.rrect(40, 1300, 1040, 1380, 14, fill=(185, 140, 100), outline=INK, w=8)
    stickman(c, 180, 1460, 560, dict(la=(-10, 0), ra=(10, 0)), face="neutral", look=(1, -0.5), who="other", scarf=False, shirt=(255, 225, 200))
    # Zunu hunched, arm across chest
    hunch = math.sin(t * 2) * 0.1
    stickman(c, 560, 1520, 620, dict(la=(-60, 150), ra=(70, -150)), face="worried", look=(0, 1), stain=1.0, tilt=-0.4 + hunch)
    # thought bubble w/ idea in a jar
    s = ease_back(prog(t, 2.2, 2.5))
    if s > 0:
        for i, (bx, by, br) in enumerate([(610, 1000, 14), (640, 950, 22)]):
            c.circle(bx, by, br * s, fill=WHITE, outline=INK, w=5)
        jx, jy = 700, 760
        c.rrect(jx - 140 * s, jy - 170 * s, jx + 140 * s, jy + 150 * s, 40 * s, fill=(235, 245, 250), outline=INK, w=8)
        c.rrect(jx - 155 * s, jy - 205 * s, jx + 155 * s, jy - 160 * s, 12 * s, fill=(150, 150, 160), outline=INK, w=7)
        lit = prog(t, 2.75, 2.95) * (1 - prog(t, 4.8, 4.9))
        if s > 0.7:
            if lit > 0:
                def glow(l): l.circle(jx, jy - 20, 120, fill=SPOT + (140,), outline=None)
                c.overlay(glow, lit)
            c.circle(jx, jy - 20, 55, fill=mix((210, 210, 210), SPOT, lit), outline=INK, w=7)
            c.rrect(jx - 26, jy + 30, jx + 26, jy + 70, 6, fill=(150, 150, 160), outline=INK, w=6)
            # knocking: bulb bumps against the jar wall
            if 2.95 < t < 4.8:
                bump = abs(math.sin((t - 2.95) * 9)) * 18
                c.line([(jx + 120 + bump, jy - 60), (jx + 150 + bump, jy - 80)], INK, 6)
                c.line([(jx + 120 + bump, jy - 20), (jx + 160 + bump, jy - 20)], INK, 6)
    return c

def street_bg(c, warm=0.0):
    sky = mix(NIGHT, (255, 200, 150), warm)
    c.d.rectangle([0, 0, W * SS, H * SS], fill=sky + (255,))
    c.circle(860, 300, 80, fill=mix((250, 245, 220), (255, 240, 200), warm), outline=None)
    for i, (bx, bw, bh) in enumerate([(-20, 220, 700), (190, 180, 560), (360, 240, 820), (590, 200, 620), (780, 320, 760)]):
        col = mix((40, 50, 80), (200, 150, 130), warm)
        c.d.rectangle([c.P(bx, 1400 - bh)[0], c.P(bx, 1400 - bh)[1], c.P(bx + bw, 1400)[0], c.P(bx + bw, 1400)[1]], fill=col)
        for wy in range(1400 - bh + 50, 1380, 110):
            for wx in range(bx + 30, bx + bw - 40, 70):
                c.rrect(wx, wy, wx + 34, wy + 50, 4, fill=mix((255, 214, 120), (255, 235, 200), warm) if (wx + wy) % 3 else mix((60, 70, 100), (220, 170, 150), warm), outline=None)
    c.d.rectangle([0, c.P(0, 1400)[1], W * SS, H * SS], fill=mix((70, 75, 95), (200, 180, 160), warm) + (255,))

def S6(t):  # 19.6-23.4 night, asks coworker
    c = Canvas(NIGHT)
    c.cam(540, 1000, lerp(1.0, 1.1, ease(t / 3.8)))
    street_bg(c)
    def lamp(l): l.poly([(540, 560), (560, 560), (900, 1500), (180, 1500)], fill=SPOT + (60,), outline=None)
    c.line([(550, 1500), (550, 560), (600, 540)], (40, 40, 50), 14)
    c.overlay(lamp)
    walk = prog(t, 0, 0.8)
    zx = lerp(200, 380, ease(walk))
    step = math.sin(t * 14) * 20 * (1 - walk)
    stickman(c, zx, 1520, 640, dict(la=(-20, 100 if t > 1.2 else -10), ra=(60, -140), ll=(-8 + step, 4), rl=(8 - step, -4)),
             face="worried", look=(1, 0), stain=1.0, sweat=(t * 0.7) % 1 if t > 1.2 else 0)
    stickman(c, 740, 1520, 610, dict(la=(-10, 0), ra=(15, -5)), face="neutral", look=(-1, 0), who="mira", stain=0.0)
    s = ease_back(prog(t, 1.9, 2.2))
    bubble(c, 420, 760, 560, 170, "Did you see my shirt?", font("Poppins-Bold.ttf", 44), tail=(-0.3, 1), scale=s)
    return c

def S7(t):  # 23.4-26 blink, "What shirt?"
    c = Canvas(NIGHT)
    street_bg(c)
    c.cam(lerp(580, 600, ease(t / 2.6)), 1050, lerp(1.3, 1.45, ease(t / 2.6)))
    def lamp(l): l.poly([(540, 560), (560, 560), (900, 1500), (180, 1500)], fill=SPOT + (60,), outline=None)
    c.overlay(lamp)
    b1 = 0.4 < t < 0.55 or 0.7 < t < 0.83
    stickman(c, 380, 1520, 640, dict(la=(-20, 100), ra=(60, -140)), face="shock" if t > 1.45 else "worried", look=(1, 0), stain=1.0)
    stickman(c, 740, 1520, 610, dict(la=(-10, 0), ra=(-40, -90)), face="neutral", look=(-1, 0), who="mira", blink=1.0 if b1 else 0)
    s = ease_back(prog(t, 1.25, 1.45))
    bubble(c, 700, 830, 360, 140, "What shirt?", font("Poppins-Bold.ttf", 46), tail=(-0.4, 1), scale=s)
    if t > 1.45:  # "?" pops around Zunu
        q = ease_back(prog(t, 1.45, 1.7))
        c.text(330, 820, "?", font("Poppins-ExtraBold.ttf", 120 * q + 1), col=ORANGE)
    return c

def S8(t):  # 26-31.4 concept card
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, 960, lerp(1.0, 1.05, ease(t / 5.4)))
    s = ease_back(prog(t, 0.1, 0.45))
    c.text(540, 300, "THE SPOTLIGHT", font("Poppins-ExtraBold.ttf", 92 * max(s, 0.01)), col=INK)
    c.text(540, 405, "EFFECT", font("Poppins-ExtraBold.ttf", 110 * max(s, 0.01)), col=ORANGE)
    c.text(540, 500, "(a real, studied bias)", font("Caveat.ttf", 54), col=GREY) if s > 0.8 else None
    # left: how watched you FEEL — giant spotlight + many eyes
    k1 = prog(t, 2.7, 3.2)
    spotlight(c, 290, 700, 290, 1420, 210, 0.9 * k1)
    stickman(c, 290, 1420, 520, dict(la=(-60, 150), ra=(70, -150)), face="worried", look=(0, 1), stain=1.0)
    for i in range(8):
        a = math.radians(i * 45 + t * 20)
        ex, ey = 290 + math.cos(a) * 230, 1080 + math.sin(a) * 300
        if k1 > i / 8: eye(c, ex, ey, 36, 1.0, 290, 1150)
    # right: how watched you ARE — one tiny glance
    k2 = prog(t, 4.0, 4.4)
    stickman(c, 790, 1420, 520, dict(la=(-18, -8), ra=(18, 8)), face="neutral", look=(0, 0), stain=1.0)
    if k2 > 0:
        eye(c, 960, 860, 28 * ease_back(k2), 1.0 if (t % 1.6) > 0.15 else 0.0, 600, 900)
    c.line([(540, 690), (540, 1440)], (200, 195, 185), 6)
    f = font("Poppins-ExtraBold.ttf", 52)
    if k1 > 0.3: tag(c, 290, 620, "HOW IT FEELS", f, s=ease_back(prog(t, 2.9, 3.2)), bg=INK, col=WHITE)
    if k2 > 0.3: tag(c, 790, 620, "REALITY", f, s=ease_back(prog(t, 4.2, 4.5)), bg=ORANGE, col=WHITE)
    return c

CROWD = [(110, 0.9, KETCHUP, "hat"), (300, 1.0, (120, 200, 120), "hand"), (480, 0.95, COFFEE, "book"),
         (660, 1.05, (230, 180, 40), "hand"), (850, 0.92, (180, 120, 220), "hat"), (1010, 1.0, KETCHUP, "hand")]

def S9(t):  # 31.4-36.4 look closer: everyone hides something
    c = Canvas(NIGHT)
    k_pull = 0.0
    street_bg(c, warm=0.0)
    # phase A (0-2.5): close on Mira, scarf slips -> ketchup stain
    zA = 1.7; zB = 0.95
    c.cam(lerp(740, 850, ease(prog(t, 2.3, 2.9))), 1080, lerp(1.35, zA, ease(prog(t, 0, 0.8))) - 0.25 * ease(prog(t, 2.3, 2.9)))
    slip = ease_out(prog(t, 1.45, 1.85))
    def scarf_cover(cc, ch, u):  # teal scarf held over stain, then slips
        oy = slip * 0.12 * u
        cc.rrect(ch[0] - 0.09 * u, ch[1] - 0.07 * u + oy, ch[0] + 0.09 * u, ch[1] + 0.06 * u + oy, 0.03 * u, fill=TEAL, outline=None)
    if t > 3.45:
        c.cam(560, 1000, lerp(1.25, 0.95, ease_out(prog(t, 3.45, 3.95))))
        return S9_crowd(c, t)
    stickman(c, 380, 1520, 640, dict(la=(-20, 100), ra=(60, -140)), face="worried" if t < 3.2 else "wide", look=(1, 0), stain=1.0)
    stickman(c, 740, 1520, 610, dict(la=(-10, 0), ra=(-40, -100 + 40 * slip)), face="worried" if slip > 0.5 else "neutral",
             look=(-1, 0) if slip < 0.5 else (0, 1), who="mira", stain=1.0, stain_col=KETCHUP, cover=scarf_cover, sweat=slip * ((t * 0.8) % 1))
    # phase B (2.5-3.2): passerby with cap hiding a coffee-splash too
    pb = ease_out(prog(t, 2.3, 2.8))
    if pb > 0:
        gx = lerp(1250, 960, pb)
        stickman(c, gx, 1540, 640, dict(la=(-60, 150), ra=(-150, 10)), face="worried", look=(-1, 0), who="guy", scarf=False,
                 shirt=(220, 235, 255), stain=1.0, stain_col=(120, 200, 120))
        if pb > 0.9: c.text(gx, 760, "!", font("Poppins-ExtraBold.ttf", 110), col=ORANGE)
    return c

def S9_crowd(c, t):
    # phase C: whole crowd, each under a personal spotlight
    if True:
        a = prog(t, 3.5, 3.65)
        for i, (cx_, hs, col, kind) in enumerate(CROWD):
            spotlight(c, cx_, 300, cx_, 1450, 95, 0.75 * a)
        for i, (cx_, hs, col, kind) in enumerate(CROWD):
            pose = dict(la=(-60, 150), ra=(70, -150)) if kind == "hand" else dict(la=(-150, 30), ra=(150, -30)) if kind == "hat" else dict(la=(-40, 120), ra=(40, -120))
            stickman(c, cx_, 1450, 420 * hs, pose, face="worried", look=((-1) ** i, 0), who="other", scarf=False,
                     shirt=mix((240, 240, 250), col, 0.15), stain=0.9, stain_col=col)
    return c

def S10(t):  # 36.4-42 lights fade, Zunu lowers arm, smiles. end card + loop seed
    warm = ease(prog(t, 0.5, 3.0))
    c = Canvas(NIGHT)
    street_bg(c, warm=warm)
    c.cam(560, lerp(1050, 1120, ease(t / 4.6)), lerp(0.95, 1.05, ease(t / 4.6)))
    for i, (cx_, hs, col, kind) in enumerate(CROWD):
        fade = 1 - prog(t, 0.3 + i * 0.25, 0.6 + i * 0.25)
        spotlight(c, cx_, 300, cx_, 1450, 95, 0.75 * fade)
    for i, (cx_, hs, col, kind) in enumerate(CROWD):
        relax = prog(t, 0.6 + i * 0.25, 1.0 + i * 0.25)
        cover_pose = dict(la=(-60, 150), ra=(70, -150)) if kind == "hand" else dict(la=(-150, 30), ra=(150, -30)) if kind == "hat" else dict(la=(-40, 120), ra=(40, -120))
        pose = {k: (lerp(cover_pose[k][0], DEFAULT_POSE[k][0], relax), lerp(cover_pose[k][1], DEFAULT_POSE[k][1], relax)) for k in ("la", "ra")}
        stickman(c, cx_, 1450, 420 * hs, pose, face="smile" if relax > 0.6 else "worried", look=(0, 0), who="other", scarf=False,
                 shirt=mix((240, 240, 250), col, 0.15), stain=0.9, stain_col=col)
    # Zunu front & centre, arm lowers to reveal stain, smiles
    rel = ease(prog(t, 1.8, 2.6))
    pose = dict(la=(lerp(-60, -18, rel), lerp(150, -8, rel)), ra=(lerp(70, 18, rel), lerp(-150, 8, rel)))
    stickman(c, 560, 1880, 820, pose, face="smile" if rel > 0.7 else "worried", look=(0, 0), stain=1.0)
    # end card text (after narration, 4.6s+)
    e = ease_back(prog(t, 4.3, 4.65))
    if e > 0:
        def band(l): l.rrect(60, 300, 1020, 640, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 420, "ZunuTales", font("Poppins-ExtraBold.ttf", 104 * max(e, 0.01)), col=INK)
        c.text(540, 545, "tiny stories, big truths", font("Caveat.ttf", 64), col=ORANGE)
    return c

SCENES = {"S1": S1, "S2": S2, "S3": S3, "S4": S4, "S5": S5, "S6": S6, "S7": S7, "S8": S8, "S9": S9, "S10": S10}

# ---------------------------------------------------------------- captions
CAP_F = None
def captions(img, t):
    global CAP_F
    if CAP_F is None:
        CAP_F = ImageFont.truetype(os.path.join(FONT_DIR, "Poppins-ExtraBold.ttf"), 74)
    for ln in TL["lines"]:
        if ln["start"] <= t < ln["end"]:
            n = len(ln["chunks"])
            # weight chunk duration by word count
            words = [len(ch.replace("|", " ").split()) for ch in ln["chunks"]]
            tot = sum(words); acc = ln["start"]; span = ln.get("vo_end", ln["end"]) - ln["start"]
            for ch, wc in zip(ln["chunks"], words):
                d = span * wc / tot
                last = ch is ln["chunks"][-1]
                if acc <= t < (ln["end"] if last else acc + d):
                    draw_caption(img, ch, t - acc)
                    return
                acc += d

def draw_caption(img, chunk, dt):
    d = ImageDraw.Draw(img)
    s = 0.86 + 0.14 * ease_back(clamp(dt / 0.14))
    f = CAP_F if s >= 0.999 else ImageFont.truetype(os.path.join(FONT_DIR, "Poppins-ExtraBold.ttf"), int(74 * s))
    tokens = chunk.replace("|", " ").split()
    # emphasis = ALL CAPS tokens (letters only check)
    def emph(tok):
        letters = [ch for ch in tok if ch.isalpha()]
        return len(letters) >= 1 and all(ch.isupper() for ch in letters) and not (len(letters) == 1 and tok in ("A", "I"))
    space = f.getlength(" ")
    widths = [f.getlength(tok) for tok in tokens]
    # wrap to max 900px
    lines, cur, cw = [], [], 0
    for tok, wdt in zip(tokens, widths):
        if cur and cw + space + wdt > 900:
            lines.append(cur); cur, cw = [], 0
        cur.append((tok, wdt)); cw += wdt + (space if len(cur) > 1 else 0)
    lines.append(cur)
    y0 = 1500 - (len(lines) - 1) * 48
    for li, ln in enumerate(lines):
        total = sum(wd for _, wd in ln) + space * (len(ln) - 1)
        x = (W - total) / 2
        for tok, wdt in ln:
            col = ORANGE if emph(tok) else WHITE
            d.text((x, y0 + li * 96), tok, font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=INK)
            x += wdt + space

# ---------------------------------------------------------------- frame
def frame(i):
    t = i / FPS
    sc = TL["scenes"][-1]
    for s in TL["scenes"]:
        if s["start"] <= t < s["end"]:
            sc = s; break
    c = SCENES[sc["id"]](t - sc["start"])
    img = c.final()
    # quick flash-free cut punch: 2-frame scale-in on scene starts
    captions(img, t)
    # tiny brand bug top-left (inside safe area)
    return img

def write_frames(lo, hi, path):
    os.makedirs(path, exist_ok=True)
    with Pool(4) as pool:
        for i, im in zip(range(lo, hi), pool.imap(frame, range(lo, hi), chunksize=4)):
            im.save(os.path.join(path, f"f{i:05d}.png"), compress_level=1)

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        t = float(sys.argv[2]); frame(int(round(t * FPS))).save(sys.argv[3])
    elif mode == "video":
        out = sys.argv[2]
        n = int(DUR * FPS)
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for k, im in enumerate(pool.imap(frame, range(n), chunksize=6)):
                p.stdin.write(im.tobytes())
                if k % 150 == 0: print(f"frame {k}/{n}", flush=True)
        p.stdin.close(); p.wait()
        print("done", out)
