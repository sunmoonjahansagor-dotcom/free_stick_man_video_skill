#!/usr/bin/env python3
"""ZunuTales Ep.7 — "This Video Will Stop Mid-" (Zeigarnik effect). Reuses the Ep.1 rig.
  python3 render_ep07.py still 12.0 out.png
  python3 render_ep07.py sheet out.png 1,2,3
  python3 render_ep07.py video build/silent.mp4
"""
import json, math, os, sys, subprocess, random
from multiprocessing import Pool
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "zunutales_ep01_stain_nobody_saw")):
    sys.path.insert(0, p)
import render as R
from render import (Canvas, stickman, clamp, lerp, ease, ease_out, ease_back, prog, mix, spotlight, tag, bubble,
                    paper_bg, font, INK, PAPER, ORANGE, TEAL, WHITE, GREY, KETCHUP, SPOT, NIGHT, W, H, SS)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
R.TL = TL
FPS = TL["format"]["fps"]; DUR = TL["format"]["duration"]
L = {l["id"]: l for l in TL["lines"]}
SCST = {s["id"]: s["start"] for s in TL["scenes"]}
NAVY = (24, 30, 48); GREEN = (60, 180, 110); ROCK = (128, 124, 120); PINK = (255, 110, 140)
XB, BD, CV = "Poppins-ExtraBold.ttf", "Poppins-Bold.ttf", "Caveat.ttf"
F = font

def ct(lid, k):
    """local (scene) time of caption chunk k of line lid, word-weighted like R.captions."""
    ln = L[lid]; words = [len(c.split()) for c in ln["chunks"]]; tot = sum(words)
    span = ln["vo_end"] - ln["start"]
    sc = "S" + lid[1:]
    return ln["start"] - SCST[sc] + span * sum(words[:k]) / tot

# ---------------------------------------------------------------- props
def heart(c, x, y, s, col=PINK, outline=True):
    if s <= 0.01: return
    c.circle(x - 0.25 * s, y - 0.1 * s, 0.28 * s, fill=col, outline=None)
    c.circle(x + 0.25 * s, y - 0.1 * s, 0.28 * s, fill=col, outline=None)
    c.poly([(x - 0.52 * s, y - 0.02 * s), (x + 0.52 * s, y - 0.02 * s), (x, y + 0.55 * s)], fill=col, outline=None)

def feather(c, x, y, s, ang=0.0, col=WHITE):
    a = math.radians(ang)
    def r(px, py): return x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a)
    pts = [r(math.sin(math.pi * i / 16) * 0.22 * s * (1 if i <= 16 else -1), -0.5 * s + i / 16 * s) for i in range(17)]
    pts += [r(-math.sin(math.pi * i / 16) * 0.22 * s, 0.5 * s - i / 16 * s) for i in range(17)]
    c.poly(pts, fill=col, outline=INK, w=max(2, 0.04 * s))
    c.line([r(0, -0.45 * s), r(0, 0.7 * s)], INK, max(2, 0.04 * s))
    for k in range(3):
        yy = -0.25 * s + k * 0.2 * s
        c.line([r(0, yy), r(0.15 * s, yy - 0.08 * s)], (200, 200, 210), max(1, 0.025 * s))

def rock(c, x, y, s, label=None, lf=None):
    pts = [(-0.5, 0.05), (-0.42, -0.3), (-0.1, -0.48), (0.3, -0.42), (0.52, -0.1), (0.45, 0.28), (0.05, 0.42), (-0.35, 0.35)]
    c.poly([(x + px * s, y + py * s) for px, py in pts], fill=ROCK, outline=INK, w=max(3, 0.05 * s))
    c.line([(x - 0.2 * s, y - 0.3 * s), (x + 0.1 * s, y - 0.33 * s)], (175, 170, 165), max(2, 0.05 * s))
    c.line([(x + 0.1 * s, y + 0.05 * s), (x + 0.25 * s, y + 0.2 * s)], (95, 92, 90), max(2, 0.035 * s))
    if label: c.text(x, y + 0.02 * s, label, lf or F(XB, 0.18 * s), col=WHITE)

