#!/usr/bin/env python3
"""ZunuTales Brain Bugs — long-form deep dive #1: The Bystander Effect (16:9, 1920x1080).
  python3 render_long01.py still 12.0 out.png
  python3 render_long01.py video build/silent.mp4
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

# ---------------------------------------------------------------- shared pieces
BACK = [(60 + i * 88, 1150, 300, c, "other") for i, c in enumerate(
    [(170, 200, 230), (240, 200, 160), (200, 230, 190), (230, 190, 220), (250, 230, 160), (180, 180, 200),
     (210, 240, 240), (240, 210, 200), (190, 210, 170), (220, 220, 240), (250, 200, 210), (200, 190, 240)])]
FRONT = [(80, 1300, 390, (200, 220, 250), "other"), (220, 1300, 400, WHITE, "zunu"), (360, 1300, 380, (245, 215, 170), "other"),
         (720, 1300, 385, (190, 235, 200), "other"), (850, 1300, 395, (235, 235, 240), "red"), (990, 1300, 380, BLUEJ, "blue"),
         (300, 1230, 340, (210, 200, 230), "other"), (780, 1230, 340, (240, 225, 190), "other")]
CROWD = BACK + FRONT[6:] + FRONT[:6]

def red_hat(c, info):
    hx, hy = info["head"]; hr = info["hr"]
    c.d.chord([*c.P(hx - hr * 1.05, hy - hr * 1.15), *c.P(hx + hr * 1.05, hy + hr * 0.6)], 180, 360, fill=REDHAT)
    c.rrect(hx - hr * 1.15, hy - hr * 0.35, hx + hr * 1.15, hy - hr * 0.12, hr * 0.1, fill=(170, 30, 30), outline=None)
    c.circle(hx, hy - hr * 1.12, hr * 0.2, fill=WHITE, outline=None)

def person(c, x, y, h, shirt, who, pose=None, face="neutral", look=(0, 0), **kw):
    info = stickman(c, x, y, h, pose, face=face, look=look, who="zunu" if who == "zunu" else "other", scarf=(who == "zunu"), shirt=shirt, **kw)
    if who == "red": red_hat(c, info)
    return info

def draw_crowd(c, faces="neutral", look_fn=None, pose_fn=None, dx=0.0):
    out = {}
    for i, (x, y, h, sh, who) in enumerate(CROWD):
        lk = look_fn(i, x) if look_fn else ((540 - x) / 540, 0.4)
        fc = faces(i, who) if callable(faces) else faces
        out[i] = person(c, x + dx, y, h, sh, who, pose_fn(i, who) if pose_fn else None, face=fc, look=lk)
    return out

def idx(who): return [i for i, p in enumerate(CROWD) if p[4] == who][0]

def downed(c, fx, fy, s, ang=90.0, torso=None, face="closed", arm_up=0.0):
    a = math.radians(ang); ta = math.radians(ang if torso is None else torso)
    def rot(px, py, aa, ox, oy): return ox + px * math.cos(aa) - py * math.sin(aa), oy + px * math.sin(aa) + py * math.cos(aa)
    w = 0.03 * s
    hip = rot(0, -0.40 * s, a, fx, fy)
    for dx in (-0.04, 0.04): c.line([rot(dx * s, 0, a, fx, fy), hip], INK, w)
    sh = rot(0, -0.32 * s, ta, *hip); head = rot(0, -0.47 * s, ta, *hip)
    nx, ny = math.cos(ta) * 0.085 * s, math.sin(ta) * 0.085 * s
    c.poly([(hip[0] - nx, hip[1] - ny), (hip[0] + nx, hip[1] + ny), (sh[0] + nx, sh[1] + ny), (sh[0] - nx, sh[1] - ny)], fill=(240, 220, 200), outline=INK, w=w * 0.8)
    for arm in (-1, 1):
        if arm == 1 and arm_up > 0:
            e = rot(0.15 * s, 0.05 * s, ta, *sh)
            c.line([rot(0.085 * s, 0.02 * s, ta, *sh), e, (e[0] + 0.25 * s * arm_up, e[1] - 0.12 * s * arm_up)], INK, w)
        else:
            c.line([rot(arm * 0.085 * s, 0.02 * s, ta, *sh), rot(arm * 0.15 * s, 0.14 * s, ta, *sh), rot(arm * 0.13 * s, 0.30 * s, ta, *sh)], INK, w)
    c.circle(head[0], head[1], 0.125 * s, fill=WHITE, outline=INK, w=w)
    for sgn in (-1, 1):
        e = rot(sgn * 0.045 * s, -0.01 * s, ta, *head)
        if face == "closed": c.line([(e[0] - 0.02 * s, e[1]), (e[0] + 0.02 * s, e[1])], INK, w * 0.5)
        else: c.circle(e[0], e[1], 0.014 * s, fill=INK, outline=None)
    return dict(head=head)

def street(c, freeze=0.0, night=0.0):
    sky = mix(SKY, (30, 36, 64), night)
    c.d.rectangle([0, 0, W * SS, H * SS], fill=sky + (255,))
    cols = [(244, 214, 180), (210, 196, 230), (245, 190, 170), (190, 220, 210), (240, 225, 160)]
    bx = -760; k = 0
    while bx < 1900:
        bw = [240, 200, 260, 200, 300][k % 5]; bh = [760, 600, 860, 660, 800][k % 5]
        c.rrect(bx, 1150 - bh, bx + bw, 1160, 6, fill=mix(cols[k % 5], (50, 60, 90), night * 0.8), outline=INK, w=6)
        for wy in range(1150 - bh + 60, 1080, 120):
            for wx in range(bx + 34, bx + bw - 50, 78):
                c.rrect(wx, wy, wx + 40, wy + 60, 6, fill=mix((170, 200, 230), (255, 214, 120), night) if (wx * 7 + wy) % 5 else mix((170, 200, 230), (40, 50, 80), night), outline=INK, w=4)
        bx += bw + 10; k += 1
    c.rrect(-900, 1150, 2000, 2000, 0, fill=mix((205, 200, 195), (70, 75, 95), night), outline=None)
    c.line([(-900, 1152), (2000, 1152)], INK, 6)
    if freeze > 0:
        def f(l): l.rrect(-900, -200, 2200, 2200, 0, fill=(120, 140, 170, 90), outline=None)
        c.overlay(f, freeze)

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

# ---------------------------------------------------------------- scenes  (each gets absolute time t)
def sc_open(t):
    c = Canvas(SKY)
    pull = ease(prog(t, T("O1", 2) - 0.6, T("O1", 2) + 0.4))
    c.cam(lerp(400, 545, pull), lerp(1200, 1000, pull), lerp(2.0, 1.0, pull))
    street(c)
    turn = ease(prog(t, T("O1", 2) - 0.2, T("O1", 2) + 0.2))
    if pull > 0.05:
        infos = draw_crowd(c, faces=lambda i, w: "wide" if turn > 0.5 else "neutral",
                           look_fn=lambda i, x: (lerp(1 if i % 2 else -1, (380 - x) / 400, turn), lerp(0, 0.6, turn)))
    fall = ease(prog(t, 0.6, 0.9))
    if t < 0.6:
        stickman(c, 380, 1330, 380, dict(la=(-20, 120), ra=(30, -10)), face="worried", who="guy", scarf=False, shirt=(240, 220, 200), sweat=t)
    else:
        downed(c, 380, 1330, 380, ang=90 * fall)
    s = ease_back(prog(t, T("O1", 2) + 0.3, T("O1", 2) + 0.6))
    if s > 0: tag(c, 545, 560, "20 WITNESSES", F(XB, 58), s=s, bg=ORANGE, col=WHITE)
    if pull > 0.05 and t >= L["O2"]["start"] - 0.2:
        for k, i in enumerate([19, 13, 9, 16, 4, 17, 0, 14, 11, 18, 7, 15]):
            b = ease_back(prog(t, L["O2"]["start"] + k * 0.12, L["O2"]["start"] + 0.25 + k * 0.12))
            hx, hy = infos[i]["head"]
            think(c, hx + 40, hy - 130, b * 1.1)
            if b > 0.9: c.text(hx + 40, hy - 130, "...", F(XB, 46), col=INK)
    return c

def sc_chorus(t):
    c = Canvas(SKY); c.cam(545, 960, lerp(1.0, 1.06, ease(prog(t, L["O3"]["start"], L["O3"]["end"]))))
    street(c, freeze=ease(prog(t, L["O3"]["start"] - 0.1, L["O3"]["start"] + 0.3)))
    infos = draw_crowd(c, look_fn=lambda i, x: (0, 0))
    downed(c, 380, 1330, 380)
    for i in [19, 13, 9, 16, 4, 17, 0, 14]:
        hx, hy = infos[i]["head"]; think(c, hx + 40, hy - 130, 1.1); c.text(hx + 40, hy - 130, "...", F(XB, 46), col=INK)
    s = ease_back(prog(t, L["O3"]["start"], L["O3"]["start"] + 0.3))
    if s > 0:
        def band(l): l.rrect(80, 500, 1010, 720, 36, fill=(255, 255, 255, 245), outline=None)
        c.overlay(band, min(1, s))
        c.text(545, 565, "\u201cSOMEONE ELSE", F(XB, max(1, 74 * s)), col=INK)
        c.text(545, 655, "WILL CALL.\u201d", F(XB, max(1, 74 * s)), col=ORANGE)
    return c

def sc_title(t):
    c = Canvas(PAPER); paper(c, (960, 540, lerp(1.0, 1.04, ease(prog(t, L["O4"]["start"], L["O4"]["end"])))))
    s = ease_back(prog(t, T("O4", 0), T("O4", 0) + 0.35))
    if s > 0:
        c.text(1050, 420, "THE BYSTANDER", F(XB, max(1, 110 * s)), col=INK)
        c.text(1050, 560, "EFFECT", F(XB, max(1, 160 * s)), col=ORANGE)
    k = ease_back(prog(t, T("O4", 2), T("O4", 2) + 0.3))
    if k > 0: tag(c, 1050, 720, "one of psychology's most famous ideas", F(BD, 40), s=k, bg=WHITE, col=INK)
    zunu(c, 330, 900, 520, dict(ra=(-130, -10)), face="smile", look=(1, -0.5))
    return c

def newspaper(c, x, y, s, headline=("38 SAW IT.", "NOBODY CALLED?"), year="1964"):
    c.rrect(x - 330 * s, y - 400 * s, x + 330 * s, y + 400 * s, 10, fill=(246, 242, 230), outline=INK, w=7)
    c.text(x, y - 330 * s, "THE MORNING PAPER", F(XB, 42 * s), col=INK)
    c.line([(x - 290 * s, y - 290 * s), (x + 290 * s, y - 290 * s)], INK, 5)
    c.text(x - 280 * s, y - 262 * s, year, F(BD, 24 * s), col=GREY, anchor="lm")
    c.text(x, y - 190 * s, headline[0], F(XB, 64 * s), col=INK)
    c.text(x, y - 110 * s, headline[1], F(XB, 64 * s), col=KETCHUP)
    for r in range(7):
        c.line([(x - 290 * s, y - 20 * s + r * 50 * s), (x + (290 - (r % 3) * 70) * s, y - 20 * s + r * 50 * s)], (190, 186, 176), 10 * s)

def sc_myth(t):
    c = Canvas(PAPER); paper(c)
    newspaper(c, 640, 560, 0.85)
    s = ease_back(prog(t, T("O5", 0) + 0.8, T("O5", 0) + 1.1))
    stamp(c, 640, 560, "NOT QUITE TRUE", s, size=70)
    k = ease_back(prog(t, T("O5", 3), T("O5", 3) + 0.3))
    if k > 0:
        c.circle(1420, 380, 110 * k, fill=SPOT, outline=INK, w=6)
        for i in range(10):
            a = math.radians(i * 36 + t * 20)
            c.line([(1420 + math.cos(a) * 140 * k, 380 + math.sin(a) * 140 * k), (1420 + math.cos(a) * 185 * k, 380 + math.sin(a) * 185 * k)], (240, 180, 60), 10)
        tag(c, 1420, 620, "THE REAL SCIENCE:", F(XB, 44), s=k, bg=WHITE, col=INK)
        tag(c, 1420, 730, "MORE HOPEFUL", F(XB, 56), s=ease_back(prog(t, T("O5", 4), T("O5", 4) + 0.3)), bg=GREEN, col=WHITE)
    return c

def sc_logo(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["O6"]["start"], L["O6"]["start"] + 0.4))
    bug_icon(c, 960, 330, max(0.01, s) * 1.6)
    c.text(960, 560, "ZUNU'S", F(XB, max(1, 80 * s)), col=INK)
    c.text(960, 680, "BRAIN BUGS", F(XB, max(1, 130 * s)), col=ORANGE)
    wave = math.sin(t * 8) * 25
    zunu(c, 1560, 960, 420, dict(ra=(-150 + wave, 20)), face="smile", look=(-1, -0.2))
    zunu(c, 360, 960, 420, dict(la=(-30, 120), ra=(30, 20)), face="smile", look=(1, -0.2), shirt=(72, 70, 130))
    return c

def sc_chapter(ch, n):
    def f(t):
        c = Canvas(NAVY); c.cam(960, 540, 1.0)
        st = CH[ch]["start"]; s = ease_back(prog(t, st + 0.1, st + 0.45))
        c.text(960, 420, f"CHAPTER {n}", F(BD, 44), col=(150, 160, 190))
        c.text(960, 540, CH[ch]["title"].upper(), F(XB, max(1, 84 * s)), col=WHITE)
        for i in range(6):
            c.circle(960 + (i - 2.5) * 50, 680, 12, fill=ORANGE if i < n else (70, 80, 110), outline=None)
        bug_icon(c, 960, 860, 0.6)
        return c
    return f

def apartment(c, x, y, cols=8, rows=5, lit=None, eyes=0.0, dark=0.0, labels=None, t=0.0):
    w = cols * 110 + 40; h = rows * 120 + 60
    c.rrect(x - w / 2, y - h, x + w / 2, y, 8, fill=(120, 90, 80), outline=INK, w=7)
    n = 0
    for r in range(rows):
        for q in range(cols):
            if n >= 38 and not (r == rows - 1 and q in (cols // 2 - 1, cols // 2)): pass
            wx = x - w / 2 + 40 + q * 110; wy = y - h + 40 + r * 120
            if r == rows - 1 and q in (cols // 2 - 1, cols // 2):
                if q == cols // 2 - 1: c.rrect(wx, wy, wx + 180, y, 6, fill=(80, 55, 45), outline=INK, w=5)
                continue
            if n < 38:
                d = dark > 0 and (n * 37) % 100 < dark * 100
                col = (60, 60, 80) if d else (255, 214, 120)
                c.rrect(wx, wy, wx + 70, wy + 80, 6, fill=col, outline=INK, w=4)
                if eyes > 0 and not d:
                    R.eye(c, wx + 22, wy + 40, 12 * eyes, 1.0, x, y)
                    R.eye(c, wx + 48, wy + 40, 12 * eyes, 1.0, x, y)
                if labels and n in labels and not d:
                    c.text(wx + 35, wy + 40, labels[n], F(XB, 40), col=KETCHUP)
            n += 1

def sc_A1(t):
    c = Canvas((30, 36, 64)); c.cam(960, 560, lerp(1.0, 1.08, ease(prog(t, L["A1"]["start"], L["A1"]["end"]))))
    c.circle(1600, 200, 70, fill=(250, 245, 215), outline=None); c.circle(1630, 180, 64, fill=(30, 36, 64), outline=None)
    c.rrect(-200, 940, 2200, 1300, 0, fill=(60, 64, 84), outline=None)
    apartment(c, 960, 940)
    c.line([(300, 940), (300, 560)], INK, 10); c.circle(300, 550, 26, fill=SPOT, outline=INK, w=5)
    def g(l): l.poly([(290, 560), (310, 560), (420, 940), (180, 940)], fill=SPOT + (60,), outline=None)
    c.overlay(g)
    s = ease_back(prog(t, L["A1"]["start"] + 0.1, L["A1"]["start"] + 0.4))
    if s > 0: tag(c, 960, 110, "NEW YORK  \u00b7  MARCH 1964", F(XB, 46), s=s, bg=PAPER, col=INK)
    k = prog(t, T("A1", -1) - 0.2, T("A1", -1) + 0.8)
    if k > 0:
        c.circle(1500, 935, 16, fill=KETCHUP, outline=INK, w=4); c.line([(1500, 950), (1500, 1000)], (60, 140, 70), 7)
        def dim(l): l.rrect(-500, -500, 2500, 2000, 0, fill=(0, 0, 0, 90), outline=None)
        c.overlay(dim, k)
    return c

def sc_A2(t):
    c = Canvas(PAPER); paper(c)
    s = ease_out(prog(t, L["A2"]["start"], L["A2"]["start"] + 0.5))
    newspaper(c, lerp(-400, 560, s), 560, 0.95)
    e = ease_back(prog(t, T("A2", 3), T("A2", 3) + 0.4))
    if e > 0:
        c.cam(960, 540, 1.0)
        c.rrect(1050, 150, 1840, 920, 12, fill=(120, 90, 80), outline=INK, w=7)
        for n in range(38):
            r, q = divmod(n, 7)
            wx, wy = 1090 + q * 106, 185 + r * 125
            c.rrect(wx, wy, wx + 80, wy + 90, 6, fill=(255, 214, 120), outline=INK, w=4)
            if prog(t, T("A2", 3) + n * 0.03, T("A2", 3) + n * 0.03 + 0.1) > 0.5:
                R.eye(c, wx + 24, wy + 45, 13, 1.0, wx + 24, wy + 90); R.eye(c, wx + 56, wy + 45, 13, 1.0, wx + 56, wy + 90)
        tag(c, 1445, 110, "38 NEIGHBORS?", F(XB, 46), s=e, bg=ORANGE, col=WHITE)
    return c

def sc_A3(t):
    c = Canvas(PAPER); paper(c, (960, 540, lerp(1.0, 1.05, ease(prog(t, L["A3"]["start"], L["A3"]["end"])))))
    c.circle(960, 560, 300, fill=(140, 200, 235), outline=INK, w=8)
    for (dx, dy, rx, ry) in [(-120, -90, 110, 70), (60, -150, 80, 50), (120, 60, 120, 90), (-80, 140, 90, 60)]:
        c.ellipse(960 + dx, 560 + dy, rx, ry, fill=(130, 200, 140), outline=None)
    f = F(XB, 34)
    spots = [(420, 250), (1500, 260), (330, 760), (1560, 760), (960, 160)]
    for k, (x, y) in enumerate(spots):
        s = ease_back(prog(t, T("A3", 1) + k * 0.25, T("A3", 1) + 0.3 + k * 0.25))
        if s > 0: bubble(c, x, y, 470, 110, "WHAT IS WRONG WITH US?", f, tail=(1 if x < 960 else -1, 1), scale=s)
    return c

def sc_A4(t):
    c = Canvas((30, 36, 64)); c.cam(960, 560, 1.0)
    c.rrect(-200, 940, 2200, 1300, 0, fill=(60, 64, 84), outline=None)
    s = ease_back(prog(t, T("A4", 0) + 0.2, T("A4", 0) + 0.5))
    dark = 0.8 * ease(prog(t, T("A4", 2), T("A4", 2) + 0.8))
    labels = {n: "?" for n in (3, 11, 20, 27, 33)} if t > T("A4", 3) else None
    apartment(c, 760, 940, dark=dark, labels=labels)
    if t > T("A4", 2) + 0.3: tag(c, 1550, 380, "MOST COULDN'T SEE", F(XB, 40), s=ease_back(prog(t, T("A4", 2) + 0.3, T("A4", 2) + 0.6)), bg=PAPER, col=INK)
    if t > T("A4", 3): tag(c, 1550, 500, "\"JUST AN ARGUMENT?\"", F(XB, 40), s=ease_back(prog(t, T("A4", 3), T("A4", 3) + 0.3)), bg=PAPER, col=INK)
    run = ease(prog(t, T("A4", 4), T("A4", 4) + 1.2))
    if t > T("A4", 4) - 0.2:
        x = lerp(740, 1240, run)
        st = math.sin(t * 16) * 25 * (1 - run)
        stickman(c, x, 1060, 300, dict(ll=(-20 + st, 10), rl=(20 - st, -10), la=(-60, 40), ra=(lerp(60, -120, run), lerp(-40, 80, run))),
                 face="worried", look=(1, 0.5), who="mira", scarf=False, shirt=(240, 200, 220))
        if run > 0.9:
            c.circle(1310, 940, 22, fill=KETCHUP, outline=None); c.circle(1340, 940, 22, fill=KETCHUP, outline=None)
            c.poly([(1288, 948), (1362, 948), (1325, 990)], fill=KETCHUP, outline=None)
            tag(c, 1550, 640, "SOPHIA FARRAR RAN TO HER", F(XB, 40), s=ease_back(prog(t, T("A4", 5), T("A4", 5) + 0.3)), bg=GREEN, col=WHITE)
    stamp(c, 760, 200, "EXAGGERATED", s, size=80)
    return c

def sc_A5(t):
    c = Canvas(PAPER); paper(c)
    newspaper(c, 760, 560, 0.95)
    s = ease_back(prog(t, T("A5", 2) + 0.5, T("A5", 2) + 0.8))
    stamp(c, 760, 600, "FLAWED", s, size=120)
    if s > 0.5: c.text(1160, 560, "\u2014 the Times itself,\n   decades later (2016)", F(CV, 64), col=INK, anchor="lm")
    return c

def scientist(c, x, y, h, look=(0, 0), face="neutral", pose=None, name=None):
    info = stickman(c, x, y, h, pose, face=face, look=look, who="other", scarf=False, shirt=(250, 250, 250))
    hx, hy = info["head"]; u = info["u"]
    for s in (-1, 1): c.circle(hx + s * 0.045 * u, hy - 0.01 * u, 0.03 * u, fill=None, outline=INK, w=0.008 * u)
    c.line([(hx - 0.015 * u, hy - 0.01 * u), (hx + 0.015 * u, hy - 0.01 * u)], INK, 0.008 * u)
    if name: c.text(x, y + 40, name, F(BD, 32), col=GREY)
    return info

def sc_A6(t):
    c = Canvas(PAPER); paper(c)
    c.rrect(560, 140, 1620, 640, 16, fill=(40, 70, 60), outline=(140, 100, 70), w=16)
    k = prog(t, T("A6", 3), T("A6", 3) + 1.6)
    txt = "DOES A CROWD CHANGE WHAT WE DO?"
    n = int(len(txt) * k)
    if n > 0:
        c.text(1090, 330, txt[:min(n, 13)], F(CV, 90), col=WHITE)
        if n > 13: c.text(1090, 460, txt[13:n], F(CV, 90), col=WHITE)
    scientist(c, 360, 1000, 420, look=(1, -0.6), face="neutral", pose=dict(ra=(-140, -20)), name="Darley")
    scientist(c, 1760, 1000, 420, look=(-1, -0.6), face="smile", name="Latan\u00e9")
    return c

def booths(c, t, active=None, wave=0.0, recording=0.0):
    for i in range(5):
        x = 260 + i * 350
        hl = active is not None and i == active
        c.rrect(x - 150, 380, x + 150, 960, 10, fill=(255, 245, 220) if hl else (230, 228, 222), outline=INK, w=7)
        info = stickman(c, x, 920, 380, dict(la=(-20, 120), ra=(20, -120)), face="wide" if (wave > 0 and hl) else "neutral",
                        look=(0, -0.5), who="zunu" if hl else "other", scarf=hl, shirt=WHITE if hl else (220, 225, 240))
        hx, hy = info["head"]; u = info["u"]
        c.arc(hx, hy, 0.15 * u, 200, 340, INK, 8)
        c.circle(hx - 0.15 * u, hy, 0.035 * u, fill=INK, outline=None); c.circle(hx + 0.15 * u, hy, 0.035 * u, fill=INK, outline=None)
    c.rrect(860, 150, 1060, 270, 20, fill=(90, 90, 100), outline=INK, w=6)
    for k in range(6): c.circle(900 + k * 24, 210, 7, fill=(40, 40, 50), outline=None)
    if wave > 0:
        for k in range(4):
            a = ((t * 1.2) + k / 4) % 1
            pts = [(1080 + a * 300 + j * 20, 210 + (30 if j % 2 else -30) * (1 - a)) for j in range(6)]
            c.line(pts, mix(KETCHUP, PAPER, a), 7)
            pts = [(840 - a * 300 - j * 20, 210 + (30 if j % 2 else -30) * (1 - a)) for j in range(6)]
            c.line(pts, mix(KETCHUP, PAPER, a), 7)
    if recording > 0: tag(c, 960, 320, "(ONLY A RECORDING)", F(XB, 34), s=recording, bg=WHITE, col=INK)

def sc_B1(t):
    c = Canvas(PAPER); paper(c, (960, 540, 1.0))
    s = ease_back(prog(t, L["B1"]["start"], L["B1"]["start"] + 0.4))
    if s > 0: tag(c, 300, 80, "1968  \u00b7  THE INTERCOM STUDY", F(XB, 36), s=s, bg=ORANGE, col=WHITE)
    act = 2 if t > T("B1", 3) else None
    booths(c, t, active=act)
    source(c, "Darley & Latan\u00e9 (1968), J. Personality & Social Psychology")
    return c

def sc_B2(t):
    c = Canvas(PAPER); paper(c, (960, 540, lerp(1.0, 1.06, ease(prog(t, L["B2"]["start"], L["B2"]["end"])))))
    booths(c, t, active=2, wave=1.0 if t > T("B2", 1) - 0.3 else 0.0, recording=ease_back(prog(t, T("B2", 3), T("B2", 3) + 0.3)))
    source(c, "Darley & Latan\u00e9 (1968), J. Personality & Social Psychology")
    return c

def sc_B3(t):
    c = Canvas(PAPER); paper(c)
    heading(c, "WENT FOR HELP WITHIN A MINUTE", "approximate, from the original study", s=ease_back(prog(t, L["B3"]["start"], L["B3"]["start"] + 0.3)), y=110)
    k1 = prog(t, T("B3", 2), T("B3", 2) + 0.8); k2 = prog(t, T("B4", 2), T("B4", 2) + 0.8)
    bars(c, [("THOUGHT THEY WERE ALONE", 85, k1, GREEN), ("THOUGHT 4 OTHERS COULD HEAR", 31, k2, KETCHUP)], x0=760, y0=380, w=820, gap=250)
    stickman(c, 330, 520, 230, None, face="wide", look=(1, 0), who="other", scarf=False, shirt=(220, 225, 240))
    for j in range(5):
        stickman(c, 170 + j * 80, 790, 180, None, face="neutral", look=((-1) ** j, 0), who="other", scarf=False, shirt=(220, 225, 240))
    b = ease_back(prog(t, L["B5"]["start"] + 0.2, L["B5"]["start"] + 0.5)) if "B5" in L else 0
    if b > 0 and t >= L["B5"]["start"]:
        def band(l): l.rrect(260, 880, 1660, 990, 30, fill=(30, 30, 36, 235), outline=None)
        c.overlay(band, min(1, b))
        c.text(960, 935, "ONLY DIFFERENCE: HOW MANY OTHERS THEY THOUGHT WERE THERE", F(XB, 36), col=WHITE)
    source(c, "Darley & Latan\u00e9 (1968)")
    return c

def smoke(c, x, y, k, t):
    if k <= 0: return
    def f(l):
        for i in range(14):
            a = i * 1.7 + t * 0.4
            r = 80 + 260 * k * ((i % 5) / 5 + 0.4)
            l.circle(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.35 + 80 * k, 90 + 120 * k, fill=(200, 200, 205, 150), outline=None)
    c.overlay(f, min(1, k * 1.2))

def sc_B6(t):
    c = Canvas((236, 232, 222)); paper(c, (960, 540, 1.0))
    alone = t < L["B7"]["start"]
    c.rrect(1700, 120, 1860, 200, 8, fill=(180, 180, 190), outline=INK, w=5)
    for k in range(5): c.line([(1720, 135 + k * 14), (1840, 135 + k * 14)], INK, 3)
    sk = prog(t, (L["B6"]["start"] if alone else L["B7"]["start"]) + 0.3, (L["B6"]["start"] if alone else L["B7"]["start"]) + 5.0)
    def desk(x):
        c.rrect(x - 120, 840, x + 120, 870, 6, fill=(185, 140, 100), outline=INK, w=5)
        c.rrect(x - 50, 815, x + 40, 840, 3, fill=WHITE, outline=INK, w=3)
    if alone:
        desk(700)
        up = t > T("B6", 2)
        stickman(c, 700, 1000, 380, dict(ra=(-160, 10)) if up else dict(la=(-20, 110), ra=(20, -110)), face="wide" if up else "neutral",
                 look=(1, -1) if up else (0, 1), who="other", scarf=False, shirt=(220, 225, 240))
        if up: c.text(830, 560, "!", F(XB, 100), col=ORANGE)
    else:
        for j, x in enumerate((480, 760, 1040)):
            desk(x)
            stickman(c, x, 1000, 380, dict(la=(-20, 110), ra=(20, -110)), face="smile" if j != 1 else "worried",
                     look=(0, 1) if j != 1 else ((-1) ** int(t * 1.5), 0), who="other", scarf=False, shirt=(220, 225, 240) if j == 1 else (200, 200, 210))
        if t > L["B7"]["start"] + 1.0:
            for x in (480, 1040): c.text(x, 520, "calm on purpose", F(CV, 40), col=GREY)
    smoke(c, 1600, 250, sk, t)
    k1 = prog(t, T("B6", 3), T("B6", 3) + 0.8); k2 = prog(t, T("B7", 2), T("B7", 2) + 0.8)
    bars(c, [("ALONE", 75, k1, GREEN), ("WITH 2 CALM STRANGERS", 10, k2, KETCHUP)], x0=1220, y0=560, w=420, h=70, gap=190)
    source(c, "Latan\u00e9 & Darley (1968), smoke study \u2014 approximate figures")
    return c

def sc_C1(t):
    c = Canvas(NAVY); c.cam(960, 540, 1.0)
    s = ease_back(prog(t, L["C1"]["start"], L["C1"]["start"] + 0.4))
    c.text(960, 300, "3 HIDDEN FORCES", F(XB, max(1, 110 * s)), col=WHITE)
    for i in range(3):
        k = ease_back(prog(t, T("C1", 1) + i * 0.25, T("C1", 1) + 0.3 + i * 0.25))
        if k > 0:
            c.circle(560 + i * 400, 620, 110 * k, fill=ORANGE, outline=WHITE, w=6)
            c.text(560 + i * 400, 622, str(i + 1), F(XB, max(1, 110 * k)), col=WHITE)
    return c

def force_head(c, n, txt, s=1.0):
    tag(c, 960, 90, f"{n}  \u00b7  {txt}", F(XB, 50), s=s, bg=ORANGE, col=WHITE)

def sc_C2(t):
    c = Canvas(PAPER); paper(c)
    force_head(c, 1, "DIFFUSION OF RESPONSIBILITY", ease_back(prog(t, L["C2"]["start"], L["C2"]["start"] + 0.3)))
    n = 1 + int(19 * ease(prog(t, T("C2", 4), T("C2", 6))))
    cx, cy, r = 760, 590, 300
    for i in range(n):
        a0 = -90 + 360 * i / n; a1 = -90 + 360 * (i + 1) / n
        X, Y = c.P(cx, cy); RR = r * SS
        c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], a0, a1, fill=ORANGE if i == 0 else (232, 228, 220), outline=INK, width=c.L(5))
    for i in range(n):
        a = math.radians(-90 + 360 * i / 20)
        ex, ey = cx + math.cos(a) * (r + 80), cy + math.sin(a) * (r + 80)
        R.eye(c, ex, ey, 30, 1.0, cx, cy)
    c.text(1450, 470, "FEELS LIKE MY JOB:", F(XB, 52), col=INK)
    c.text(1450, 600, f"{100 / n:.0f}%", F(XB, 130), col=ORANGE)
    if t > T("C2", 7): c.text(1450, 760, "\u2026until it's nobody's job.", F(CV, 64), col=INK)
    c.text(1450, 950, "(an illustration, not a measurement)", F(CV, 40), col=GREY)
    return c

def sc_C3(t):
    c = Canvas(PAPER); paper(c)
    force_head(c, 2, "PLURALISTIC IGNORANCE", ease_back(prog(t, L["C3"]["start"], L["C3"]["start"] + 0.3)))
    reveal = ease(prog(t, L["C4"]["start"] + 0.3, L["C4"]["start"] + 0.9))
    for j in range(5):
        x = 360 + j * 300
        glance = (-1) ** (int(t * 1.6) + j) if T("C3", 2) < t < T("C3", 4) else 0
        info = stickman(c, x, 980, 460, None, face="worried" if reveal > 0.5 else "smile", look=(glance, 0),
                        who="zunu" if j == 2 else "other", scarf=(j == 2), shirt=WHITE if j == 2 else (215, 220, 235), sweat=reveal * ((t * 0.8 + j * 0.2) % 1))
        hx, hy = info["head"]; u = info["u"]
        if reveal < 1:
            oy = -reveal * 0.35 * u
            c.ellipse(hx, hy + oy, 0.12 * u, 0.115 * u, fill=(250, 240, 200), outline=INK, w=5)
            c.arc(hx, hy + oy - 0.01 * u, 0.04 * u, 20, 160, INK, 5)
            for s in (-1, 1): c.circle(hx + s * 0.045 * u, hy + oy - 0.02 * u, 0.012 * u, fill=INK, outline=None)
            if reveal > 0: c.line([(hx, hy + oy - 0.115 * u), (hx, hy + oy - 0.2 * u)], INK, 4)
        if t > T("C3", 5) and reveal == 0:
            c.text(x, hy - 0.28 * u, "seems fine", F(CV, 50), col=GREY)
    if reveal > 0.5: tag(c, 960, 260, "EVERYONE IS FAKING CALM", F(XB, 54), s=ease_back(prog(t, L["C4"]["start"] + 0.6, L["C4"]["start"] + 0.9)), bg=INK, col=WHITE)
    return c

def sc_C5(t):
    c = Canvas((40, 40, 56)); c.cam(960, 560, lerp(1.0, 1.08, ease(prog(t, L["C5"]["start"], L["C5"]["end"]))))
    spotlight(c, 960, -100, 960, 1000, 300, 0.85)
    force_head(c, 3, "FEAR OF EMBARRASSMENT", ease_back(prog(t, L["C5"]["start"], L["C5"]["start"] + 0.3)))
    info = zunu(c, 960, 1000, 560, dict(la=(-40, 130), ra=(40, -130)), face="wobbly", look=(0, 0.3), sweat=(t * 0.7) % 1)
    hx, hy = info["head"]; u = info["u"]
    for s in (-1, 1): c.ellipse(hx + s * 0.075 * u, hy + 0.035 * u, 0.028 * u, 0.014 * u, fill=(255, 150, 150), outline=None)
    for k, (x, y) in enumerate([(250, 300), (1670, 300), (200, 700), (1720, 700), (420, 520), (1500, 520)]):
        e = prog(t, T("C5", 1) + k * 0.1, T("C5", 1) + 0.2 + k * 0.1)
        if e > 0: R.eye(c, x, y, 60, e, hx, hy)
    f = F(XB, 40)
    if t > T("C5", 2): think(c, 1300, 230, ease_back(prog(t, T("C5", 2), T("C5", 2) + 0.3)), "WHAT IF I'M WRONG?", f)
    if t > T("C5", 3): think(c, 620, 230, ease_back(prog(t, T("C5", 3), T("C5", 3) + 0.3)), "A SCENE FOR NOTHING?", f)
    return c

STEPS = ["NOTICE", "IT'S AN EMERGENCY", "IT'S MY JOB", "KNOW WHAT TO DO", "DO IT"]
def sc_C6(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["C6"]["start"], L["C6"]["start"] + 0.3))
    if s > 0: c.text(960, 90, "HELPING = 5 STEPS", F(XB, max(1, 64 * s)), col=INK)
    c.text(960, 150, "Latan\u00e9 & Darley's decision model", F(CV, 44), col=GREY)
    trip = prog(t, L["C7"]["start"], L["C7"]["start"] + 1.2)
    lvl = 0
    for i in range(5):
        x0 = 220 + i * 300; y0 = 960 - i * 140
        on = t > T("C6", [2, 3, 4, 5, 7][i])
        if on: lvl = i + 1
        c.rrect(x0, y0, x0 + 300, 1080, 6, fill=ORANGE if on else (232, 228, 220), outline=INK, w=6)
        c.text(x0 + 150, y0 + 50, STEPS[i], F(XB, 23), col=WHITE if on else GREY)
        if trip > 0: cross(c, x0 + 150, y0 - 70, 50, clamp(trip * 5 - i * 0.8))
    if trip <= 0:
        step = lvl - 1
        zx = 220 + max(0, step) * 300 + 150; zy = 960 - max(0, step) * 140
        if lvl == 0: zx, zy = 120, 1080
        zunu(c, zx, zy, 300, dict(ra=(-150, 20)) if lvl == 5 else None, face="smile", look=(1, -0.3))
    else:
        zunu(c, 120, 1080, 300, dict(la=(-60, 40), ra=(60, -40)), face="wobbly", look=(0, 0.5), tilt=0.4)
        tag(c, 960, 260, "A CROWD CAN TRIP EVERY STEP", F(XB, 48), s=ease_back(prog(t, L["C7"]["start"] + 0.2, L["C7"]["start"] + 0.5)), bg=KETCHUP, col=WHITE)
    return c

def sc_D1(t):
    c = Canvas((16, 18, 30)); c.cam(960, 540, lerp(1.1, 1.0, ease(prog(t, L["D1"]["start"], L["D1"]["end"]))))
    spotlight(c, 960, -100, 960, 900, 360, 0.6 * ease(prog(t, L["D1"]["start"], L["D1"]["start"] + 0.3)))
    s = ease_back(prog(t, L["D1"]["start"] + 0.2, L["D1"]["start"] + 0.6))
    c.text(960, 470, "PLOT", F(XB, max(1, 150 * s)), col=WHITE)
    c.text(960, 640, "TWIST", F(XB, max(1, 190 * s)), col=ORANGE)
    return c

def sc_D2(t):
    c = Canvas(PAPER); paper(c)
    for i in range(12):
        k = prog(t, L["D2"]["start"] + i * 0.08, L["D2"]["start"] + 0.2 + i * 0.08)
        if k > 0: c.rrect(260 + i * 4, 820 - i * 36, 640 + i * 4, 860 - i * 36, 4, fill=WHITE, outline=INK, w=4)
    c.text(450, 960, "100+ STUDIES COMBINED", F(XB, 44), col=INK)
    c.text(450, 330, "2011", F(XB, 60), col=ORANGE)
    g = ease_back(prog(t, T("D2", 3), T("D2", 3) + 0.4))
    if g > 0:
        cx, cy = 1300, 640
        X, Y = c.P(cx, cy); RR = 300 * SS
        c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], 180, 270, fill=(120, 200, 140), outline=INK, width=c.L(6))
        c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], 270, 360, fill=(240, 120, 110), outline=INK, width=c.L(6))
        c.text(cx - 200, cy + 50, "subtle", F(BD, 34), col=INK); c.text(cx + 200, cy + 50, "obvious", F(BD, 34), col=INK)
        c.text(cx, cy - 340, "HOW OBVIOUS IS THE DANGER?", F(XB, 40), col=INK)
        a = math.radians(lerp(200, 330, ease(prog(t, T("D2", 4), T("D2", 4) + 1.5))))
        c.line([(cx, cy), (cx + math.cos(a) * 250, cy + math.sin(a) * 250)], INK, 12)
        c.circle(cx, cy, 24, fill=INK, outline=None)
        w = ease_back(prog(t, T("D2", 5), T("D2", 5) + 0.3))
        if w > 0: tag(c, cx, cy + 170, "BYSTANDER EFFECT GETS WEAKER", F(XB, 40), s=w, bg=GREEN, col=WHITE)
    source(c, "Fischer et al. (2011), Psychological Bulletin \u2014 meta-analysis")
    return c

def sc_D3(t):
    c = Canvas(NAVY); c.cam(960, 540, lerp(1.0, 1.03, ease(prog(t, L["D3"]["start"], L["D4"]["end"]))))
    s = ease_back(prog(t, T("D3", 1), T("D3", 1) + 0.3))
    if s > 0: c.text(960, 80, "REAL SECURITY CAMERAS", F(XB, max(1, 56 * s)), col=WHITE)
    cities = ["LANCASTER, UK", "AMSTERDAM", "CAPE TOWN"]
    for k in range(9):
        col, row = k % 3, k // 3
        x0, y0 = 180 + col * 540, 200 + row * 220
        on = prog(t, T("D3", 2) + k * 0.1, T("D3", 2) + 0.2 + k * 0.1)
        if on <= 0: continue
        helped = k != 4 and t > L["D4"]["start"] + 0.2 + (k if k < 4 else k - 1) * 0.18
        c.rrect(x0, y0, x0 + 480, y0 + 190, 14, fill=(40, 120, 80) if helped else (70, 80, 100), outline=(150, 160, 180), w=6)
        c.text(x0 + 30, y0 + 28, "REC", F(BD, 22), col=KETCHUP, anchor="lm")
        stickman(c, x0 + 190, y0 + 170, 110, dict(la=(-80, 0), ra=(80, 0)) if helped else None, face="neutral", who="other", scarf=False, shirt=(220, 220, 230), line_col=(230, 230, 240))
        stickman(c, x0 + 260, y0 + 170, 110, None, face="neutral", who="other", scarf=False, shirt=(200, 200, 210), line_col=(230, 230, 240))
        if helped: check(c, x0 + 400, y0 + 95, 50, col=(120, 255, 160))
    for i, cty in enumerate(cities):
        if t > T("D3", 5): c.text(420 + i * 540, 880, cty, F(XB, 34), col=(200, 210, 230))
    if t > T("D3", 3): c.text(960, 950, "219 REAL PUBLIC FIGHTS & ARGUMENTS", F(BD, 36), col=(170, 180, 200))
    n = ease_back(prog(t, T("D4", 1), T("D4", 1) + 0.3))
    if n > 0:
        def band(l): l.rrect(460, 440, 1460, 600, 30, fill=(255, 255, 255, 240), outline=None)
        c.overlay(band, min(1, n))
        c.text(960, 520, "SOMEONE STEPPED IN: ~9 IN 10", F(XB, max(1, 60 * n)), col=GREEN)
    source(c, "Philpot et al. (2020), American Psychologist")
    return c

def sc_D5(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["D5"]["start"], L["D5"]["start"] + 0.3))
    if s > 0: c.text(960, 100, "HOW CAN BOTH BE TRUE?", F(XB, max(1, 64 * s)), col=INK)
    one = t > T("D5", 5)
    for i in range(20):
        r, q = divmod(i, 10)
        x, y = 330 + q * 140, 420 + r * 260
        k = prog(t, T("D5", 1) + i * 0.04, T("D5", 1) + 0.15 + i * 0.04)
        if k <= 0: continue
        hero = one and i == 13
        if hero:
            def g(l): l.circle(x, y - 60, 120, fill=SPOT + (140,), outline=None)
            c.overlay(g)
        stickman(c, x, y + 70, 200, dict(ra=(-150, 10)) if hero else None, face="smile" if hero else "neutral", look=(0, 0),
                 who="other", scarf=False, shirt=GREEN if hero else (215, 220, 235))
        if T("D5", 3) < t and not hero: c.text(x, y - 125, "less likely", F(CV, 36), col=GREY)
    if one: tag(c, 960, 850, "IT ONLY TAKES ONE", F(XB, 60), s=ease_back(prog(t, T("D5", 5), T("D5", 5) + 0.3)), bg=GREEN, col=WHITE)
    return c

def sc_D6(t):
    c = Canvas(SKY); c.cam(545, 960, 1.0)
    street(c)
    crack = prog(t, T("D6", 2), T("D6", 2) + 0.6)
    melt = ease(prog(t, T("D6", 2) + 0.4, T("D6", 2) + 1.2))
    draw_crowd(c, faces="smile" if melt > 0.5 else "neutral")
    downed(c, 380, 1330, 380)
    if melt < 1:
        def ice(l): l.rrect(-60, 560, 1150, 1360, 30, fill=ICE + (150,), outline=None)
        c.overlay(ice, 1 - melt)
        if crack > 0:
            pts = [(545, 560)]
            for k in range(8): pts.append((545 + ((-1) ** k) * 40 * k, 560 + 100 * k * crack))
            c.line(pts, WHITE, 10)
    s = ease_back(prog(t, T("D6", 1), T("D6", 1) + 0.3))
    if s > 0 and melt < 0.8: tag(c, 545, 480, "THE FREEZE", F(XB, 60), s=s, bg=INK, col=WHITE)
    if melt > 0.8: tag(c, 545, 480, "CAN BE BROKEN", F(XB, 60), s=1, bg=GREEN, col=WHITE)
    return c

FIX = ["NOT SURE? TREAT IT AS REAL", "TAKE THE JOB, OUT LOUD", "ONE PERSON, ONE TASK", "SAY WHERE YOU ARE FIRST"]
def checklist(c, t, upto):
    c.rrect(40, 140, 760, 1000, 30, fill=WHITE, outline=INK, w=7)
    c.text(400, 210, "BREAK THE FREEZE", F(XB, 52), col=ORANGE)
    for i in range(upto):
        lid = ["E2", "E3", "E4", "E5"][i]
        k = ease_back(prog(t, L[lid]["start"], L[lid]["start"] + 0.3))
        y = 330 + i * 160
        c.circle(120, y, 38 * k + 1, fill=ORANGE, outline=INK, w=5)
        c.text(120, y, str(i + 1), F(XB, max(1, 44 * k)), col=WHITE)
        c.text(185, y, FIX[i], F(XB, 32), col=INK if i == upto - 1 else GREY, anchor="lm")

def sc_E1(t):
    c = Canvas(NAVY); c.cam(960, 540, 1.0)
    s = ease_back(prog(t, L["E1"]["start"], L["E1"]["start"] + 0.35))
    c.text(960, 470, "HOW TO", F(XB, max(1, 90 * s)), col=WHITE)
    c.text(960, 610, "BREAK THE FREEZE", F(XB, max(1, 120 * s)), col=ORANGE)
    return c

def sc_E(t):
    c = Canvas(PAPER); paper(c)
    cur = 1 if t < L["E3"]["start"] - 0.2 else 2 if t < L["E4"]["start"] - 0.2 else 3 if t < L["E5"]["start"] - 0.2 else 4
    checklist(c, t, cur)
    c2x = 1340
    if cur == 1:
        walk = ease(prog(t, L["E2"]["start"] + 0.3, T("E2", 2)))
        downed(c, 1180, 1000, 360)
        st = math.sin(t * 10) * 20 * (1 - walk)
        pz = dict(ll=(-15 + st, 5), rl=(15 - st, -5))
        if walk >= 1: pz["la"] = (-60, 30)
        info = zunu(c, lerp(1800, 1640, walk), 1000, 400, pz, face="worried", look=(-1, 0.6))
        if walk >= 1: bubble(c, 1600, 420, 420, 120, "ARE YOU OKAY?", F(XB, 44), tail=(0, 1), scale=ease_back(prog(t, T("E2", 2), T("E2", 2) + 0.3)))
        if t > T("E2", 3): tag(c, c2x, 160, "CHECKING IS CHEAP", F(XB, 40), s=ease_back(prog(t, T("E2", 3), T("E2", 3) + 0.3)), bg=GREEN, col=WHITE)
    elif cur == 2:
        info = zunu(c, 1340, 1000, 460, dict(ra=(-20, -150), la=(-150, 30)), face="smile", look=(0.5, -0.2))
        hx, hy = info["hands"]["r"]
        c.rrect(hx - 20, hy - 50, hx + 20, hy + 15, 8, fill=(90, 110, 150), outline=INK, w=4)
        b = ease_back(prog(t, T("E3", 4), T("E3", 4) + 0.3))
        if b > 0: bubble(c, 1340, 300, 760, 130, "I'M CALLING AN AMBULANCE!", F(XB, 46), tail=(0, 1), scale=b)
        if t > T("E3", 5): tag(c, 1340, 130, "THE WAITING ENDS", F(XB, 40), s=ease_back(prog(t, T("E3", 5), T("E3", 5) + 0.3)), bg=GREEN, col=WHITE)
    elif cur == 3:
        no = ease_back(prog(t, L["E4"]["start"] + 0.2, L["E4"]["start"] + 0.5)) * (1 - prog(t, T("E4", 3) - 0.2, T("E4", 3)))
        if no > 0:
            bubble(c, 1340, 300, 640, 130, "\"SOMEBODY HELP!\"", F(XB, 50), tail=(0, 1), scale=no)
            cross(c, 1340, 300, 90, prog(t, L["E4"]["start"] + 0.6, L["E4"]["start"] + 1.0))
        pt = ease_back(prog(t, T("E4", 3), T("E4", 3) + 0.3)) if t < T("E4", 8) else 1.0
        zunu(c, 980, 1000, 400, dict(ra=(lerp(20, 100, pt), -10)), face="smile", look=(1, 0))
        ri = stickman(c, 1430, 1000, 400, dict(ra=(-20, -150)) if t > T("E4", 7) else None, face="wide" if t > T("E4", 6) else "neutral", look=(-1, 0), who="other", scarf=False, shirt=(235, 235, 240))
        red_hat(c, ri)
        bj = stickman(c, 1730, 1000, 390, None, face="wide" if t > T("E4", 9) else "neutral", look=(-1, 0), who="other", scarf=False, shirt=BLUEJ)
        if t > T("E4", 7): tag(c, 1430, 450, "CALL", F(XB, 44), s=ease_back(prog(t, T("E4", 7), T("E4", 7) + 0.3)), bg=REDHAT, col=WHITE)
        if t > T("E4", 10): tag(c, 1730, 450, "FIRST AID KIT", F(XB, 36), s=ease_back(prog(t, T("E4", 10), T("E4", 10) + 0.3)), bg=BLUEJ, col=WHITE)
    else:
        c.rrect(1150, 200, 1530, 960, 50, fill=(40, 44, 60), outline=INK, w=8)
        c.rrect(1180, 260, 1500, 900, 20, fill=(220, 236, 225), outline=None)
        for k in range(5): c.line([(1180, 330 + k * 130), (1500, 300 + k * 120)], (190, 210, 195), 14)
        p = ease_back(prog(t, T("E5", 2), T("E5", 2) + 0.4))
        if p > 0:
            c.circle(1340, 520 - 30 * p, 60 * p, fill=KETCHUP, outline=INK, w=5)
            c.poly([(1290, 540), (1390, 540), (1340, 640)], fill=KETCHUP, outline=None)
            c.circle(1340, 500, 22 * p, fill=WHITE, outline=None)
        if t > T("E5", 2): tag(c, 1340, 140, "WHERE FIRST", F(XB, 44), s=ease_back(prog(t, T("E5", 2), T("E5", 2) + 0.3)), bg=ORANGE, col=WHITE)
        zunu(c, 1740, 1000, 400, dict(la=(-30, -150)), face="smile", look=(-1, -0.2))
    return c

def sc_E6(t):
    c = Canvas(SKY); c.cam(lerp(545, 760, ease(prog(t, T("E6", 3), T("E6", 4)))), 1000, lerp(1.0, 1.35, ease(prog(t, T("E6", 3), T("E6", 4)))))
    street(c)
    look_one = t > T("E6", 3)
    infos = draw_crowd(c, faces=lambda i, w: "wide" if (w == "blue" and t > T("E6", 5)) else "neutral",
                       look_fn=lambda i, x: (-1, 0.5) if CROWD[i][4] == "blue" and look_one else ((380 - x) / 400, 0.6))
    downed(c, 380, 1330, 380, torso=lerp(90, 55, ease(prog(t, T("E6", 2), T("E6", 2) + 0.6))), face="open", arm_up=ease(prog(t, T("E6", 4), T("E6", 4) + 0.4)))
    s = ease_back(prog(t, L["E6"]["start"] + 0.2, L["E6"]["start"] + 0.5))
    if t > T("E6", 5):
        bi = idx("blue"); bh = infos[bi]["head"]
        bubble(c, 700, 790, 520, 120, "YOU. PLEASE HELP ME.", F(XB, 42), tail=(-1, 1), scale=ease_back(prog(t, T("E6", 5), T("E6", 5) + 0.3)))
        spotlight(c, bh[0], 300, bh[0], 1300, 110, 0.35)
    c.cam(960, 540, 1.0)
    if s > 0 and t < T("E6", 5): tag(c, 960, 110, "IF YOU NEED HELP", F(XB, 50), s=s, bg=INK, col=WHITE)
    return c

def sc_F1(t):
    c = Canvas(SKY); c.cam(545, 960, lerp(1.0, 1.05, ease(prog(t, L["F1"]["start"], L["F1"]["end"]))))
    street(c, freeze=0.6)
    infos = draw_crowd(c, faces=lambda i, w: "worried" if t > T("F1", 3) else "neutral")
    downed(c, 380, 1330, 380)
    for i in [19, 13, 9, 16, 4, 17, 0, 14]:
        hx, hy = infos[i]["head"]
        w = t > T("F1", 4)
        think(c, hx + 40, hy - 130, 1.1, "WAITING" if w else "", F(XB, 22) if w else None)
        if not w: c.text(hx + 40, hy - 130, "...", F(XB, 46), col=INK)
    if t > T("F1", 3): tag(c, 545, 470, "NOT HEARTLESS. WAITING.", F(XB, 50), s=ease_back(prog(t, T("F1", 3), T("F1", 3) + 0.3)), bg=INK, col=WHITE)
    return c

def sc_F2(t):
    c = Canvas(SKY)
    st = L["F2"]["start"]
    c.cam(lerp(420, 545, ease(prog(t, st, st + 4))), 960, lerp(1.4, 1.0, ease(prog(t, st, st + 4))))
    street(c)
    gather = ease(prog(t, st + 1.2, st + 3.0))
    pt = ease_back(prog(t, st, st + 0.3)) * (1 - gather)
    for i, (x, y, h, sh, who) in enumerate(CROWD):
        tx = lerp(x, 545 + (x - 545) * 0.8, gather)
        pose = dict(ra=(lerp(20, 100, pt), -10)) if who == "zunu" else (dict(ra=(-20, -150)) if who == "red" else None)
        person(c, tx, y, h, sh, who, pose, face="smile" if gather > 0.3 or who == "zunu" else "neutral", look=((380 - tx) / 400, 0.6))
    sit = ease(prog(t, st + 0.8, st + 2.0))
    downed(c, 330, 1330, 380, 90, torso=lerp(90, 20, sit), face="open" if sit > 0.8 else "closed")
    s = ease_back(prog(t, st + 0.05, st + 0.4))
    c.cam(960, 540, 1.0)
    if s > 0: tag(c, 960, 110, "BE THE ONE WHO POINTS.", F(XB, 62), s=s, bg=ORANGE, col=WHITE)
    return c

def sc_end(t):
    c = Canvas(PAPER); paper(c)
    s = ease_back(prog(t, L["F3"]["start"], L["F3"]["start"] + 0.4))
    bug_icon(c, 960, 170, 0.8)
    c.text(960, 300, "ZUNU'S BRAIN BUGS", F(XB, max(1, 80 * s)), col=INK)
    # space kept clear for YouTube end-screen elements (video + subscribe)
    k = ease(prog(t, END - 0.5, END + 0.5))
    if k > 0:
        def frm(l):
            l.rrect(180, 420, 980, 870, 24, fill=(255, 255, 255, 160), outline=None)
            l.circle(1430, 645, 190, fill=(255, 255, 255, 160), outline=None)
        c.overlay(frm, k)
        c.text(580, 400, "WATCH NEXT", F(XB, 40), col=GREY, anchor="ms")
        c.text(1430, 400, "SUBSCRIBE", F(XB, 40), col=GREY, anchor="ms")
    wave = math.sin(t * 7) * 25
    zunu(c, 1760, 1000, 300, dict(ra=(-150 + wave, 20)), face="smile", look=(-1, -0.2))
    c.text(960, 920, "tiny stories, big truths", F(CV, 56), col=ORANGE)
    return c

# timeline of scenes: (start_time, fn)
def scene_list():
    s = [(0.0, sc_open), (L["O3"]["start"] - 0.15, sc_chorus), (L["O4"]["start"] - 0.15, sc_title), (L["O5"]["start"] - 0.15, sc_myth),
         (L["O6"]["start"] - 0.15, sc_logo)]
    chs = [c["id"] for c in TL["chapters"]]
    for n, ch in enumerate(chs[1:], 1):
        if ch != "end": s.append((CH[ch]["start"], sc_chapter(ch, n)))
    s += [(L["A1"]["start"] - 0.15, sc_A1), (L["A2"]["start"] - 0.15, sc_A2), (L["A3"]["start"] - 0.15, sc_A3), (L["A4"]["start"] - 0.15, sc_A4),
          (L["A5"]["start"] - 0.15, sc_A5), (L["A6"]["start"] - 0.15, sc_A6),
          (L["B1"]["start"] - 0.15, sc_B1), (L["B2"]["start"] - 0.15, sc_B2), (L["B3"]["start"] - 0.15, sc_B3), (L["B6"]["start"] - 0.15, sc_B6),
          (L["C1"]["start"] - 0.15, sc_C1), (L["C2"]["start"] - 0.15, sc_C2), (L["C3"]["start"] - 0.15, sc_C3), (L["C5"]["start"] - 0.15, sc_C5),
          (L["C6"]["start"] - 0.15, sc_C6),
          (L["D1"]["start"] - 0.15, sc_D1), (L["D2"]["start"] - 0.15, sc_D2), (L["D3"]["start"] - 0.15, sc_D3), (L["D5"]["start"] - 0.15, sc_D5),
          (L["D6"]["start"] - 0.15, sc_D6),
          (L["E1"]["start"] - 0.15, sc_E1), (L["E2"]["start"] - 0.15, sc_E), (L["E6"]["start"] - 0.15, sc_E6),
          (CH["end"]["start"], sc_F1), (L["F2"]["start"] - 0.15, sc_F2), (L["F3"]["start"] - 0.15, sc_end)]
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
