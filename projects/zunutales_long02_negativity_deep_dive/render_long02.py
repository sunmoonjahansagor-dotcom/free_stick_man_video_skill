#!/usr/bin/env python3
"""ZunuTales Brain Bugs — long-form deep dive #2: Negativity Bias (16:9, 1920x1080).
  python3 render_long02.py still 12.0 out.png
  python3 render_long02.py video build/silent.mp4
"""
import json, math, os, sys, subprocess
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "zunutales_ep01_stain_nobody_saw")):
    sys.path.insert(0, p)
import render as R
from render import (Canvas, stickman, clamp, lerp, ease, ease_out, ease_back, prog, mix, spotlight, tag, bubble,
                    paper_bg, font, INK, PAPER, ORANGE, TEAL, WHITE, GREY, KETCHUP, SPOT, NIGHT, SS)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
W, H = TL["format"]["width"], TL["format"]["height"]
R.W, R.H = W, H                 # the shared rig reads these module globals at draw time
FPS = TL["format"]["fps"]; DUR = TL["format"]["duration"]
L = {l["id"]: l for l in TL["lines"]}
CH = {c["id"]: c for c in TL["chapters"]}
END = TL["end_screen"]

def T(lid, k=0):
    """start time of caption chunk k of line lid (k may be negative / beyond: clamps)"""
    ct = L[lid]["chunk_t"]
    if k < 0: k += len(ct)
    return ct[max(0, min(k, len(ct) - 1))]

SKY = (196, 226, 245); GREEN = (60, 180, 110); REDHAT = (220, 50, 50); BLUEJ = (70, 120, 210)
NAVY = (24, 30, 48); ICE = (170, 220, 245)
F = lambda n, s: font(n, s)
XB, BD, CV = "Poppins-ExtraBold.ttf", "Poppins-Bold.ttf", "Caveat.ttf"


def think(c, x, y, s, txt="", fnt=None, col=WHITE):
    if s <= 0.01: return
    c.circle(x - 30 * s, y + 70 * s, 9 * s, fill=col, outline=INK, w=4)
    c.circle(x - 14 * s, y + 52 * s, 13 * s, fill=col, outline=INK, w=4)
    tw = (fnt.getlength(txt) / SS / c.z + 40) if (txt and fnt) else 80
    c.rrect(x - tw / 2 * s, y - 36 * s, x + tw / 2 * s, y + 36 * s, 30 * s, fill=col, outline=INK, w=5)
    if s > 0.7 and txt: c.text(x, y + 2, txt, fnt, col=INK)

def check(c, x, y, s, col=GREEN):
    c.line([(x - 0.5 * s, y), (x - 0.1 * s, y + 0.4 * s), (x + 0.6 * s, y - 0.5 * s)], col, 0.22 * s)

def cross(c, x, y, s, k=1.0, col=KETCHUP):
    k1 = min(1, k * 2); k2 = max(0, k * 2 - 1)
    c.line([(x - s, y - s), (x - s + 2 * s * k1, y - s + 2 * s * k1)], col, s * 0.22)
    if k2 > 0: c.line([(x + s, y - s), (x + s - 2 * s * k2, y - s + 2 * s * k2)], col, s * 0.22)

def stamp(c, x, y, txt, s, col=KETCHUP, size=90, rot=-8):
    if s <= 0: return
    f = F(XB, max(1, size * s))
    tw = f.getlength(txt) / SS
    c.rrect(x - tw / 2 - 30, y - size * 0.75 * s, x + tw / 2 + 30, y + size * 0.75 * s, 14, fill=None, outline=col, w=10 * s)
    c.text(x, y, txt, f, col=col)

def paper(c, cam=(960, 540, 1.0)):
    paper_bg(c); c.cam(*cam)

def heading(c, txt, sub=None, s=1.0, y=150, col=INK):
    if s <= 0: return
    c.text(960, y, txt, F(XB, max(1, 76 * s)), col=col)
    if sub and s > 0.8: c.text(960, y + 75, sub, F(CV, 50), col=GREY)

def source(c, txt):
    c.text(1890, 36, txt, F(BD, 22), col=(140, 140, 150), anchor="rm", world=False)

def bars(c, items, x0=1080, y0=330, w=640, h=90, gap=150, tag_col=INK):
    """items: (label, pct, k, color). k = grow progress 0..1"""
    for i, (lab, pct, k, col) in enumerate(items):
        y = y0 + i * gap
        c.text(x0, y - 40, lab, F(BD, 38), col=tag_col, anchor="lm")
        c.rrect(x0, y, x0 + w, y + h, 18, fill=(235, 232, 225), outline=INK, w=5)
        if k > 0:
            c.rrect(x0, y, x0 + max(36, w * pct / 100 * ease_out(k)), y + h, 18, fill=col, outline=INK, w=5)
            c.text(x0 + w + 30, y + h / 2, f"~{int(round(pct * ease_out(k)))}%", F(XB, 56), col=col, anchor="lm")

def zunu(c, x, y, h, pose=None, face="smile", look=(0, 0), **kw):
    return stickman(c, x, y, h, pose, face=face, look=look, **kw)

def bug_icon(c, x, y, s):
    c.ellipse(x, y, 60 * s, 44 * s, fill=ORANGE, outline=INK, w=6)
    c.circle(x + 62 * s, y - 6 * s, 26 * s, fill=INK, outline=None)
    c.line([(x, y - 44 * s), (x, y + 44 * s)], INK, 5)
    for k in (-1, 0, 1):
        c.line([(x + k * 30 * s, y + 38 * s), (x + k * 40 * s, y + 70 * s)], INK, 6)
        c.line([(x + k * 30 * s, y - 38 * s), (x + k * 40 * s, y - 70 * s)], INK, 6)
    for k in (-1, 1):
        c.line([(x + 78 * s, y - 20 * s), (x + 100 * s, y - 48 * s + k * 8 * s)], INK, 5)
    c.circle(x - 22 * s, y - 14 * s, 9 * s, fill=INK, outline=None); c.circle(x + 20 * s, y + 14 * s, 9 * s, fill=INK, outline=None)



# ---------------------------------------------------------------- props (from Ep.4, scaled for 16:9)
import random
ROCK = (128, 124, 120); PINK = (255, 110, 140); DIM = (90, 96, 120)

def heart(c, x, y, s, col=PINK):
    if s <= 0.01: return
    c.circle(x - 0.25 * s, y - 0.1 * s, 0.28 * s, fill=col, outline=None)
    c.circle(x + 0.25 * s, y - 0.1 * s, 0.28 * s, fill=col, outline=None)
    c.poly([(x - 0.52 * s, y - 0.02 * s), (x + 0.52 * s, y - 0.02 * s), (x, y + 0.55 * s)], fill=col, outline=None)

def feather(c, x, y, s, ang=0.0, col=WHITE):
    if s <= 0.01: return
    a = math.radians(ang)
    def r(px, py): return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    pts = [r(math.sin(math.pi * i / 16) * 0.22 * s, -0.5 * s + i / 16 * s) for i in range(17)]
    pts += [r(-math.sin(math.pi * i / 16) * 0.22 * s, 0.5 * s - i / 16 * s) for i in range(17)]
    c.poly(pts, fill=col, outline=INK, w=max(2, 0.04 * s))
    c.line([r(0, -0.45 * s), r(0, 0.7 * s)], INK, max(2, 0.04 * s))

def rock(c, x, y, s, label=None, lf=None):
    if s <= 0.01: return
    pts = [(-0.5, 0.05), (-0.42, -0.3), (-0.1, -0.48), (0.3, -0.42), (0.52, -0.1), (0.45, 0.28), (0.05, 0.42), (-0.35, 0.35)]
    c.poly([(x + px * s, y + py * s) for px, py in pts], fill=ROCK, outline=INK, w=max(3, 0.05 * s))
    c.line([(x - 0.2 * s, y - 0.3 * s), (x + 0.1 * s, y - 0.33 * s)], (175, 170, 165), max(2, 0.05 * s))
    c.line([(x + 0.1 * s, y + 0.05 * s), (x + 0.25 * s, y + 0.2 * s)], (95, 92, 90), max(2, 0.035 * s))
    if label: c.text(x, y + 0.02 * s, label, lf or F(XB, max(1, 0.18 * s)), col=WHITE)

def pill(c, x, y, txt, f, bg=WHITE, col=INK, s=1.0):
    if s <= 0.01: return
    tw = f.getlength(txt) / SS / c.z
    c.rrect(x - (tw / 2 + 26) * s, y - 34 * s, x + (tw / 2 + 26) * s, y + 34 * s, 30 * s, fill=bg, outline=INK, w=5)
    if s > 0.7: c.text(x, y + 2, txt, f, col=col)

def phone(c, x, y, w, h, scr=WHITE):
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 44, fill=(40, 44, 60), outline=INK, w=8)
    c.rrect(x - w / 2 + 20, y - h / 2 + 54, x + w / 2 - 20, y + h / 2 - 34, 18, fill=scr, outline=None)
    c.rrect(x - 44, y - h / 2 + 20, x + 44, y - h / 2 + 34, 7, fill=(20, 20, 26), outline=None)

def counter(c, x, y, n, s=1.0, col=PINK):
    if s <= 0.01: return
    c.rrect(x - 150 * s, y - 56 * s, x + 150 * s, y + 56 * s, 40 * s, fill=col, outline=INK, w=6)
    heart(c, x - 80 * s, y - 2, 64 * s, col=WHITE)
    if s > 0.7: c.text(x + 30, y + 2, str(n), F(XB, 70), col=WHITE)

def scale(c, x, y, tip, t=0.0, left=None, right=None, arm=300, ltxt=None, rtxt=None):
    """balance beam pivot at (x,y); tip>0 = right side down. left/right: fn(c, px, py) drawing the load in the pan"""
    a = math.radians(16 * tip + math.sin(t * 3) * 1.2 * (1 - abs(tip)))
    c.poly([(x - 36, y + 300), (x + 36, y + 300), (x + 11, y), (x - 11, y)], fill=(160, 120, 80), outline=INK, w=6)
    c.rrect(x - 150, y + 290, x + 150, y + 326, 12, fill=(160, 120, 80), outline=INK, w=6)
    lx, ly = x - math.cos(a) * arm, y - math.sin(a) * arm
    rx, ry = x + math.cos(a) * arm, y + math.sin(a) * arm
    c.line([(lx, ly), (rx, ry)], INK, 13); c.circle(x, y, 20, fill=ORANGE, outline=INK, w=6)
    for (px, py), fn, lab in (((lx, ly), left, ltxt), ((rx, ry), right, rtxt)):
        c.line([(px, py), (px - 100, py + 160)], INK, 5); c.line([(px, py), (px + 100, py + 160)], INK, 5)
        c.d.chord([*c.P(px - 125, py + 105), *c.P(px + 125, py + 215)], 0, 180, fill=(230, 200, 120) + (255,))
        c.arc(px, py + 160, 125, 0, 180, INK, 6)
        if fn: fn(c, px, py + 150)
        if lab: c.text(px, py - 50, lab[0], F(XB, 38), col=lab[1])