def phone(c, x, y, w, h, glow=0.0):
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 50, fill=(40, 44, 60), outline=INK, w=8)
    c.rrect(x - w / 2 + 22, y - h / 2 + 60, x + w / 2 - 22, y + h / 2 - 40, 20, fill=mix(WHITE, (255, 245, 220), glow), outline=None)
    c.rrect(x - 50, y - h / 2 + 22, x + 50, y - h / 2 + 38, 8, fill=(20, 20, 26), outline=None)


def pill(c, x, y, txt, f, bg=WHITE, col=INK, s=1.0):
    if s <= 0.01: return
    tw = f.getlength(txt) / SS / c.z
    c.rrect(x - (tw / 2 + 26) * s, y - 36 * s, x + (tw / 2 + 26) * s, y + 36 * s, 30 * s, fill=bg, outline=INK, w=5)
    if s > 0.7: c.text(x, y + 2, txt, f, col=col)




def couch(c, x, y):
    c.rrect(x - 330, y - 200, x + 330, y - 40, 40, fill=(110, 150, 200), outline=INK, w=8)
    c.rrect(x - 380, y - 120, x + 380, y + 20, 40, fill=(90, 130, 185), outline=INK, w=8)



GOLD = (245, 195, 60); GREY2 = (150, 150, 160); RED2 = (220, 60, 60); WARM = (250, 238, 220)
CAFE = (92, 62, 50)

def room(t, dark=False):
    c = Canvas((60, 66, 96) if dark else WARM)
    if not dark: paper_bg(c, col=WARM)
    c.cam(540, 960, 1.0)
    return c

def tv(c, x, y, w, h, fn=None, t=0.0, frozen=False):
    c.rrect(x - w / 2 - 20, y - h / 2 - 20, x + w / 2 + 20, y + h / 2 + 20, 24, fill=(40, 40, 50), outline=INK, w=8)
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, fill=(190, 225, 255), outline=None)
    c.line([(x - 60, y + h / 2 + 20), (x - 90, y + h / 2 + 80)], INK, 8); c.line([(x + 60, y + h / 2 + 20), (x + 90, y + h / 2 + 80)], INK, 8)
    if fn: fn(c, x, y, w, h)
    if frozen:
        def dim(l): l.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, fill=(20, 20, 30, 150), outline=None)
        c.overlay(dim)
        a = t * 5
        for k in range(8):
            ang = a + k * math.pi / 4
            col = mix((90, 90, 100), WHITE, k / 7)
            c.circle(x + math.cos(ang) * 60, y + math.sin(ang) * 60, 13, fill=col, outline=None)

def chest(c, x, y, s, open_=0.0):
    c.rrect(x - s, y - 0.6 * s, x + s, y + 0.3 * s, 14, fill=(160, 100, 50), outline=INK, w=6)
    lift = 0.3 * s * open_
    c.rrect(x - s, y - 0.95 * s - lift, x + s, y - 0.6 * s - lift, 18, fill=(180, 115, 60), outline=INK, w=6)
    c.rrect(x - 0.15 * s, y - 0.7 * s, x + 0.15 * s, y - 0.35 * s, 6, fill=GOLD, outline=INK, w=4)
    if open_ > 0:
        def g(l): l.circle(x, y - 0.8 * s, 0.9 * s, fill=(255, 230, 120, int(150 * open_)), outline=None)
        c.overlay(g)

def show_scene(t, frozen):
    def fn(c, x, y, w, h):
        c.line([(x - w / 2, y + 120), (x + w / 2, y + 120)], (120, 160, 110), 10)
        stickman(c, x - 160, y + 120, 200, dict(ra=(lerp(40, 10, min(1, t / 3)), 40)), face="wide", look=(1, 0.2), who="other", scarf=False)
        chest(c, x + 120, y + 100, 70, open_=0.0 if frozen else 0.25 * min(1, t / 3.5))
        c.text(x + 120, y - 90, "?!", F(XB, 60), col=ORANGE)
    return fn

def S1(t):
    frozen = t > 3.75
    c = room(t, dark=True)
    tv(c, 540, 560, 760, 460, show_scene(t, frozen), t, frozen)
    couch(c, 540, 1360)
    info = stickman(c, 540, 1300, 460, dict(la=(-30, 20), ra=(30, -20)), face="shock" if frozen else "smile", look=(0, -1), blink=0)
    if frozen:
        tag(c, 540, 220, "BUFFERING...", F(XB, 56), s=ease_back(prog(t, 3.8, 4.1)), bg=WHITE, col=INK)
    return c

def calendar(c, x, y, day):
    c.rrect(x - 130, y - 150, x + 130, y + 150, 20, fill=WHITE, outline=INK, w=6)
    c.rrect(x - 130, y - 150, x + 130, y - 70, 20, fill=RED2, outline=INK, w=6)
    c.text(x, y - 110, "DAY", F(XB, 40), col=WHITE)
    c.text(x, y + 30, str(day), F(XB, 140), col=INK)

def S2(t):
    c = room(t, dark=True)
    day = 1 + min(2, int(t / 0.7))
    calendar(c, 820, 330, day)
    c.rrect(80, 1180, 1000, 1330, 30, fill=(200, 200, 220), outline=INK, w=8)
    c.rrect(80, 1100, 300, 1190, 30, fill=WHITE, outline=INK, w=6)
    stickman(c, 220, 1070, 200, face="worried", look=(1, -1), blink=0)
    c.circle(380, 900, 26, fill=WHITE, outline=INK, w=4); c.circle(440, 820, 38, fill=WHITE, outline=INK, w=4)
    c.ellipse(560, 620, 260, 170, fill=WHITE, outline=INK, w=6)
    chest(c, 560, 680, 90)
    c.text(560, 520, "WHAT WAS IN IT?", F(XB, 40), col=INK)
    return c

def ticket(c, x, y, txt, s=1.0, a=1.0, paid=False):
    if s <= 0.01: return
    col = mix(WARM, WHITE, a)
    c.rrect(x - 110 * s, y - 70 * s, x + 110 * s, y + 70 * s, 12, fill=col, outline=INK, w=5)
    if s > 0.6:
        c.text(x, y - 18, txt, F(XB, 34), col=INK)
        c.text(x, y + 30, "PAID" if paid else "UNPAID", F(XB, 28), col=(60, 180, 110) if paid else RED2)

def cafe(t):
    c = Canvas(CAFE); c.cam(540, 960, 1.0)
    c.rrect(-50, 1150, 1130, 1500, 0, fill=(70, 45, 35), outline=INK, w=8)
    c.rrect(120, 140, 960, 290, 24, fill=(40, 28, 24), outline=INK, w=8)
    c.text(540, 215, "BERLIN, 1920s", F(XB, 66), col=GOLD)
    for x in (230, 850):
        c.ellipse(x, 1120, 150, 30, fill=WHITE, outline=INK, w=6)
        c.line([(x, 1130), (x, 1300)], INK, 10)
    return c

ORDERS = [(200, 560, "COFFEE"), (540, 470, "STRUDEL"), (880, 560, "SOUP"), (370, 760, "TEA"), (710, 760, "CAKE")]

def S3(t):
    c = cafe(t)
    who_s = ease_back(prog(t, ct("L3", 3), ct("L3", 3) + 0.35))
    stickman(c, 540, 1300, 400, dict(ra=(60, -60)), face="smile", look=(0, -0.5), who="other", scarf=False, shirt=WHITE)
    c.text(540, 1360, "the waiter", F(CV, 52), col=WHITE) if who_s > 0 else None
    if t > ct("L3", 2) and t < ct("L3", 3) + 0.5:
        c.text(540, 370, "(Kurt Lewin noticing)", F(BD, 34), col=(220, 200, 180))
    for i, (x, y, lab) in enumerate(ORDERS):
        k = ease_back(prog(t, ct("L3", 5) + i * 0.15, ct("L3", 5) + 0.3 + i * 0.15))
        ticket(c, x, y, lab, k)
    return c