def feathers_in(n=9, s=80):
    def f(c, px, py):
        for k in range(n): feather(c, px - 80 + (k % 5) * 40, py - (k // 5) * 36, s, ang=-60 + k * 14)
    return f

def rock_in(s=130, label=None):
    def f(c, px, py): rock(c, px, py - s * 0.25, s, label)
    return f

def brain(c, x, y, s, col=(250, 190, 200), glow=0.0):
    c.ellipse(x, y, 1.0 * s, 0.72 * s, fill=col, outline=INK, w=max(4, 0.05 * s))
    c.line([(x, y - 0.7 * s), (x - 0.06 * s, y - 0.2 * s), (x + 0.04 * s, y + 0.3 * s), (x, y + 0.7 * s)], INK, max(3, 0.04 * s))
    for sx in (-1, 1):
        for k in range(3):
            cx = x + sx * (0.35 + 0.2 * (k % 2)) * s; cy = y + (-0.35 + k * 0.33) * s
            c.arc(cx, cy, 0.18 * s, 200 if sx < 0 else -20, 340 if sx < 0 else 120, INK, max(3, 0.035 * s))
    if glow > 0:
        for i in range(10):
            a = math.radians(i * 36)
            c.line([(x + math.cos(a) * 1.15 * s, y + math.sin(a) * 0.9 * s), (x + math.cos(a) * (1.15 + 0.25 * glow) * s, y + math.sin(a) * (0.9 + 0.25 * glow) * s)], ORANGE, 8)

def cherry(c, x, y, s):
    c.line([(x, y), (x + 0.3 * s, y - 0.9 * s)], (90, 140, 60), max(2, 0.1 * s))
    c.circle(x, y, 0.42 * s, fill=(210, 30, 50), outline=INK, w=max(2, 0.08 * s))
    c.circle(x - 0.14 * s, y - 0.14 * s, 0.1 * s, fill=(255, 140, 150), outline=None)

def roach(c, x, y, s, ang=0.0):
    for k in (-1, 0, 1):
        for sd in (-1, 1):
            c.line([(x + k * 0.3 * s, y), (x + k * 0.4 * s, y + sd * 0.55 * s)], INK, max(2, 0.07 * s))
    c.ellipse(x, y, 0.7 * s, 0.38 * s, fill=(110, 60, 30), outline=INK, w=max(2, 0.07 * s))
    c.circle(x + 0.72 * s, y, 0.2 * s, fill=(80, 40, 20), outline=INK, w=max(2, 0.06 * s))
    c.line([(x + 0.85 * s, y - 0.1 * s), (x + 1.4 * s, y - 0.5 * s)], INK, max(2, 0.04 * s))
    c.line([(x + 0.85 * s, y + 0.1 * s), (x + 1.4 * s, y + 0.4 * s)], INK, max(2, 0.04 * s))

def bowl(c, x, y, s, fill_fn=None, grey=0.0):
    if fill_fn: fill_fn()
    c.d.chord([*c.P(x - 1.0 * s, y - 0.6 * s), *c.P(x + 1.0 * s, y + 0.6 * s)], 0, 180, fill=mix((120, 190, 230), (130, 130, 120), grey) + (255,))
    c.arc(x, y, 1.0 * s, 0, 180, INK, max(4, 0.05 * s))
    c.line([(x - 1.05 * s, y), (x + 1.05 * s, y)], INK, max(4, 0.05 * s))

def snake(c, x, y, s, k):
    pts = [(x - s + i * s / 10, y + math.sin(i * 0.9 + k * 6) * 0.12 * s) for i in range(21)]
    c.line(pts, (80, 160, 70), 0.09 * s)
    hx, hy = pts[-1]
    c.ellipse(hx + 0.05 * s, hy, 0.12 * s, 0.08 * s, fill=(80, 160, 70), outline=INK, w=4)
    c.circle(hx + 0.08 * s, hy - 0.03 * s, 0.02 * s, fill=INK, outline=None)
    c.line([(hx + 0.17 * s, hy), (hx + 0.25 * s, hy - 0.02 * s), (hx + 0.28 * s, hy + 0.02 * s)], KETCHUP, 4)

def bush(c, x, y, s, berries=True):
    for dx, dy, r in ((-0.5, 0, 0.5), (0.5, 0, 0.5), (0, -0.35, 0.6)):
        c.circle(x + dx * s, y + dy * s, r * s, fill=(90, 170, 90), outline=INK, w=5)
    if berries:
        for dx, dy in ((-0.5, -0.1), (0.2, -0.5), (0.55, 0.1), (-0.15, 0.15), (0.0, -0.2)):
            c.circle(x + dx * s, y + dy * s, 0.09 * s, fill=(120, 60, 200), outline=INK, w=3)

def ground(c, y=930, col=(225, 215, 190)):
    c.rrect(-400, y, 2400, 1400, 0, fill=col, outline=None); c.line([(-400, y), (2400, y)], INK, 6)

def hair_caveman(c, info):
    hx, hy = info["head"]; hr = info["hr"]
    c.d.chord([*c.P(hx - hr * 1.1, hy - hr * 1.2), *c.P(hx + hr * 1.1, hy + hr * 0.3)], 180, 360, fill=(110, 70, 40, 255))

def zunu(c, x, y, h, pose=None, face="smile", look=(0, 0), **kw):
    return stickman(c, x, y, h, pose, face=face, look=look, **kw)

def paper_title(c, x, y, s, lines_, year, journal, col=INK):
    c.rrect(x - 300 * s, y - 380 * s, x + 300 * s, y + 380 * s, 10, fill=(250, 248, 240), outline=INK, w=7)
    c.text(x, y - 320 * s, journal, F(BD, max(1, 26 * s)), col=GREY)
    c.line([(x - 260 * s, y - 290 * s), (x + 260 * s, y - 290 * s)], INK, 4)
    for i, (txt, cl) in enumerate(lines_):
        c.text(x, y - 200 * s + i * 90 * s, txt, F(XB, max(1, 64 * s)), col=cl)
    c.text(x, y - 200 * s + len(lines_) * 90 * s, year, F(BD, max(1, 30 * s)), col=GREY)
    for r in range(5):
        yy = y + 60 * s + r * 50 * s
        c.line([(x - 250 * s, yy), (x + (250 - (r % 3) * 60) * s, yy)], (200, 196, 186), 10 * s)

def chalk_eq(c, x, y, s=1.0, col=INK):
    c.text(x, y - 80 * s, "dx/dt = a(y − x)", F(BD, max(1, 40 * s)), col=col)
    c.text(x, y, "dy/dt = x(r − z) − y", F(BD, max(1, 40 * s)), col=col)
    c.text(x, y + 80 * s, "P / N = 2.9013", F(XB, max(1, 52 * s)), col=ORANGE)

# ---------------------------------------------------------------- INTRO
KIND = ["love this!", "so good", "made my day", "subscribed!", "this helped", "more please", "underrated"]
RND = random.Random(7)
HEARTS = [(RND.uniform(1150, 1800), RND.uniform(0, 1), RND.uniform(0.6, 1.2)) for _ in range(36)]

def sc_open(t):
    c = Canvas(PAPER); paper(c)
    hit = T("O1", 2) + 0.35
    shake = math.sin(t * 60) * 10 * (1 - prog(t, hit, hit + 0.4)) if t > hit else 0
    c.cam(960 + shake, 540, 1.0)
    phone(c, 760, 470, 500, 820)
    c.rrect(560, 150, 960, 330, 14, fill=(255, 214, 160), outline=INK, w=5)
    c.poly([(735, 205), (735, 275), (795, 240)], fill=WHITE, outline=INK, w=5)
    k = prog(t, 0.3, T("O1", 1) + 1.2)
    for i in range(5):
        s = ease_back(prog(t, 0.5 + i * 0.35, 0.8 + i * 0.35))
        pill(c, 700 + (i % 2) * 90, 390 + i * 74, KIND[i], F(BD, 30), s=s)
    for i, (hx, ph, sp) in enumerate(HEARTS[:int(36 * k)]):
        yy = 960 - ((t * 240 * sp + ph * 800) % 800)
        heart(c, hx, yy, 46 * sp, col=mix(PINK, (255, 170, 190), ph))
    counter(c, 1450, 150, max(1, int(99 * ease_out(k))), s=ease_back(prog(t, 0.5, 0.8)))
    if t > T("O1", 2):
        cr = prog(t, T("O1", 2), T("O1", 2) + 0.35)
        pill(c, 760, lerp(80, 770, ease_out(cr)), "cringe.", F(XB, 44), bg=(255, 220, 220), col=KETCHUP)
    if t > hit - 0.25:
        rock(c, 1430, lerp(-200, 560, ease_out(prog(t, hit - 0.25, hit))), 300, "cringe.", F(XB, 52))
    zunu(c, 300, 930, 420, dict(ra=(-140, 10)) if t < hit else None, face="shock" if t > hit else "smile", look=(1, -0.4))
    return c

def sc_night(t):
    c = Canvas(NAVY); c.cam(960, 540, lerp(1.0, 1.05, ease(prog(t, L["O2"]["start"], L["O2"]["end"]))))
    c.circle(1650, 170, 60, fill=(250, 245, 215), outline=None); c.circle(1676, 152, 56, fill=NAVY, outline=None)
    c.rrect(260, 720, 1500, 900, 30, fill=(70, 90, 140), outline=INK, w=8)
    c.rrect(240, 620, 480, 760, 40, fill=WHITE, outline=INK, w=8)
    c.circle(380, 640, 80, fill=WHITE, outline=INK, w=8)
    R.eye(c, 355, 630, 22, 1.0, 700, 300); R.eye(c, 410, 630, 22, 1.0, 700, 300)
    c.arc(382, 690, 22, 210, 330, INK, 6)
    c.rrect(420, 690, 1500, 780, 40, fill=(90, 120, 180), outline=INK, w=8)
    s = ease_back(prog(t, L["O2"]["start"] + 0.2, L["O2"]["start"] + 0.6))
    if s > 0:
        c.circle(520, 540, 16 * s, fill=WHITE, outline=INK, w=4); c.circle(580, 480, 26 * s, fill=WHITE, outline=INK, w=4)
        c.ellipse(860, 330, 250 * s, 180 * s, fill=WHITE, outline=INK, w=7)
        if s > 0.6: rock(c, 860, 330, 240, "cringe.", F(XB, 44))
    tag(c, 1460, 520, "3 DAYS LATER", F(XB, 50), s=ease_back(prog(t, L["O2"]["start"], L["O2"]["start"] + 0.3)), bg=KETCHUP, col=WHITE)
    for i in range(6): heart(c, 1260 + i * 42, 640, 28, col=DIM)
    c.text(1365, 690, "the other 99", F(CV, 40), col=(140, 140, 170))
    return c

def sc_notweak(t):
    c = Canvas(PAPER); paper(c)
    zunu(c, 960, 930, 520, dict(la=(-30, 10), ra=(30, -10)), face="worried" if t < T("O3", 1) else "smile", look=(0, -0.3))
    for k, (txt, x) in enumerate((("NOT WEAK", 520), ("NOT BROKEN", 1400))):
        s = ease_back(prog(t, T("O3", 1 + k), T("O3", 1 + k) + 0.3))
        if s > 0:
            tag(c, x, 380, txt, F(XB, 58), s=s, bg=WHITE, col=INK)
            check(c, x, 520, 70 * s)
    return c

def sc_title(t):
    c = Canvas(PAPER); paper(c, (960, 540, lerp(1.0, 1.04, ease(prog(t, L["O4"]["start"], L["O4"]["end"])))))
    b = ease_back(prog(t, T("O4", 0), T("O4", 0) + 0.4))
    if b > 0: brain(c, 420, 470, 220 * b, glow=prog(t, T("O4", 1), T("O4", 1) + 0.5))
    tag(c, 420, 790, "AN OLD PROGRAM", F(XB, 44), s=ease_back(prog(t, T("O4", 1), T("O4", 1) + 0.3)), bg=WHITE, col=INK)
    s = ease_back(prog(t, T("O4", 2), T("O4", 2) + 0.35))
    if s > 0:
        c.text(1220, 420, "NEGATIVITY", F(XB, max(1, 120 * s)), col=INK)
        c.text(1220, 570, "BIAS", F(XB, max(1, 170 * s)), col=ORANGE)
    return c

def sc_map(t):
    c = Canvas(PAPER); paper(c)
    heading(c, "IN THIS VIDEO", y=140)
    items = [("WHAT IT IS", lambda x, y: rock(c, x, y, 150)), ("WHY WE HAVE IT", lambda x, y: brain(c, x, y, 90)),
             ("THE INTERNET", lambda x, y: phone(c, x, y, 120, 200)),
             ("A NUMBER THAT WAS WRONG", lambda x, y: c.text(x, y, "2.9013", F(XB, 64), col=KETCHUP))]
    for i, (lab, fn) in enumerate(items):
        x = 300 + i * 440
        s = ease_back(prog(t, T("O5", [1, 2, 3, 5][i]), T("O5", [1, 2, 3, 5][i]) + 0.35))
        if s <= 0: continue
        c.circle(x, 450, 150 * s, fill=WHITE, outline=INK, w=6)
        if s > 0.8: fn(x, 450)
        c.text(x, 670, lab, F(XB, 34 if i < 3 else 28), col=INK)
        c.text(x, 740, str(i + 1), F(XB, 40), col=ORANGE)
    if t > T("O5", 6): cross(c, 1620, 450, 110, prog(t, T("O5", 6), T("O5", 6) + 0.5))
    return c

def sc_logo(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["O6"]["start"], L["O6"]["start"] + 0.4))
    bug_icon(c, 960, 260, max(0.01, s) * 1.4)
    c.text(960, 460, "ZUNU'S", F(XB, max(1, 80 * s)), col=INK)
    c.text(960, 580, "BRAIN BUGS", F(XB, max(1, 130 * s)), col=ORANGE)
    k = ease_back(prog(t, T("O6", 1), T("O6", 1) + 0.4))
    if k > 0: tag(c, 960, 760, "LET'S WEIGH THE ROCK", F(XB, 52), s=k, bg=INK, col=WHITE)
    wave = math.sin(t * 8) * 25
    zunu(c, 1600, 930, 400, dict(ra=(-150 + wave, 20)), face="smile", look=(-1, -0.2))
    rock(c, 330, 860, 160 * k)
    return c

def sc_chapter(ch, n):
    def f(t):
        c = Canvas(NAVY); c.cam(960, 540, 1.0)
        st = CH[ch]["start"]; s = ease_back(prog(t, st + 0.1, st + 0.45))
        c.text(960, 400, f"CHAPTER {n}", F(BD, 44), col=(150, 160, 190))
        c.text(960, 520, CH[ch]["title"].upper(), F(XB, max(1, 80 * s)), col=WHITE)
        for i in range(6):
            c.circle(960 + (i - 2.5) * 50, 660, 12, fill=ORANGE if i < n else (70, 80, 110), outline=None)
        bug_icon(c, 960, 840, 0.6)
        return c
    return f


# ---------------------------------------------------------------- CHAPTER 1: BAD IS STRONGER THAN GOOD
def scientist(c, x, y, h, look=(0, 0), face="neutral", pose=None, name=None, shirt=WHITE, glasses=True):
    info = stickman(c, x, y, h, pose, face=face, look=look, who="other", scarf=False, shirt=shirt)
    if glasses:
        hx, hy = info["head"]; hr = info["hr"]
        for sx in (-1, 1): c.circle(hx + sx * hr * 0.38, hy - hr * 0.05, hr * 0.3, fill=None, outline=INK, w=4)
    if name: c.text(x, y + 40, name, F(BD, 30), col=GREY)
    return info

def sc_A1(t):
    c = Canvas(PAPER); paper(c)
    scientist(c, 420, 900, 480, look=(1, 0), name="Roy Baumeister & team", pose=dict(ra=(70, -20)))
    n = int(clamp(prog(t, T("A1", 1), T("A1", 2) + 1.5), 0, 1) * 14)
    for i in range(n):
        c.rrect(760 + (i % 2) * 8, 860 - i * 34, 1080 + (i % 2) * 8, 890 - i * 34, 4, fill=[(250, 248, 240), (235, 240, 250)][i % 2], outline=INK, w=4)
    tag(c, 920, 330 - (0 if n < 12 else 0), "DECADES OF RESEARCH", F(XB, 44), s=ease_back(prog(t, T("A1", 2), T("A1", 2) + 0.3)), bg=WHITE, col=INK)
    for k, lab in enumerate(("RELATIONSHIPS", "FEEDBACK", "EVERYDAY MOODS")):
        s = ease_back(prog(t, T("A1", 3 + k), T("A1", 3 + k) + 0.3))
        if s > 0: tag(c, 1530, 420 + k * 150, lab, F(XB, 42), s=s, bg=[TEAL, ORANGE, PINK][k], col=WHITE)
    source(c, "Baumeister, Bratslavsky, Finkenauer & Vohs (2001)")
    return c

def sc_A2(t):
    c = Canvas(PAPER); paper(c, (960, 540, lerp(1.0, 1.05, ease(prog(t, L["A2"]["start"], L["A2"]["end"])))))
    s = ease_back(prog(t, T("A2", 1) - 0.1, T("A2", 1) + 0.3))
    paper_title(c, 960, 520, 0.95, [("BAD IS", INK), ("STRONGER", KETCHUP), ("THAN GOOD", INK)] if s > 0.5 else [], "2001",
                "REVIEW OF GENERAL PSYCHOLOGY")
    zunu(c, 1550, 930, 380, dict(la=(-20, 100)), face="wide" if s > 0.5 else "neutral", look=(-1, -0.3))
    source(c, "Review of General Psychology, 5(4), 323–370")
    return c

def sc_A3(t):
    c = Canvas(PAPER); paper(c)
    tip = ease_back(prog(t, T("A3", 1), T("A3", 1) + 0.7))
    def good(c, px, py): c.circle(px, py - 50, 55, fill=GREEN, outline=INK, w=6); c.text(px, py - 50, "+1", F(XB, 40), col=WHITE)
    def bad(c, px, py): c.circle(px, py - 50, 55, fill=KETCHUP, outline=INK, w=6); c.text(px, py - 50, "−1", F(XB, 40), col=WHITE)
    scale(c, 620, 470, tip, t, left=good, right=bad, ltxt=("GOOD", GREEN), rtxt=("BAD", KETCHUP))
    c.text(620, 140, "same size…", F(CV, 60), col=GREY)
    plain_bars(c, [("BIGGER EFFECT", 0.9, prog(t, T("A3", 1), T("A3", 1) + 1.0), KETCHUP),
                   ("LASTS LONGER", 0.9, prog(t, T("A3", 2), T("A3", 2) + 1.0), KETCHUP)], x0=1140, y0=340, w=560, gap=220)
    c.text(1400, 780, "illustration, not data", F(BD, 24), col=GREY)
    return c

def sc_A3b(t):
    c = Canvas(PAPER); paper(c)
    rude = t > T("A3b", 3)
    zunu(c, 500, 900, 440, dict(ra=(95, -10)), face="worried" if rude else "smile", look=(1, -0.1))
    stickman(c, 1420, 900, 460, dict(la=(-20, 90) if rude else (-95, 10)), face="neutral", look=(-1, 0), who="other", scarf=False, shirt=(200, 200, 230))
    if rude: bubble(c, 1420, 330, 300, 120, "ugh. whatever.", F(BD, 40), tail=(-0.3, 1), scale=ease_back(prog(t, T("A3b", 3), T("A3b", 3) + 0.3)))
    for k, (txt, col) in enumerate((("FORMS FASTER", KETCHUP), ("HARDER TO UNDO", KETCHUP))):
        tag(c, 960, 110 + k * 110, txt, F(XB, 46), s=ease_back(prog(t, T("A3b", 1 + k), T("A3b", 1 + k) + 0.3)), bg=col, col=WHITE)
    if t > T("A3b", 4):
        k = ease_back(prog(t, T("A3b", 4), T("A3b", 4) + 0.4))
        c.text(960, 430, "1 rude  >  10 polite", F(CV, max(1, 64 * k)), col=INK)
    return c

def sc_A4(t):
    c = Canvas(PAPER); paper(c)
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    for i, d in enumerate(days):
        x = 260 + i * 200
        c.rrect(x - 80, 200, x + 80, 380, 14, fill=WHITE, outline=INK, w=5)
        c.text(x, 235, d, F(BD, 28), col=GREY)
        heart(c, x, 310, 60 * ease_back(prog(t, L["A4"]["start"] + i * 0.12, L["A4"]["start"] + 0.3 + i * 0.12)))
    hw = ease_back(prog(t, T("A4", 0) + 0.4, T("A4", 0) + 0.8))
    if hw > 0: rock(c, 960, 520, 170 * hw, "harsh word", F(XB, 26))
    if t > T("A4", 3):
        g = ease(prog(t, T("A4", 4), T("A4", 4) + 1.2))
        for i in range(30):
            x = 330 + (i % 10) * 126; y = 700 + (i // 10) * 76
            col = mix(WHITE, (150, 150, 160), g if i != 12 else 1.0)
            c.rrect(x - 55, y - 32, x + 55, y + 32, 8, fill=KETCHUP if i == 12 else col, outline=INK, w=4)
        c.text(960, 650, "ONE BAD DAY", F(XB, 36), col=KETCHUP)
    return c

def sc_A5(t):
    c = Canvas(PAPER); paper(c)
    scientist(c, 360, 900, 440, look=(1, -0.2), name="Paul Rozin")
    scientist(c, 1560, 900, 440, look=(-1, -0.2), name="Edward Royzman", shirt=(220, 230, 250))
    s = ease_back(prog(t, T("A5", 3), T("A5", 3) + 0.4))
    tag(c, 960, 260, "2001", F(XB, 44), s=ease_back(prog(t, T("A5", 0), T("A5", 0) + 0.3)), bg=WHITE, col=INK)
    if s > 0:
        c.text(960, 440, "NEGATIVITY", F(XB, max(1, 110 * s)), col=INK)
        c.text(960, 580, "BIAS", F(XB, max(1, 150 * s)), col=ORANGE)
    source(c, "Rozin & Royzman (2001), Personality and Social Psychology Review")
    return c

CH_PTS = [(-0.6, -0.1), (-0.25, -0.2), (0.1, -0.15), (0.45, -0.1), (-0.4, -0.35), (0.0, -0.42), (0.3, -0.35), (0.6, -0.25), (-0.1, -0.05)]
def sc_A6(t):
    c = Canvas(PAPER); paper(c)
    s = 220
    # bowl 1: cherries + one cockroach (ruined)
    drop = ease_out(prog(t, T("A6", 1), T("A6", 1) + 0.4))
    spread = ease(prog(t, L["A7"]["start"] + 1.0, L["A7"]["start"] + 2.6)) if "A7" in L else 0
    def fill1():
        for dx, dy in CH_PTS: cherry(c, 520 + dx * s, 520 + dy * s, 60)
    bowl(c, 520, 520, s, fill1, grey=0)
    if t > T("A6", 1): roach(c, 520, lerp(100, 440, drop), 60)
    if spread > 0:
        c.overlay(lambda l: l.ellipse(520, 480, 240 * spread, 130 * spread, fill=(110, 110, 100, 120), outline=None), 1.0)
        tag(c, 520, 840, "IT SPREADS", F(XB, 48), s=ease_back(prog(t, T("A7", 1), T("A7", 1) + 0.3)), bg=KETCHUP, col=WHITE)
    if t > T("A6", 2): cross(c, 520, 300, 70, prog(t, T("A6", 2), T("A6", 2) + 0.4))
    # bowl 2: cockroaches + one cherry (still gross)
    if t > T("A6", 3):
        def fill2():
            for i, (dx, dy) in enumerate(CH_PTS): roach(c, 1400 + dx * s, 520 + dy * s, 48, 0)
        bowl(c, 1400, 520, s, fill2)
        cd = ease_out(prog(t, T("A6", 3) + 0.3, T("A6", 3) + 0.7))
        cherry(c, 1400, lerp(100, 430, cd), 60)
        if t > T("A6", 4): tag(c, 1400, 300, "STILL NOPE", F(XB, 44), s=ease_back(prog(t, T("A6", 4), T("A6", 4) + 0.3)), bg=WHITE, col=INK)
    c.text(960, 140, "\u201ca cockroach ruins a bowl of cherries\u201d", F(CV, 56), col=GREY)
    source(c, "Rozin & Royzman (2001)")
    return c

def sc_A7b(t):
    c = Canvas(PAPER); paper(c)
    tag(c, 960, 120, "QUICK TEST", F(XB, 56), s=ease_back(prog(t, T("A7b", 0), T("A7b", 0) + 0.3)), bg=ORANGE, col=WHITE)
    zunu(c, 300, 930, 400, dict(ra=(-160, 40)), face="neutral" if t < T("A7b", 4) else "wobbly", look=(1, -0.5))
    k = prog(t, T("A7b", 1), T("A7b", 1) + 1.5)
    moments = [("coffee", GREEN), ("sunny walk", GREEN), ("rude driver", KETCHUP), ("nice chat", GREEN), ("good song", GREEN)]
    c.line([(560, 520), (560 + 1200 * ease_out(k), 520)], INK, 6)
    for i, (lab, col) in enumerate(moments):
        x = 680 + i * 240
        if k * 5 > i:
            big = i == 2 and t > T("A7b", 2)
            c.circle(x, 520, 34 if not big else 34 + 20 * ease_back(prog(t, T("A7b", 3), T("A7b", 3) + 0.4)), fill=col, outline=INK, w=5)
            c.text(x, 600 if i % 2 else 440, lab, F(BD, 32), col=INK)
    if t > T("A7b", 4): tag(c, 1160, 780, "THAT'S THE BIAS, LIVE.", F(XB, 50), s=ease_back(prog(t, T("A7b", 6), T("A7b", 6) + 0.3)), bg=INK, col=WHITE)
    return c

def coin(c, x, y, r, k, sym="£"):
    w = abs(math.cos(k * math.pi * 3)) * r
    c.ellipse(x, y, max(4, w), r, fill=(240, 200, 80), outline=INK, w=6)
    if w > r * 0.5: c.text(x, y, sym, F(XB, int(r * 0.9)), col=(170, 120, 20))

def sc_A8(t):
    c = Canvas(PAPER); paper(c)
    flip = prog(t, T("A8", 0), T("A8", 0) + 1.2)
    coin(c, 300, lerp(500, 300, math.sin(flip * math.pi)), 90, flip)
    c.text(300, 690, "Kahneman & Tversky", F(BD, 30), col=GREY)
    items = [("WIN £10", 1, GREEN, T("A8", 5)), ("LOSE £10", 2, KETCHUP, T("A8", 3))]
    for i, (lab, mag, col, st) in enumerate(items):
        y = 360 + i * 230; k = ease_out(prog(t, st, st + 1.0))
        c.text(640, y - 60, lab, F(XB, 44), col=INK, anchor="lm")
        c.rrect(640, y - 20, 640 + 1000, y + 60, 20, fill=(235, 232, 225), outline=INK, w=5)
        if k > 0: c.rrect(640, y - 20, 640 + max(40, 450 * mag * k), y + 60, 20, fill=col, outline=INK, w=5)
        if k > 0.9: c.text(670, y + 20, ["feels like +1", "feels like ~2×"][i], F(XB, 38), col=WHITE, anchor="lm")
    if t > L["A9"]["start"] - 0.2:
        tag(c, 1140, 840, "EXACT SIZE: STILL DEBATED", F(XB, 40), s=ease_back(prog(t, T("A9", 0), T("A9", 0) + 0.3)), bg=WHITE, col=INK)
    if t > T("A9", 2): tag(c, 1140, 150, "DIRECTION: KEEPS SHOWING UP", F(XB, 40), s=ease_back(prog(t, T("A9", 2), T("A9", 2) + 0.3)), bg=GREEN, col=WHITE)
    source(c, "Loss aversion: Kahneman & Tversky (1979, 1992)")
    return c


def plain_bars(c, items, x0, y0, w=520, h=80, gap=200):
    """items: (label, frac 0..1, k grow, color) — no numbers shown (illustrative)"""
    for i, (lab, frac, k, col) in enumerate(items):
        y = y0 + i * gap
        c.text(x0, y - 40, lab, F(BD, 38), col=INK, anchor="lm")
        c.rrect(x0, y, x0 + w, y + h, 18, fill=(235, 232, 225), outline=INK, w=5)
        if k > 0: c.rrect(x0, y, x0 + max(36, w * frac * ease_out(k)), y + h, 18, fill=col, outline=INK, w=5)

# ---------------------------------------------------------------- CHAPTER 2: INSIDE YOUR HEAD
def sc_B1(t):
    c = Canvas(PAPER); st = L["B1"]["start"]
    z = lerp(1.0, 2.3, ease(prog(t, st, st + 2.2)))
    paper(c, (960, lerp(540, 330, ease(prog(t, st, st + 2.2))), z))
    info = zunu(c, 960, 930, 700, face="neutral", look=(0, -0.2))
    k = ease(prog(t, st + 0.8, st + 2.0))
    if k > 0:
        hx, hy = info["head"]
        brain(c, hx, hy - 10, 55 * k, glow=prog(t, st + 1.6, st + 2.3))
    return c

PICS = [("pleasant", GREEN), ("unpleasant", KETCHUP), ("neutral", GREY)]
def pic_icon(c, x, y, kind, s=1.0):
    c.rrect(x - 110 * s, y - 80 * s, x + 110 * s, y + 80 * s, 10, fill=WHITE, outline=INK, w=5)
    if kind == "pleasant":
        c.circle(x, y, 40 * s, fill=SPOT, outline=INK, w=4)
        for i in range(8):
            a = math.radians(i * 45); c.line([(x + math.cos(a) * 52 * s, y + math.sin(a) * 52 * s), (x + math.cos(a) * 66 * s, y + math.sin(a) * 66 * s)], (240, 180, 60), 6)
    elif kind == "unpleasant":
        snake(c, x + 10 * s, y + 10 * s, 120 * s, 0.3)
    else:
        c.rrect(x - 30 * s, y - 35 * s, x + 30 * s, y + 40 * s, 8, fill=(230, 230, 235), outline=INK, w=4)
        c.arc(x + 38 * s, y, 18 * s, 270, 450, INK, 5)

def wave(c, x0, y0, w, amp_fn, col=INK):
    pts = []
    for i in range(121):
        x = x0 + w * i / 120
        pts.append((x, y0 - amp_fn(i / 120)))
    c.line(pts, col, 6)

def sc_B2(t):
    c = Canvas(PAPER); paper(c)
    scientist(c, 220, 900, 380, look=(1, -0.2), name="Ito et al. (1998)", glasses=False)
    c.rrect(380, 300, 1000, 720, 16, fill=(40, 44, 60), outline=INK, w=8)
    cur = max([i for i in range(3) if t >= T("B2", 3 + i)] or [-1])
    if t < T("B3", 0):
        if cur >= 0: pic_icon(c, 690, 510, PICS[cur][0], 1.8)
        else: c.text(690, 510, "?", F(XB, 120), col=WHITE)
    else:
        pic_icon(c, 690, 510, "unpleasant", 1.8)
    # brain trace on the right
    c.rrect(1080, 280, 1840, 760, 16, fill=WHITE, outline=INK, w=6)
    c.text(1460, 320, "BRAIN RESPONSE", F(BD, 30), col=GREY)
    base = 600
    show = ease(prog(t, T("B2", 1), T("B2", 1) + 1.0))
    for i, (lab, col) in enumerate(PICS):
        amp = [70, 190, 30][i]
        if (t > T("B3", 0) or i <= cur) and show > 0:
            k = ease_out(prog(t, T("B3", 1), T("B3", 1) + 0.8)) if t > T("B3", 0) else 0.6
            x0 = 1120 + i * 240
            wave(c, x0, base, 200, lambda u: math.exp(-((u - 0.35) / 0.12) ** 2) * amp * k + math.sin(u * 30) * 4, col)
            c.text(x0 + 100, 700, lab, F(BD, 28), col=col)
    if t > T("B3", 0): tag(c, 1460, 180, "WITHIN A FRACTION OF A SECOND", F(XB, 36), s=ease_back(prog(t, T("B3", 0), T("B3", 0) + 0.3)), bg=WHITE, col=INK)
    if t > T("B3", 3): tag(c, 690, 820, "THE BAD STUFF IS LOUDER", F(XB, 44), s=ease_back(prog(t, T("B3", 3), T("B3", 3) + 0.3)), bg=KETCHUP, col=WHITE)
    source(c, "Ito, Larsen, Smith & Cacioppo (1998), JPSP")
    return c

RD = random.Random(17)
DOTS = [(RD.uniform(-1, 1), RD.uniform(-1, 1)) for _ in range(260)]
DOTS = [(x, y) for x, y in DOTS if x * x + y * y < 0.95][:150]
DOT_KIND = [0 if i % 10 < 6 else (1 if i % 10 < 9 else 2) for i in range(len(DOTS))]   # illustrative mix, not data

def globe(c, x, y, r, t, mode=0.0):
    """mode 0: dots all neutral; 1: everybody reacts (avg); 2: show variation"""
    c.circle(x, y, r, fill=(170, 210, 240), outline=INK, w=6)
    for bx, by, br in ((-0.4, -0.3, 0.35), (0.3, -0.2, 0.3), (0.1, 0.4, 0.3), (-0.3, 0.45, 0.18)):
        c.ellipse(x + bx * r, y + by * r, br * r, br * r * 0.7, fill=(140, 200, 140), outline=None)
    for i, (dx, dy) in enumerate(DOTS):
        if mode < 1: col = WHITE
        elif mode < 2: col = KETCHUP
        else: col = [KETCHUP, GREY, GREEN][DOT_KIND[i]]
        c.circle(x + dx * r * 0.9, y + dy * r * 0.9, 9, fill=col, outline=INK, w=2)

def sc_B4(t):
    c = Canvas(PAPER); paper(c)
    mode = 0 if t < T("B5", 0) else (1 if t < T("B5b", 2) else 2)
    globe(c, 560, 500, 330, t, mode)
    s = ease_back(prog(t, T("B4", 2), T("B4", 2) + 0.3))
    tag(c, 1380, 200, "17 COUNTRIES", F(XB, 52), s=s, bg=WHITE, col=INK)
    tag(c, 1380, 320, "6 CONTINENTS", F(XB, 52), s=ease_back(prog(t, T("B4", 3), T("B4", 3) + 0.3)), bg=WHITE, col=INK)
    k = prog(t, T("B4", 4), T("B4", 4) + 3)
    if k > 0:
        c.rrect(1080, 420, 1700, 620, 16, fill=WHITE, outline=INK, w=5)
        def hb(u):
            ph = (u * 4 + t * 0.8) % 1
            return 70 if 0.45 < ph < 0.5 else (-25 if 0.5 <= ph < 0.55 else 0)
        wave(c, 1100, 540, 580, hb, KETCHUP)
        c.text(1390, 590, "skin + heart response", F(BD, 26), col=GREY)
    if mode == 1: tag(c, 1390, 740, "NEGATIVE NEWS > POSITIVE", F(XB, 42), s=ease_back(prog(t, T("B5", 1), T("B5", 1) + 0.3)), bg=KETCHUP, col=WHITE)
    if mode == 2:
        tag(c, 1390, 740, "BUT NOT EVERYONE", F(XB, 48), s=ease_back(prog(t, T("B5b", 2), T("B5b", 2) + 0.3)), bg=ORANGE, col=WHITE)
        c.text(1390, 840, "(on average, with big differences between people)", F(BD, 26), col=GREY)
    source(c, "Soroka, Fournier & Nir (2019), PNAS")
    return c

def caveman(c, x, y, h, face="neutral", look=(0, 0), pose=None, line_col=INK):
    info = stickman(c, x, y, h, pose, face=face, look=look, who="other", scarf=False, shirt=(190, 140, 90), line_col=line_col)
    hair_caveman(c, info)
    return info

def sc_B6(t):
    c = Canvas((205, 230, 240)); c.cam(960, 540, 1.0)
    ground(c)
    tag(c, 960, 130, "SURVIVAL", F(XB, 60), s=ease_back(prog(t, T("B6", 2), T("B6", 2) + 0.3)), bg=ORANGE, col=WHITE)
    caveman(c, 960, 930, 440, face="worried" if t > T("B7", 2) else "neutral", look=(1 if t > T("B7", 2) else -1, 0.3))
    bush(c, 380, 820, 160)
    if t > T("B7", 1):
        tag(c, 380, 520, "MISS IT: HUNGRY", F(XB, 40), s=ease_back(prog(t, T("B7", 1), T("B7", 1) + 0.3)), bg=WHITE, col=INK)
    if t > T("B7", 2):
        snake(c, 1560, 900, 260, t * 0.3)
        tag(c, 1530, 520, "MISS IT: NO AFTERNOON", F(XB, 40), s=ease_back(prog(t, T("B7", 3), T("B7", 3) + 0.3)), bg=KETCHUP, col=WHITE)
    return c

def sc_B8(t):
    c = Canvas((205, 230, 240)); c.cam(960, 540, 1.0)
    ground(c)
    jump = ease_back(prog(t, T("B8", 0) + 0.3, T("B8", 0) + 0.6)) * (1 - prog(t, T("B8", 1), T("B8", 1) + 0.4))
    caveman(c, 560, 930 - 60 * jump, 420, face="shock" if t < T("B8", 1) + 0.3 else "worried", look=(1, 0.2), pose=dict(la=(-140, 20), ra=(140, -20)) if jump > 0.2 else None)
    c.text(560, 990 - 990 + 230, "OVER-REACTS", F(XB, 44), col=ORANGE)
    c.text(560, 290, "annoying", F(CV, 50), col=GREY)
    fade = ease(prog(t, T("B8", 3), T("B8", 3) + 1.2))
    c2 = mix(INK, (205, 230, 240), fade)
    caveman(c, 1360, 930, 420, face="smile", look=(-1, 0), pose=dict(la=(-30, 120), ra=(30, -120)), line_col=c2) if fade < 0.97 else None
    c.text(1360, 230, "UNDER-REACTS", F(XB, 44), col=GREY)
    if t > T("B8", 2):
        snake(c, 1660, 900, 200, t * 0.3)
        if fade > 0.5: c.text(1360, 600, "?", F(XB, 140), col=GREY)
    return c

def sc_B9(t):
    c = Canvas(PAPER); paper(c)
    # family tree of worriers -> Zunu
    gens = [(960, 150, 1), (960, 400, 2), (960, 650, 4)]
    k = prog(t, L["B9"]["start"], L["B9"]["start"] + 1.6)
    for gi, (x, y, n) in enumerate(gens[::-1]):
        pass
    pos = [(960, 860)]
    rows = [(4, 330, 200), (2, 560, 280)]
    if k > 0:
        for n, y, h in rows:
            for i in range(n):
                x = 960 + (i - (n - 1) / 2) * (360 if n == 4 else 520)
                if ease(k) * 2 > (0 if n == 2 else 1):
                    c.line([(x, y + 10), (960, 640 if n == 2 else 360)], (200, 190, 170), 5) if False else None
                    caveman(c, x, y, h, face="worried", look=(0, -0.3))
    zunu(c, 960, 930, 300, face="worried" if t < L["B9b"]["start"] else "smile", look=(0, -0.5))
    tag(c, 960, 80, "THE DESCENDANTS OF THE WORRIERS", F(XB, 46), s=ease_back(prog(t, T("B9", 0) + 0.5, T("B9", 0) + 0.8)), bg=ORANGE, col=WHITE)
    if t > T("B9b", 4):
        tag(c, 1560, 720, "BETTER SAFE", F(XB, 42), s=ease_back(prog(t, T("B9b", 4), T("B9b", 4) + 0.3)), bg=INK, col=WHITE)
        tag(c, 1560, 830, "THAN SORRY", F(XB, 42), s=ease_back(prog(t, T("B9b", 4) + 0.3, T("B9b", 4) + 0.6)), bg=INK, col=WHITE)
    if t > T("B9b", 0) and t < T("B9b", 4):
        tag(c, 360, 720, "NOT HAPPY.", F(XB, 42), s=ease_back(prog(t, T("B9b", 0), T("B9b", 0) + 0.3)), bg=WHITE, col=INK)
        tag(c, 360, 830, "ALIVE.", F(XB, 42), s=ease_back(prog(t, T("B9b", 1), T("B9b", 1) + 0.3)), bg=GREEN, col=WHITE)
    return c

# ---------------------------------------------------------------- CHAPTER 3: HOW THE INTERNET FEEDS IT
def sc_C1(t):
    c = Canvas(PAPER); paper(c)
    brain(c, 460, 480, 200)
    c.text(460, 760, "ancient program", F(CV, 52), col=GREY)
    phone(c, 1460, 480, 300, 540)
    k = ease(prog(t, T("C1", 1), T("C1", 1) + 0.8))
    if k > 0:
        x1 = lerp(680, 1300, k)
        c.line([(660, 480), ((660 + x1) / 2, 560), (x1, 480)], INK, 10)
        c.rrect(x1 - 20, 455, x1 + 20, 505, 6, fill=ORANGE, outline=INK, w=5)
    if k >= 1:
        for i in range(6): rock(c, 1460 + (i % 2) * 60 - 30, 380 + i * 50, 60)
    return c

HEADS = [("Why this dog is the best", GREEN), ("Why this dog is a nightmare", KETCHUP)]
def sc_C2(t):
    c = Canvas(PAPER); paper(c)
    tag(c, 960, 110, "100,000+ HEADLINE TESTS", F(XB, 52), s=ease_back(prog(t, T("C2", 1), T("C2", 1) + 0.3)), bg=WHITE, col=INK)
    c.text(960, 200, "2012–2015 · same story, different headlines", F(BD, 30), col=GREY) if t > T("C2", 4) else None
    for i, (h, col) in enumerate(HEADS):
        s = ease_back(prog(t, T("C2", 4) + i * 0.3, T("C2", 4) + 0.3 + i * 0.3))
        if s <= 0: continue
        x = 560 + i * 800
        c.rrect(x - 330 * s, 300, x + 330 * s, 560, 18, fill=WHITE, outline=INK, w=6)
        c.text(x, 330 + 40, "VERSION " + "AB"[i], F(XB, 30), col=col)
        c.text(x, 450, h, F(BD, 34), col=INK)
        c.text(x, 515, "(example)", F(BD, 24), col=GREY)
    k = prog(t, T("C2", 5), T("C2", 5) + 2.0)
    for j in range(10):
        if k * 10 > j:
            side = j % 2
            x = 560 + side * 800 + (j // 2 - 2) * 110
            stickman(c, x, 900, 220, None, face="neutral", look=(0, -1), who="other", scarf=False, shirt=[(200, 220, 250), (240, 215, 180)][j % 2])
    c.text(960, 630, "readers split at random", F(CV, 50), col=GREY) if k > 0 else None
    source(c, "Robertson et al. (2023), Nature Human Behaviour · Upworthy data")
    return c

def sc_C3(t):
    c = Canvas(PAPER); paper(c)
    tag(c, 960, 130, "NEGATIVE WORDS WON", F(XB, 58), s=ease_back(prog(t, T("C3", 0), T("C3", 0) + 0.3)), bg=KETCHUP, col=WHITE)
    c.text(960, 230, "each extra word, in an average headline:", F(BD, 34), col=GREY) if t > T("C3", 1) else None
    k1 = ease_out(prog(t, T("C3", 2), T("C3", 2) + 1.0)); k2 = ease_out(prog(t, T("C3", 4), T("C3", 4) + 1.0))
    base = 640
    c.line([(380, base), (1540, base)], INK, 6)
    for x, lab, val, k, col in ((700, "NEGATIVE WORD", 2.3, k1, KETCHUP), (1220, "POSITIVE WORD", -1.0, k2, GREEN)):
        if k <= 0: continue
        hgt = val * 110 * k
        y0, y1 = (base - hgt, base) if hgt > 0 else (base, base - hgt)
        c.rrect(x - 110, y0, x + 110, y1, 12, fill=col, outline=INK, w=5)
        c.text(x, (base - hgt - 50) if hgt > 0 else (base - hgt + 50), f"{val * k:+.1f}%", F(XB, 54), col=col)
        c.text(x, base + 230 if hgt < 0 else base + 50, lab, F(XB, 32), col=INK)
    c.text(960, 940, "click-through rate", F(BD, 28), col=GREY)
    source(c, "Robertson et al. (2023), Nature Human Behaviour")
    return c

def sc_C3b(t):
    c = Canvas(PAPER); paper(c)
    items = [("SADNESS WORDS", "MORE CLICKS", KETCHUP, T("C3b", 2)), ("FEAR WORDS", "FEWER CLICKS", TEAL, T("C3b", 3))]
    for i, (a, b, col, st) in enumerate(items):
        s = ease_back(prog(t, st, st + 0.35))
        if s <= 0: continue
        y = 340 + i * 300
        tag(c, 620, y, a, F(XB, 52), s=s, bg=WHITE, col=INK)
        arr = 1 if i == 0 else -1
        c.poly([(1100, y + 60 * arr), (1160, y - 40 * arr), (1220, y + 60 * arr)] if arr < 0 else [(1100, y + 40), (1160, y - 60), (1220, y + 40)], fill=col, outline=INK, w=5)
        tag(c, 1500, y, b, F(XB, 48), s=s, bg=col, col=WHITE)
    c.text(960, 140, "not all bad words work the same", F(CV, 60), col=GREY)
    source(c, "Robertson et al. (2023)")
    return c

def sc_C4(t):
    c = Canvas(PAPER); paper(c)
    dark = ease(prog(t, T("C4", 1), T("C4", 2) + 1.2))
    phone(c, 960, 500, 420, 760, scr=mix(WHITE, (60, 64, 80), dark))
    for i in range(6):
        y = 200 + i * 105
        bad = (i * 3) % 5 < 3 if dark > 0.3 else i == 1
        c.rrect(790, y, 1130, y + 80, 12, fill=mix(WHITE, (120, 70, 70), dark) if bad else mix(WHITE, (180, 180, 190), dark), outline=INK, w=4)
        if bad: rock(c, 830, y + 40, 50)
        else: heart(c, 830, y + 40, 40)
    for k, txt in enumerate(("NOT PLANNED.", "WE CLICK.")):
        s = ease_back(prog(t, T("C4", 3 + k), T("C4", 3 + k) + 0.3))
        tag(c, [420, 1500][k], 480, txt, F(XB, 52), s=s, bg=[WHITE, KETCHUP][k], col=[INK, WHITE][k])
    tag(c, 960, 960 - 900 + 0, "", F(XB, 10), s=0)
    return c

def stars(c, x, y, n, s=22, col=(250, 190, 40)):
    for i in range(5):
        cx = x + (i - 2) * s * 2.2
        pts = []
        for j in range(10):
            a = math.radians(-90 + j * 36); r = s if j % 2 == 0 else s * 0.45
            pts.append((cx + math.cos(a) * r, y + math.sin(a) * r))
        c.poly(pts, fill=col if i < n else (225, 222, 215), outline=INK, w=3)

def sc_C4b(t):
    c = Canvas(PAPER); paper(c)
    for i in range(24):
        x = 250 + (i % 6) * 280; y = 180 + (i // 6) * 150
        if i == 14:
            pop = ease_back(prog(t, T("C4b", 1), T("C4b", 1) + 0.4))
            c.rrect(x - 125 - 20 * pop, y - 55 - 10 * pop, x + 125 + 20 * pop, y + 55 + 10 * pop, 12, fill=(255, 225, 225), outline=KETCHUP, w=8)
            stars(c, x, y, 1, 18 + 4 * pop, col=KETCHUP)
        else:
            c.rrect(x - 125, y - 55, x + 125, y + 55, 12, fill=WHITE, outline=INK, w=4)
            stars(c, x, y, 5, 18)
    if t > T("C4b", 3):
        k = ease_back(prog(t, T("C4b", 3), T("C4b", 3) + 0.4))
        tag(c, 960, 840, "1 ANGRY REPLY  >  100 QUIET LIKES", F(XB, 46), s=k, bg=INK, col=WHITE)
    return c

def sc_C5(t):
    c = Canvas(PAPER); paper(c)
    phone(c, 1400, 470, 300, 560)
    zunu(c, 520, 930, 460, dict(la=(-70, -40), ra=(70, 40)), face="worried" if t > T("C5", 1) else "neutral", look=(1, 0))
    n = int(prog(t, T("C5", 1), T("C5", 2) + 1.5) * 5)
    for i in range(n): rock(c, 520 + (i % 3 - 1) * 70, 720 - (i // 3) * 60, 90)
    for i in range(4): rock(c, 1400 + (i % 2) * 60 - 30, 330 + i * 80, 55)
    k = (t * 1.2) % 1
    if t > T("C5", 1): rock(c, lerp(1300, 620, k), 660 - math.sin(k * math.pi) * 260, 80)
    tag(c, 960, 110, "MORE ROCKS", F(XB, 54), s=ease_back(prog(t, T("C5", 2), T("C5", 2) + 0.3)), bg=KETCHUP, col=WHITE)
    return c

def sc_C5b(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, T("C5b", 0), T("C5b", 0) + 0.4))
    c.rrect(360, 300, 1560, 640, 24, fill=WHITE, outline=INK, w=7)
    c.circle(470, 400, 50, fill=ORANGE, outline=INK, w=5)
    c.text(560, 380, "Add a comment…", F(BD, 40), col=GREY, anchor="lm")
    typed = "The comment I still remember is…"
    n = int(len(typed) * prog(t, T("C5b", 1), T("C5b", 1) + 2.0))
    c.text(560, 470, typed[:n], F(CV, 56), col=INK, anchor="lm")
    for k, (lab, col) in enumerate((("GOOD", GREEN), ("BAD", KETCHUP))):
        tag(c, 760 + k * 400, 800, lab, F(XB, 54), s=ease_back(prog(t, T("C5b", 2) + k * 0.25, T("C5b", 2) + 0.3 + k * 0.25)), bg=col, col=WHITE)
    tag(c, 960, 160, "TELL ME IN THE COMMENTS", F(XB, 50), s=s, bg=INK, col=WHITE)
    return c


# ---------------------------------------------------------------- CHAPTER 4: THE PLOT TWIST
def sc_D1(t):
    c = Canvas(NAVY); c.cam(960, 540, lerp(1.1, 1.0, ease(prog(t, L["D1"]["start"], L["D1"]["start"] + 0.8))))
    s = ease_back(prog(t, T("D1", 1), T("D1", 1) + 0.35))
    c.text(960, 470, "PLOT", F(XB, max(1, 150 * s)), col=WHITE)
    c.text(960, 640, "TWIST", F(XB, max(1, 170 * s)), col=ORANGE)
    return c

def ratio_card(c, x, y, txt, s, col):
    if s <= 0.01: return
    c.rrect(x - 170 * s, y - 110 * s, x + 170 * s, y + 110 * s, 24, fill=col, outline=INK, w=7)
    c.text(x, y, txt, F(XB, max(1, 110 * s)), col=WHITE)

def sc_D2(t):
    c = Canvas(PAPER); paper(c)
    c.text(960, 150, "\u201cthe magic ratio\u201d", F(CV, 76), col=GREY)
    bob = math.sin(t * 2.5) * 12
    ratio_card(c, 640, 480 + bob, "3:1", ease_back(prog(t, T("D2", 1), T("D2", 1) + 0.4)), ORANGE)
    ratio_card(c, 1280, 480 - bob, "5:1", ease_back(prog(t, T("D2", 4), T("D2", 4) + 0.4)), TEAL)
    if t > T("D2", 2):
        for i in range(3): heart(c, 560 + i * 80, 680, 50)
        rock(c, 640, 770, 70)
    zunu(c, 960, 930, 300, face="smile", look=(0, -1))
    return c

def sc_D3(t):
    c = Canvas(PAPER); paper(c)
    paper_title(c, 520, 520, 0.85, [("POSITIVE", INK), ("AFFECT &", INK), ("FLOURISHING", GREEN)], "2005", "AMERICAN PSYCHOLOGIST")
    s = ease_back(prog(t, T("D3", 4), T("D3", 4) + 0.4))
    if s > 0:
        c.rrect(1050, 340, 1750, 640, 24, fill=WHITE, outline=INK, w=7)
        c.text(1400, 490, "2.9013", F(XB, max(1, 170 * s)), col=ORANGE)
    if t > T("D3", 3): c.text(1400, 720, "very precise-sounding…", F(CV, 56), col=GREY)
    source(c, "Fredrickson & Losada (2005), American Psychologist")
    return c

def magnifier(c, x, y, r):
    c.circle(x, y, r, fill=(220, 240, 255), outline=INK, w=8)
    c.line([(x + r * 0.7, y + r * 0.7), (x + r * 1.6, y + r * 1.6)], INK, 18)

def sc_D4(t):
    c = Canvas(PAPER); paper(c)
    c.rrect(520, 120, 1400, 480, 16, fill=(40, 60, 55), outline=INK, w=10)
    chalk_eq(c, 960, 300, 1.0, col=WHITE)
    names = [("Nick Brown", "grad student"), ("Alan Sokal", "physicist"), ("Harris Friedman", "psychologist")]
    for i, (n, role) in enumerate(names):
        s = prog(t, T("D4", [1, 2, 2][i]) + [0, 0, 0.8][i], T("D4", [1, 2, 2][i]) + [0.3, 0.3, 1.1][i])
        if s <= 0: continue
        x = 420 + i * 540
        scientist(c, x, 930, 300, look=(0, -1), face="neutral", glasses=(i != 0), shirt=[(200, 220, 250), WHITE, (240, 225, 190)][i])
        c.text(x + 170, 700, n, F(BD, 30), col=INK, anchor="lm") if False else None
        tag(c, x, 560, f"{n} · {role}", F(BD, 30), s=ease_back(s), bg=WHITE, col=INK)
    if t > T("D4", 3):
        k = ease(prog(t, T("D4", 3), T("D4", 3) + 1.5))
        magnifier(c, lerp(700, 1150, k), 300 + math.sin(k * 6) * 40, 90)
    return c

def sc_D5(t):
    c = Canvas(PAPER); paper(c)
    c.rrect(420, 130, 1500, 570, 16, fill=(40, 60, 55), outline=INK, w=10)
    chalk_eq(c, 960, 350, 1.15, col=WHITE)
    us = ease_back(prog(t, T("D5", 1) + 0.2, T("D5", 1) + 0.5))
    if us > 0: c.rrect(960 - 330 * us, 350 - 75 * us, 960 + 330 * us, 350 + 75 * us, 14, fill=(255, 238, 236), outline=None)
    stamp(c, 960, 350, "UNFOUNDED", ease_back(prog(t, T("D5", 1) + 0.2, T("D5", 1) + 0.5)), size=90)
    stamp(c, 960, 680, "MODEL WITHDRAWN · 2013", ease_back(prog(t, T("D5", 5) + 0.2, T("D5", 5) + 0.5)), size=64)
    if t > L["D5b"]["start"]:
        s = ease_back(prog(t, T("D5b", 1), T("D5b", 1) + 0.4))
        tag(c, 960, 860, "PRECISE  \u2260  TRUE", F(XB, 64), s=s, bg=ORANGE, col=WHITE)
    source(c, "Brown, Sokal & Friedman (2013), American Psychologist")
    return c

def sc_D6(t):
    c = Canvas(PAPER); paper(c)
    zunu(c, 760, 930, 400, dict(ra=(40, 10)), face="smile", look=(1, 0))
    stickman(c, 1160, 930, 390, dict(la=(-40, -10)), face="smile", look=(-1, 0), who="other", scarf=False, shirt=(250, 200, 210))
    heart(c, 960, 380, 90 * ease_back(prog(t, T("D6", 1), T("D6", 1) + 0.4)))
    ratio_card(c, 400, 400, "5:1", ease_back(prog(t, T("D6", 0), T("D6", 0) + 0.4)), TEAL)
    tag(c, 1520, 330, "ROUGH GUIDE", F(XB, 48), s=ease_back(prog(t, T("D6", 2), T("D6", 2) + 0.3)), bg=WHITE, col=INK)
    if t > T("D6", 3): tag(c, 1520, 450, "NOT A LAW", F(XB, 48), s=ease_back(prog(t, T("D6", 3), T("D6", 3) + 0.3)), bg=KETCHUP, col=WHITE)
    c.text(960, 150, "research on couples", F(CV, 60), col=GREY)
    return c

def sc_D7(t):
    st = L["D7"]["start"]
    k = ease(prog(t, T("D7", 1), T("D7", 1) + 1.6))
    c = Canvas(mix((40, 48, 80), (255, 225, 170), k)); c.cam(960, 540, 1.0)
    sy = lerp(980, 560, k)
    c.circle(960, sy, 160, fill=SPOT, outline=None)
    for i in range(12):
        a = math.radians(i * 30 + t * 15)
        c.line([(960 + math.cos(a) * 200, sy + math.sin(a) * 200), (960 + math.cos(a) * 260, sy + math.sin(a) * 260)], (240, 180, 60), 12)
    ground(c, 900, col=mix((60, 70, 90), (200, 220, 170), k))
    ratio_card(c, 960, 260, "?:1", ease_back(prog(t, st, st + 0.4)) * (1 - k), GREY)
    if k > 0.5: tag(c, 960, 200, "THE HOPEFUL PART", F(XB, 60), s=ease_back(prog(t, T("D7", 1) + 0.6, T("D7", 1) + 0.9)), bg=WHITE, col=INK)
    return c

def sc_D8(t):
    c = Canvas(PAPER); paper(c)
    globe(c, 560, 500, 330, t, 2)
    c.text(560, 920, "illustration · same 17-country study", F(BD, 26), col=GREY)
    for k, (lab, col) in enumerate((("NEGATIVITY BIAS", KETCHUP), ("NO BIAS", GREY), ("LEANED POSITIVE", GREEN))):
        s = ease_back(prog(t, T("D8", [0, 1, 3][k]), T("D8", [0, 1, 3][k]) + 0.3))
        if s <= 0: continue
        y = 330 + k * 170
        c.circle(1100, y, 24 * s, fill=col, outline=INK, w=4)
        c.text(1150, y, lab, F(XB, 48), col=col, anchor="lm")
    source(c, "Soroka, Fournier & Nir (2019), PNAS")
    return c

def sc_D9(t):
    c = Canvas(PAPER); paper(c)
    info = stickman(c, 700, 930, 460, dict(ra=(20, 0)), face="smile", look=(1, -0.4), who="other", scarf=True, shirt=(200, 190, 230))
    hx, hy = info["head"]
    c.d.chord([*c.P(hx - 60, hy - 64), *c.P(hx + 60, hy + 10)], 180, 360, fill=(230, 230, 235, 255))
    c.line([(790, 930), (800, 660), (770, 640)], (140, 100, 70), 12)
    for i in range(int(prog(t, T("D9", 3), T("D9", 4) + 1.0) * 8)):
        feather(c, 1050 + (i % 4) * 110, 360 + (i // 4) * 170 + math.sin(t * 2 + i) * 10, 110, ang=-20 + i * 12)
    if t > T("D9", 1): c.text(700, 210, "Laura Carstensen & others", F(BD, 32), col=GREY)
    s = ease_back(prog(t, T("D9", 5) + 0.6, T("D9", 5) + 1.0))
    if s > 0:
        c.text(1270, 760, "POSITIVITY", F(XB, max(1, 80 * s)), col=GREEN)
        c.text(1270, 860, "EFFECT", F(XB, max(1, 80 * s)), col=GREEN)
    source(c, "Reed & Carstensen (2012), Frontiers in Psychology")
    return c

def sc_D10(t):
    c = Canvas(PAPER); paper(c)
    tag(c, 560, 200, "REAL", F(XB, 60), s=ease_back(prog(t, T("D10", 0), T("D10", 0) + 0.3)), bg=KETCHUP, col=WHITE)
    tag(c, 1360, 200, "NOT FIXED", F(XB, 60), s=ease_back(prog(t, T("D10", 1), T("D10", 1) + 0.3)), bg=GREEN, col=WHITE)
    k = prog(t, T("D10", 2), T("D10", 3) + 1.0)
    x = lerp(400, 1300, ease(k))
    zunu(c, x, 930, 400, dict(la=(-150, 30), ra=(150, -30)), face="smile", look=(1, -0.3))
    for i in range(7):
        feather(c, x - 120 + i * 40, 430 + math.sin(t * 3 + i) * 12, 90, ang=-40 + i * 13)
    rock(c, 300, 880, 120)
    return c

# ---------------------------------------------------------------- CHAPTER 5: HOW TO DROP THE ROCK
def backpack(c, x, y, s):
    c.rrect(x - 0.5 * s, y - 0.6 * s, x + 0.5 * s, y + 0.6 * s, 0.2 * s, fill=(240, 160, 60), outline=INK, w=6)
    c.rrect(x - 0.35 * s, y + 0.05 * s, x + 0.35 * s, y + 0.4 * s, 0.1 * s, fill=(225, 140, 45), outline=INK, w=5)

def sc_E1(t):
    c = Canvas(PAPER); paper(c)
    bob = abs(math.sin(t * 3)) * 10
    zunu(c, 960, 930 + bob * 0.3, 460, dict(la=(-30, 20), ra=(30, -20)), face="worried", look=(0, 0.3), tilt=-0.5, sweat=1.0)
    backpack(c, 880, 600 + bob * 0.3, 150)
    rock(c, 880, 470 + bob * 0.3, 180)
    c.text(960, 150, "carrying one rock all week", F(CV, 64), col=GREY)
    return c

STEPS = ["WEIGH THE ROCK", "TAKE THE LESSON", "SAVOUR THE GOOD", "3 GOOD THINGS", "CURATE YOUR FEED", "GIVE KIND FEEDBACK"]
STEP_LINES = ["E2", "E3", "E4", "E5", "E6", "E7"]
def checklist(c, t, upto):
    c.rrect(1180, 120, 1860, 880, 24, fill=WHITE, outline=INK, w=6)
    for i, s in enumerate(STEPS):
        y = 190 + i * 118
        act = i == upto
        if i <= upto:
            c.circle(1240, y, 30, fill=ORANGE if act else GREEN, outline=INK, w=4)
            c.text(1240, y, str(i + 1), F(XB, 34), col=WHITE)
            c.text(1295, y, s, F(XB, 38), col=INK if act else GREY, anchor="lm")
        else:
            c.circle(1240, y, 30, fill=(235, 232, 225), outline=INK, w=4)

def ill_weigh(c, t):
    tip = ease_back(prog(t, T("E2", 3), T("E2", 3) + 0.8))
    if t < L["E2b"]["start"]: scale(c, 560, 430, lerp(0.8, -0.6, tip), t, left=feathers_in(10, 60), right=rock_in(110), ltxt=("99", GREEN), rtxt=("1", KETCHUP), arm=280)
    if T("E2", 5) < t < L["E2b"]["start"]: tag(c, 560, 120, "DATA FROM ONE PERSON", F(XB, 40), s=ease_back(prog(t, T("E2", 5), T("E2", 5) + 0.3)), bg=WHITE, col=INK)
    if t > L["E2b"]["start"]:
        phone(c, 560, 470, 360, 640)
        sc_ = (t - L["E2b"]["start"]) * 60
        for i in range(7):
            y = 230 + ((i * 90 - sc_) % 630)
            if 210 < y < 760: pill(c, 560, y, KIND[i % len(KIND)], F(BD, 30))
        if t > T("E2b", 2): tag(c, 560, 870, "EVIDENCE > PEP TALK", F(XB, 40), s=ease_back(prog(t, T("E2b", 2), T("E2b", 2) + 0.3)), bg=GREEN, col=WHITE)

def ill_lesson(c, t):
    k = ease(prog(t, T("E3", 3), T("E3", 3) + 1.0))
    rock(c, lerp(560, 380, k), 520, 300)
    if k > 0:
        c.rrect(lerp(560, 760, k) - 110, 420, lerp(560, 760, k) + 110, 560, 10, fill=(255, 245, 190), outline=INK, w=5)
        c.text(lerp(560, 760, k), 490, "the useful bit", F(CV, 40), col=INK)
    if t > T("E3", 6):
        d = ease_out(prog(t, T("E3", 6), T("E3", 6) + 0.6))
        c.text(380, 800, "put down", F(CV, 48), col=GREY)
    tag(c, 560, 150, "LESSON: KEEP · STING: DROP", F(XB, 40), s=ease_back(prog(t, T("E3", 1), T("E3", 1) + 0.3)), bg=WHITE, col=INK)

def ill_savour(c, t):
    if t < L["E4b"]["start"]:
        zunu(c, 560, 900, 420, dict(la=(-60, 60)), face="smile", look=(0, -0.6), blink=0)
        k = prog(t, T("E4", 3), T("E4", 4) + 2.0)
        heart(c, 560, 260, 90 + 50 * ease_out(k))
        for i in range(3):
            c.arc(560, 260, 110 + i * 40 + (t * 40 % 40), 200, 340, PINK, 5)
        tag(c, 560, 120, "+ A FEW SECONDS", F(XB, 42), s=ease_back(prog(t, T("E4", 3), T("E4", 3) + 0.3)), bg=PINK, col=WHITE)
    else:
        zunu(c, 380, 900, 400, dict(ra=(100, -30)), face="smile", look=(1, 0))
        stickman(c, 760, 900, 390, None, face="smile", look=(-1, 0), who="other", scarf=False, shirt=(190, 235, 200))
        bubble(c, 380, 280, 300, 120, "guess what!", F(BD, 40), tail=(0, 1), scale=ease_back(prog(t, T("E4b", 1), T("E4b", 1) + 0.3)))
        tag(c, 560, 120, "SAVOURING", F(XB, 52), s=ease_back(prog(t, T("E4b", 0), T("E4b", 0) + 0.3)), bg=PINK, col=WHITE)

def ill_three(c, t):
    c.rrect(260, 200, 860, 820, 14, fill=(252, 250, 240), outline=INK, w=6)
    for i in range(8): c.line([(290, 300 + i * 66), (830, 300 + i * 66)], (190, 210, 235), 3)
    goods = ["1. good coffee", "2. called mum", "3. finished the thing"]
    for i, g in enumerate(goods):
        n = int(len(g) * prog(t, T("E5", 3) + i * 0.7, T("E5", 3) + 0.7 + i * 0.7))
        c.text(310, 290 + i * 132, g[:n], F(CV, 56), col=INK, anchor="lm")
        if t > T("E5", 4) + i * 0.3: c.text(330, 350 + i * 132, "why: …", F(CV, 40), col=GREY, anchor="lm")
    if t > T("E5", 7): tag(c, 560, 120, "SMALLER IN LATER STUDIES", F(XB, 36), s=ease_back(prog(t, T("E5", 7), T("E5", 7) + 0.3)), bg=WHITE, col=INK)
    if t > T("E5", 8): tag(c, 560, 900, "AN EXPERIMENT, NOT A CURE", F(XB, 38), s=ease_back(prog(t, T("E5", 8), T("E5", 8) + 0.3)), bg=ORANGE, col=WHITE)

def toggle(c, x, y, on, lab):
    c.rrect(x - 60, y - 32, x + 60, y + 32, 32, fill=GREEN if on else (200, 200, 205), outline=INK, w=4)
    c.circle(x + (28 if on else -28), y, 26, fill=WHITE, outline=INK, w=4)
    c.text(x - 100, y, lab, F(XB, 36), col=INK, anchor="rm")

def ill_feed(c, t):
    phone(c, 640, 480, 420, 760)
    for i, (lab, st) in enumerate((("MUTE", T("E6", 3)), ("UNFOLLOW", T("E6", 4)), ("CLOSE APP", T("E6", 5)))):
        toggle(c, 760, 330 + i * 150, t > st, lab)
    if t > T("E6", 2):
        for i in range(3): rock(c, 250, 300 + i * 120, 80)

def ill_kind(c, t):
    zunu(c, 340, 900, 400, dict(ra=(95, -10)), face="smile", look=(1, 0))
    stickman(c, 860, 900, 400, dict(la=(-95, 10)), face="smile" if t > T("E7", 7) else "neutral", look=(-1, 0), who="other", scarf=False, shirt=(200, 220, 250))
    k = ease(prog(t, T("E7", 6), T("E7", 6) + 1.0))
    x = lerp(470, 720, k)
    rock(c, x, 560, 100)
    if t > T("E7", 7):
        for i in range(5): feather(c, x - 40 + i * 30, 470 + math.sin(t * 3 + i) * 8, 70, ang=-40 + i * 20)
    for k2, lab in enumerate(("SPECIFIC", "KIND")):
        tag(c, 360 + k2 * 400, 140, lab, F(XB, 44), s=ease_back(prog(t, T("E7", 3 + k2), T("E7", 3 + k2) + 0.3)), bg=[TEAL, PINK][k2], col=WHITE)

ILL = [ill_weigh, ill_lesson, ill_savour, ill_three, ill_feed, ill_kind]
def sc_E(t):
    c = Canvas(PAPER); paper(c)
    upto = max([i for i, l in enumerate(STEP_LINES) if t >= L[l]["start"] - 0.2] or [0])
    ILL[upto](c, t)
    checklist(c, t, upto)
    return c

# ---------------------------------------------------------------- CHAPTER 6: TAKEAWAY + END
def sc_F1(t):
    c = Canvas((205, 230, 240)); c.cam(960, 540, 1.0)
    ground(c)
    caveman(c, 420, 930, 400, face="worried", look=(1, -0.2))
    snake(c, 260, 910, 150, t * 0.3)
    zunu(c, 1300, 930, 420, face="smile", look=(-1, -0.2))
    rock(c, 1500, 880, 110)
    if t > T("F1", 2): tag(c, 960, 160, "NOT A FLAW", F(XB, 56), s=ease_back(prog(t, T("F1", 2), T("F1", 2) + 0.3)), bg=WHITE, col=INK)
    if t > T("F1", 3): tag(c, 960, 280, "IT KEPT US ALIVE", F(XB, 50), s=ease_back(prog(t, T("F1", 3), T("F1", 3) + 0.3)), bg=GREEN, col=WHITE)
    return c

def sc_F2(t):
    c = Canvas((255, 225, 170)); c.cam(960, 540, 1.0)
    c.circle(1600, 300, 120, fill=SPOT, outline=None)
    ground(c, col=(200, 220, 170))
    c.rrect(1500, 560, 1800, 930, 10, fill=(240, 214, 180), outline=INK, w=8)
    c.poly([(1470, 570), (1650, 420), (1830, 570)], fill=KETCHUP, outline=INK, w=8)
    c.rrect(1610, 760, 1690, 930, 8, fill=(140, 100, 70), outline=INK, w=6)
    k = ease(prog(t, L["F2"]["start"], L["F2"]["start"] + 3.0))
    x = lerp(300, 1300, k)
    rock(c, 420, 890, 140)
    for i in range(5): feather(c, x - 60 + i * 30, 450 + math.sin(t * 3 + i) * 10, 70, ang=-30 + i * 15)
    zunu(c, x, 930 - abs(math.sin(t * 8)) * 12 * (1 - prog(t, L["F2"]["start"] + 2.8, L["F2"]["start"] + 3.1)), 400,
         dict(la=(-150, 30), ra=(150, -30)), face="smile", look=(1, -0.2))
    tag(c, 960, 140, "YOU DECIDE WHAT YOU CARRY", F(XB, 52), s=ease_back(prog(t, T("F2", 0), T("F2", 0) + 0.3)), bg=WHITE, col=INK)
    return c

def sc_F3(t):
    c = Canvas(PAPER); paper(c)
    k = prog(t, L["F3"]["start"], L["F3"]["start"] + 2.5)
    n = int(99 * ease_out(k))
    for i in range(min(n, 60)):
        x = 220 + (i % 15) * 105; y = 330 + (i // 15) * 120
        feather(c, x, y + math.sin(t * 2 + i) * 6, 70, ang=-20 + (i * 37) % 40)
    counter(c, 960, 180, max(1, n), s=ease_back(prog(t, L["F3"]["start"], L["F3"]["start"] + 0.3)), col=GREEN)
    tag(c, 960, 860, "COUNT THEM.", F(XB, 64), s=ease_back(prog(t, T("F3", 2), T("F3", 2) + 0.3)), bg=ORANGE, col=WHITE)
    return c

def sc_end(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["F4"]["start"], L["F4"]["start"] + 0.4))
    bug_icon(c, 960, 170, 0.8)
    c.text(960, 300, "ZUNU'S BRAIN BUGS", F(XB, max(1, 80 * s)), col=INK)
    k = ease(prog(t, END - 0.5, END + 0.5))
    if k > 0:
        def frm(l):
            l.rrect(180, 420, 980, 870, 24, fill=(255, 255, 255, 160), outline=None)
            l.circle(1430, 645, 190, fill=(255, 255, 255, 160), outline=None)
        c.overlay(frm, k)
        c.text(580, 400, "WATCH NEXT", F(XB, 40), col=GREY, anchor="ms")
        c.text(1430, 400, "SUBSCRIBE", F(XB, 40), col=GREY, anchor="ms")
    else:
        for i in range(5): feather(c, 700 + i * 130, 620 + math.sin(t * 2 + i) * 14, 110, ang=-30 + i * 15)
    wave_ = math.sin(t * 7) * 25
    zunu(c, 1760, 1000, 300, dict(ra=(-150 + wave_, 20)), face="smile", look=(-1, -0.2))
    c.text(960, 920, "tiny stories, big truths", F(CV, 56), col=ORANGE)
    return c

def scene_list():
    s = [(0.0, sc_open), (L["O2"]["start"] - 0.15, sc_night), (L["O3"]["start"] - 0.15, sc_notweak), (L["O4"]["start"] - 0.15, sc_title),
         (L["O5"]["start"] - 0.15, sc_map), (L["O6"]["start"] - 0.15, sc_logo)]
    chs = [c["id"] for c in TL["chapters"]]
    for n, ch in enumerate(chs[1:], 1):
        if ch != "end": s.append((CH[ch]["start"], sc_chapter(ch, n)))
    by_line = {"A1": sc_A1, "A2": sc_A2, "A3": sc_A3, "A3b": sc_A3b, "A4": sc_A4, "A5": sc_A5, "A6": sc_A6, "A7b": sc_A7b, "A8": sc_A8,
               "B1": sc_B1, "B2": sc_B2, "B4": sc_B4, "B6": sc_B6, "B8": sc_B8, "B9": sc_B9,
               "C1": sc_C1, "C2": sc_C2, "C3": sc_C3, "C3b": sc_C3b, "C4": sc_C4, "C4b": sc_C4b, "C5": sc_C5, "C5b": sc_C5b,
               "D1": sc_D1, "D2": sc_D2, "D3": sc_D3, "D4": sc_D4, "D5": sc_D5, "D6": sc_D6, "D7": sc_D7, "D8": sc_D8, "D9": sc_D9, "D10": sc_D10,
               "E1": sc_E1, "E2": sc_E, "F2": sc_F2, "F3": sc_F3, "F4": sc_end}
    for lid, fn in by_line.items(): s.append((L[lid]["start"] - 0.15, fn))
    s.append((CH["end"]["start"], sc_F1))
    return sorted(s, key=lambda x: x[0])
SCENES = scene_list()

CAP_F = None
def caption(img, t):
    global CAP_F
    if CAP_F is None: CAP_F = ImageFont.truetype(os.path.join(R.FONT_DIR, "Poppins-Bold.ttf"), 46)
    for ln in TL["lines"]:
        if ln["start"] <= t < ln["end"]:
            ct = ln["chunk_t"]; k = max([i for i, x in enumerate(ct) if x <= t] or [0])
            words = ln["chunks"][k].split()
            sp = CAP_F.getlength(" ")
            ws = [CAP_F.getlength(w) for w in words]
            tw = sum(ws) + sp * (len(words) - 1)
            d = ImageDraw.Draw(img)
            x0 = W / 2 - tw / 2; y = 1018
            d.rounded_rectangle([x0 - 26, y - 38, x0 + tw + 26, y + 38], 18, fill=(24, 24, 30))
            x = x0
            for w, wl in zip(words, ws):
                core = w.strip(".,!?;:'\"")
                col = ORANGE if (core.isupper() and len(core) > 1) else WHITE
                d.text((x, y), w, font=CAP_F, fill=col, anchor="lm")
                x += wl + sp
            return

def thumb(t): return frame(int(round(t * FPS))).resize((480, 270))

def frame(i):
    t = i / FPS
    fn = SCENES[0][1]
    for st, f in SCENES:
        if st <= t: fn = f
        else: break
    img = fn(t).final()
    caption(img, t)
    return img

if __name__ == "__main__":
    if sys.argv[1] == "still":
        frame(int(round(float(sys.argv[2]) * FPS))).save(sys.argv[3])
    elif sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[3].split(",")]
        with Pool(4) as p: ims = p.map(thumb, ts)
        cols = 4; rows = (len(ims) + cols - 1) // cols
        S = Image.new("RGB", (480 * cols, 270 * rows), "white")
        for k, im in enumerate(ims): S.paste(im, ((k % cols) * 480, (k // cols) * 270))
        S.save(sys.argv[2])
    else:
        out = sys.argv[2]; n = int(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for im in pool.imap(frame, range(n), chunksize=8):
                p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print("done", out)