def S4(t):
    c = cafe(t)
    stickman(c, 540, 1300, 400, dict(ra=(60, -60)), face="neutral" if t > ct("L4", 1) else "smile", look=(0, -0.5), who="other", scarf=False, shirt=WHITE)
    for i, (x, y, lab) in enumerate(ORDERS):
        st = ct("L4", 1) + i * 0.12
        paid = t > ct("L4", 0) + 0.4
        a = 1 - ease(prog(t, st, st + 0.5))
        if a <= 0.02:
            if t < st + 0.9: c.text(x, y, "poof", F(CV, 60), col=WHITE)
            continue
        ticket(c, x, y - 40 * (1 - a), lab, 0.6 + 0.4 * a, a, paid=paid)
    if t > ct("L4", 2): c.text(540, 920, "...what order?", F(CV, 70), col=WHITE)
    return c

def card(c, x, y, lab, done, s=1.0):
    if s <= 0.01: return
    c.rrect(x - 120 * s, y - 80 * s, x + 120 * s, y + 80 * s, 16, fill=WHITE, outline=INK, w=5)
    if s > 0.7:
        c.text(x, y - 30, lab, F(XB, 32), col=INK)
        if done: c.line([(x - 30, y + 30), (x - 5, y + 52), (x + 35, y + 10)], (60, 180, 110), 10)
        else:
            c.rrect(x - 26, y + 10, x - 8, y + 56, 4, fill=ORANGE, outline=None); c.rrect(x + 8, y + 10, x + 26, y + 56, 4, fill=ORANGE, outline=None)

def S5(t):
    c = room(t)
    c.text(540, 220, "Zeigarnik (1927)", F(BD, 36), col=GREY)
    labs = ["PUZZLE", "BEADS", "SUMS", "CLAY"]
    for i, lab in enumerate(labs):
        k = ease_back(prog(t, ct("L5", 1) + i * 0.15, ct("L5", 1) + 0.3 + i * 0.15))
        card(c, 180 + i * 240, 400, lab, i % 2 == 0, k)
    if t > ct("L5", 2):
        for k2, (lab, hgt, col, st) in enumerate((("INTERRUPTED", 560, ORANGE, ct("L5", 3)), ("FINISHED", 280, GREY2, ct("L5", 5)))):
            g = ease_out(prog(t, st, st + 0.8))
            x = 330 + k2 * 420; base = 1200
            c.rrect(x - 120, base - 600, x + 120, base, 18, fill=(235, 232, 225), outline=INK, w=5)
            if g > 0: c.rrect(x - 120, base - max(30, hgt * g), x + 120, base, 18, fill=col, outline=INK, w=5)
            c.text(x, base + 55, lab, F(XB, 38), col=INK)
        c.text(540, 1330, "how often each was remembered", F(CV, 52), col=INK)
        if t > ct("L5", 4) + 0.3:
            tag(c, 330, 820, "~2x", F(XB, 64), s=ease_back(prog(t, ct("L5", 4) + 0.3, ct("L5", 4) + 0.6)), bg=ORANGE, col=WHITE)
    return c

def S6(t):
    c = room(t)
    s = ease_back(prog(t, ct("L6", 1), ct("L6", 1) + 0.35))
    if s > 0:
        c.text(540, 300, "THE ZEIGARNIK", F(XB, max(1, 100 * s)), col=INK)
        c.text(540, 430, "EFFECT", F(XB, max(1, 140 * s)), col=ORANGE)
    if t > ct("L6", 2):
        def fn(c2, x, y, w, h):
            c2.text(x, y, "TO BE", F(XB, 80), col=INK); c2.text(x, y + 100, "CONTINUED...", F(XB, 70), col=RED2)
        tv(c, 540, 900, 700, 420, fn)
    else:
        c.circle(540, 900, 160, fill=None, outline=INK, w=16)
        c.rrect(640, 800, 760, 960, 0, fill=WARM, outline=None)
        c.text(540, 900, "open loop", F(CV, 56), col=GREY)
    return c

def S7(t):
    c = room(t)
    tag(c, 540, 240, "THE TWIST", F(XB, 64), s=ease_back(prog(t, 0.1, 0.4)), bg=RED2, col=WHITE)
    k = ease_back(prog(t, ct("L7", 1), ct("L7", 1) + 0.35))
    if k > 0:
        for i in range(6):
            yy = 980 - i * 34
            c.rrect(300 + (i % 2) * 14, yy - 30, 780 + (i % 2) * 14, yy + 30, 8, fill=WHITE, outline=INK, w=5)
        c.rrect(280, 520, 800, 800, 20, fill=WHITE, outline=INK, w=6)
        c.text(540, 590, "REVIEW, 2025", F(XB, 48), col=INK)
        c.text(540, 660, "decades of studies", F(BD, 36), col=GREY)
        c.text(540, 730, "Ghibellini & Meier", F(BD, 34), col=GREY)
    st = ct("L7", 3)
    sk = ease_back(prog(t, st, st + 0.25))
    if sk > 0:
        def stamp(l): l.rrect(220, 1080, 860, 1260, 20, fill=WARM + (255,), outline=None)
        c.overlay(stamp)
        c.rrect(240 * sk + 540 * (1 - sk), 1090, 840 * sk + 540 * (1 - sk), 1250, 20, fill=None, outline=RED2, w=12)
        if sk > 0.8:
            c.text(540, 1140, "NO RELIABLE", F(XB, 56), col=RED2)
            c.text(540, 1210, "MEMORY BOOST", F(XB, 56), col=RED2)
    return c

def puzzle(c, x, y, s, missing=True, fill_k=0.0):
    cols = [(110, 150, 200), ORANGE, (60, 180, 110), GOLD]
    for i in range(2):
        for j in range(2):
            if missing and i == 1 and j == 1 and fill_k <= 0: continue
            xx = x - s / 2 + j * s / 2; yy = y - s / 2 + i * s / 2
            off = (1 - fill_k) * 260 if (i == 1 and j == 1) else 0
            c.rrect(xx + 6 + off, yy + 6 - off * 0.6, xx + s / 2 - 6 + off, yy + s / 2 - 6 - off * 0.6, 14, fill=cols[i * 2 + j], outline=INK, w=6)

def S8(t):
    c = room(t)
    tag(c, 540, 240, "WHAT HELD UP", F(XB, 56), s=ease_back(prog(t, 0.1, 0.4)), bg=(60, 180, 110), col=WHITE)
    fk = ease(prog(t, ct("L8", 3), ct("L8", 4) + 0.6))
    puzzle(c, 700, 760, 380, True, fk if t > ct("L8", 3) else 0.0)
    pull = ease(prog(t, ct("L8", 1), ct("L8", 2) + 0.5))
    stickman(c, lerp(200, 330, pull), 1250, 420, dict(ra=(lerp(40, 100, pull), -10)), face="wide" if fk < 0.9 else "smile", look=(1, -0.4), tilt=8 * pull)
    if t > ct("L8", 1):
        for k in range(3):
            xx = 330 + k * 60 + (t * 120) % 60
            c.line([(xx, 500), (xx + 34, 530), (xx, 560)], ORANGE, 10)
    if t > ct("L8", 4): c.text(700, 1060, "back to finish it", F(CV, 56), col=INK)
    return c

def S9(t):
    c = room(t)
    gap = 1 - ease(prog(t, 99, 100))
    c.circle(540, 650, 230, fill=None, outline=INK, w=20)
    c.rrect(700, 520, 820, 720, 0, fill=WARM, outline=None)
    c.text(540, 650, "OPEN\nLOOP" if False else "OPEN LOOP", F(XB, 56), col=INK)
    if t < ct("L9", 2):
        k = ease_back(prog(t, ct("L9", 1), ct("L9", 1) + 0.3))
        if k > 0:
            c.text(540, 980, "remember", F(XB, 80), col=GREY2)
            c.line([(330, 980), (750, 980)], RED2, 12)
    else:
        k = ease_back(prog(t, ct("L9", 2), ct("L9", 2) + 0.3))
        tag(c, 540, 980, "ITCH", F(XB, 100), s=k, bg=ORANGE, col=WHITE)
    stickman(c, 230, 1320, 300, dict(ra=(-150, -60)), face="wobbly", look=(1, -0.3), tilt=math.sin(t * 14) * 3)
    for k in range(3):
        a = t * 8 + k * 2
        c.line([(150 + k * 60, 960 + math.sin(a) * 10), (170 + k * 60, 930 + math.sin(a) * 10)], ORANGE, 8)
    return c

def notepad(c, x, y, lines_k, txt_lines):
    c.rrect(x - 260, y - 330, x + 260, y + 330, 20, fill=(255, 250, 215), outline=INK, w=8)
    c.rrect(x - 90, y - 360, x + 90, y - 300, 12, fill=GREY2, outline=INK, w=6)
    for i in range(6):
        c.line([(x - 220, y - 220 + i * 90), (x + 220, y - 220 + i * 90)], (190, 200, 230), 4)
    for i, (txt, f) in enumerate(txt_lines):
        k = lines_k[i] if i < len(lines_k) else 0
        if k > 0: c.text(x, y - 250 + i * 90, txt[:max(1, int(len(txt) * k))], f, col=INK)

def S10(t):
    c = room(t)
    k1 = ease(prog(t, ct("L10", 2), ct("L10", 3) + 0.6))
    notepad(c, 600, 760, [k1, ease(prog(t, ct("L10", 3), ct("L10", 3) + 0.8))], [("NEXT STEP:", F(XB, 54)), ("finish the video", F(CV, 66))])
    stickman(c, 230, 1320, 380, dict(ra=(lerp(30, 70, k1), -40 + 10 * math.sin(t * 12) * (0 < k1 < 1))), face="neutral", look=(1, -0.3))
    if t > ct("L10", 4):
        c.text(540, 220, "Masicampo & Baumeister (2011)", F(BD, 32), col=GREY)
        tag(c, 540, 300, "A PLAN QUIETS THE ITCH", F(XB, 46), s=ease_back(prog(t, ct("L10", 5), ct("L10", 5) + 0.3)), bg=(60, 180, 110), col=WHITE)
    return c

def S11(t):
    c = room(t)
    couch(c, 540, 1360)
    stickman(c, 540, 1300, 460, dict(la=(-150, -40), ra=(150, 40)), face="closed" if t > ct("L11", 2) else "smile", look=(0, 0))
    c.rrect(760, 1010, 960, 1160, 10, fill=(255, 250, 215), outline=INK, w=5)
    c.text(860, 1060, "finish video", F(CV, 34), col=INK); c.text(860, 1110, "tonight", F(CV, 34), col=INK)
    e = ease_back(prog(t, ct("L11", 2) + 0.4, ct("L11", 2) + 0.75))
    if e > 0:
        def band(l): l.rrect(60, 300, 1020, 620, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 405, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 530, "close your loops", F(CV, 64), col=ORANGE)
    if t > ct("L11", 2):
        for k in range(3):
            c.text(700 + k * 50, 760 - k * 50 - (t * 30) % 30, "z", F(XB, 50 + k * 10), col=GREY2)
    return c

SCENES = {f"S{i}": f for i, f in enumerate([S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11], 1)}
captions = R.captions

def frame(i):
    t = i / FPS
    sc = TL["scenes"][-1]
    for s in TL["scenes"]:
        if s["start"] <= t < s["end"]:
            sc = s; break
    img = SCENES[sc["id"]](t - sc["start"]).final()
    captions(img, t)
    return img

def thumb(t): return frame(int(round(t * FPS))).resize((270, 480))

if __name__ == "__main__":
    if sys.argv[1] == "still":
        frame(int(round(float(sys.argv[2]) * FPS))).save(sys.argv[3])
    elif sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[3].split(",")]
        with Pool(4) as p: ims = p.map(thumb, ts)
        cols = 8; rows = (len(ims) + cols - 1) // cols
        S = Image.new("RGB", (270 * cols, 480 * rows), "white")
        for k, im in enumerate(ims): S.paste(im, ((k % cols) * 270, (k // cols) * 480))
        S.save(sys.argv[2])
    else:
        out = sys.argv[2]; n = int(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for im in pool.imap(frame, range(n), chunksize=6):
                p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print("done", out)
