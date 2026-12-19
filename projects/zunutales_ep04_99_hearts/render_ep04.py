#!/usr/bin/env python3
"""ZunuTales Ep.4 — "99 Hearts and 1 Rock" (negativity bias). Reuses the Ep.1 rig.
  python3 render_ep04.py still 12.0 out.png
  python3 render_ep04.py sheet out.png 1,2,3
  python3 render_ep04.py video build/silent.mp4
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

KIND = ["love this!", "so good", "made my day", "subscribed!", "this helped", "more pls", "underrated"]
RND = random.Random(4)
HEARTS = [(RND.uniform(250, 830), RND.uniform(0, 1), RND.uniform(0.6, 1.2)) for _ in range(40)]

def feed(c, t, n_kind, cringe=0.0, glow=0.0, x=540, y=700):
    phone(c, x, y, 600, 900, glow)
    # video thumb
    c.rrect(x - 260, y - 360, x + 260, y - 80, 16, fill=(255, 214, 160), outline=INK, w=5)
    c.poly([(x - 30, y - 260), (x - 30, y - 180), (x + 40, y - 220)], fill=WHITE, outline=INK, w=5)
    stickman(c, x + 170, y - 90, 200, dict(ra=(-150, 20)), face="smile", look=(-1, 0))
    for k in range(min(n_kind, 5)):
        s = ease_back(prog(t, k * 0.25, k * 0.25 + 0.25))
        pill(c, x - 70 + (k % 2) * 90, y - 20 + k * 78, KIND[k], F(BD, 30), s=s)
    if cringe > 0:
        yy = lerp(y - 600, y + 120, ease_out(cringe))
        pill(c, x, yy, "cringe.", F(XB, 44), bg=(255, 220, 220), col=KETCHUP, s=1.0)

def counter(c, x, y, n, s=1.0):
    if s <= 0.01: return
    c.rrect(x - 160 * s, y - 60 * s, x + 160 * s, y + 60 * s, 40 * s, fill=PINK, outline=INK, w=6)
    heart(c, x - 85 * s, y - 2, 70 * s, col=WHITE)
    if s > 0.7: c.text(x + 30, y + 2, str(n), F(XB, 76), col=WHITE)

# ---------------------------------------------------------------- scenes (t = local)
def S1(t):  # 99 kind comments pour in
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, lerp(1.1, 1.0, ease(t / 4)))
    k = prog(t, 0.3, 3.9)
    n = int(99 * ease_out(k))
    feed(c, t - 0.8, int(7 * k) if t > 0.8 else 0)
    for i, (hx, ph, sp) in enumerate(HEARTS[:int(40 * k)]):
        yy = 1150 - ((t * 260 * sp + ph * 900) % 900)
        heart(c, hx, yy, 50 * sp, col=mix(PINK, (255, 170, 190), ph))
    counter(c, 540, 300, max(1, n), s=ease_back(prog(t, 0.6, 0.9)))
    zunu = stickman(c, 880, 1380, 300, dict(ra=(-140, 10)) if t > 3 else None, face="smile", look=(-1, -0.6))
    return c

def S2(t):  # one comment: cringe. Rock drops.
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    hit = ct("L2", 1)
    shake = math.sin(t * 60) * 12 * (1 - prog(t, hit, hit + 0.4)) if t > hit else 0
    c.cam(540 + shake, 960, 1.0)
    feed(c, 10, 5, cringe=prog(t, 0.1, 0.6))
    counter(c, 540, 300, 99)
    if t > hit - 0.25:
        ry = lerp(-200, 1000, ease_out(prog(t, hit - 0.25, hit)))
        rock(c, 540, ry, 300, "cringe.", F(XB, 50))
    stickman(c, 880, 1380, 300, None, face="shock" if t > hit else "smile", look=(-1, -0.6))
    return c

def S3(t):  # all night
    c = Canvas(NAVY); c.cam(540, 960, lerp(1.0, 1.06, ease(t / 2.8)))
    c.circle(860, 330, 60, fill=(250, 245, 215), outline=None); c.circle(885, 312, 56, fill=NAVY, outline=None)
    c.rrect(100, 1080, 980, 1260, 30, fill=(70, 90, 140), outline=INK, w=8)
    c.rrect(80, 980, 300, 1120, 40, fill=WHITE, outline=INK, w=8)
    c.circle(220, 1000, 80, fill=WHITE, outline=INK, w=8)
    R.eye(c, 195, 990, 22, 1.0, 400, 700); R.eye(c, 250, 990, 22, 1.0, 400, 700)
    c.arc(222, 1050, 22, 210, 330, INK, 6)
    c.rrect(250, 1050, 980, 1140, 40, fill=(90, 120, 180), outline=INK, w=8)
    s = ease_back(prog(t, 0.2, 0.6))
    if s > 0:
        c.circle(330, 900, 16 * s, fill=WHITE, outline=INK, w=4); c.circle(380, 840, 24 * s, fill=WHITE, outline=INK, w=4)
        c.ellipse(560, 650, 260 * s, 190 * s, fill=WHITE, outline=INK, w=7)
        if s > 0.6: rock(c, 560, 650, 260, "cringe.", F(XB, 44))
    c.rrect(700, 1180, 950, 1270, 16, fill=(20, 20, 26), outline=INK, w=5)
    c.text(825, 1225, "2:47 AM", F(XB, 44), col=(255, 120, 120))
    for i in range(6): heart(c, 120 + i * 40, 330, 26, col=(90, 90, 120))
    c.text(200, 380, "the other 99", F(CV, 40), col=(120, 120, 150))
    return c

def scale(c, t, tip, feathers=99):
    px, py = 540, 1000
    a = math.radians(lerp(0, 16, tip) + math.sin(t * 3) * 1.5 * (1 - tip))
    c.poly([(px - 40, 1300), (px + 40, 1300), (px + 12, py), (px - 12, py)], fill=(160, 120, 80), outline=INK, w=6)
    c.rrect(px - 160, 1290, px + 160, 1330, 12, fill=(160, 120, 80), outline=INK, w=6)
    lx, ly = px - math.cos(a) * 340, py - math.sin(a) * 340
    rx, ry = px + math.cos(a) * 340, py + math.sin(a) * 340
    c.line([(lx, ly), (rx, ry)], INK, 14); c.circle(px, py, 22, fill=ORANGE, outline=INK, w=6)
    for (x, y) in ((lx, ly), (rx, ry)):
        c.line([(x, y), (x - 110, y + 180)], INK, 5); c.line([(x, y), (x + 110, y + 180)], INK, 5)
        c.d.chord([*c.P(x - 140, y + 120), *c.P(x + 140, y + 240)], 0, 180, fill=(230, 200, 120) + (255,))
        c.arc(x, y + 180, 140, 0, 180, INK, 6)
    for k in range(9):
        feather(c, lx - 90 + (k % 5) * 45, ly + 150 - (k // 5) * 40, 90, ang=-60 + k * 14)
    rock(c, rx, ry + 140, 150)
    c.text(lx, ly - 60, f"{feathers} KIND", F(XB, 40), col=INK)
    c.text(rx, ry - 60, "1 MEAN", F(XB, 40), col=KETCHUP)

def S4(t):  # negativity bias + scale
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    s = ease_back(prog(t, ct("L4", 1), ct("L4", 1) + 0.35))
    if s > 0:
        c.text(540, 330, "NEGATIVITY", F(XB, max(1, 110 * s)), col=INK)
        c.text(540, 450, "BIAS", F(XB, max(1, 140 * s)), col=ORANGE)
    tip = ease_back(prog(t, ct("L4", 6), ct("L4", 6) + 0.6))
    scale(c, t, tip)
    if t > ct("L4", 6) + 0.3:
        tag(c, 540, 640, "BAD IS STRONGER THAN GOOD", F(XB, 46), s=ease_back(prog(t, ct("L4", 6) + 0.3, ct("L4", 6) + 0.6)), bg=KETCHUP, col=WHITE)
    if t > ct("L4", 2): c.text(540, 530, "Baumeister et al. (2001), Review of General Psychology", F(BD, 24), col=GREY)
    return c

def S5(t):  # hits harder, sticks longer
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    k1 = prog(t, 0.1, 1.2); k2 = prog(t, ct("L5", 1), ct("L5", 1) + 1.0); k3 = prog(t, ct("L5", 2), ct("L5", 2) + 0.6)
    rock(c, 200, 500, 200); heart(c, 200, 950, 130)
    for y, lab, kk, w, col in ((440, "HITS", k1, 700, KETCHUP), (580, "STICKS", k2, 700, KETCHUP), (900, "HITS", k3, 180, PINK), (1040, "STICKS", k3, 120, PINK)):
        c.text(340, y - 50, lab, F(XB, 34), col=INK, anchor="lm")
        c.rrect(340, y - 20, 340 + 640, y + 30, 25, fill=(232, 228, 220), outline=INK, w=4)
        if kk > 0: c.rrect(340, y - 20, 340 + max(50, min(640, w) * ease_out(kk)), y + 30, 25, fill=col, outline=INK, w=4)
    if k1 > 0.2:
        for i in range(8):
            a = math.radians(i * 45)
            c.line([(200 + math.cos(a) * 130, 500 + math.sin(a) * 130), (200 + math.cos(a) * 170, 500 + math.sin(a) * 170)], ORANGE, 10)
    c.text(540, 1280, "1 insult  vs  1 compliment", F(CV, 56), col=GREY)
    return c

def snake(c, x, y, s, k):
    pts = [(x - s + i * s / 10, y + math.sin(i * 0.9 + k * 6) * 0.12 * s) for i in range(21)]
    c.line(pts, (80, 160, 70), 0.09 * s)
    hx, hy = pts[-1]
    c.ellipse(hx + 0.05 * s, hy, 0.12 * s, 0.08 * s, fill=(80, 160, 70), outline=INK, w=4)
    c.circle(hx + 0.08 * s, hy - 0.03 * s, 0.02 * s, fill=INK, outline=None)
    c.line([(hx + 0.17 * s, hy), (hx + 0.25 * s, hy - 0.02 * s), (hx + 0.28 * s, hy + 0.02 * s)], KETCHUP, 4)

def S6(t):  # ancestors
    c = Canvas((240, 226, 190)); c.cam(540, 960, 1.0)
    c.circle(860, 300, 90, fill=SPOT, outline=None)
    c.rrect(-100, 1150, 1200, 1400, 0, fill=(170, 200, 120), outline=None); c.line([(-100, 1150), (1200, 1150)], INK, 6)
    tag(c, 540, 220, "LONG, LONG AGO", F(XB, 44), s=ease_back(prog(t, 0.1, 0.4)), bg=WHITE, col=INK)
    b = prog(t, ct("L6", 2), ct("L6", 2) + 0.3); sn = prog(t, ct("L6", 4), ct("L6", 4) + 0.3)
    look = (-1, 0.3) if t < ct("L6", 4) else (1, 0.3)
    stickman(c, 540, 1250, 420, dict(la=(-60, 30), ra=(60, -30)) if sn > 0 else None, face="shock" if sn > 0.5 else ("worried" if b > 0.5 else "neutral"),
             look=look, who="other", scarf=False, shirt=(180, 130, 80))
    c.circle(200, 1080, 90, fill=(60, 130, 70), outline=INK, w=6)
    for (bx, by) in ((170, 1050), (230, 1080), (195, 1110)): c.circle(bx, by, 16, fill=(130, 50, 160), outline=INK, w=3)
    if b > 0:
        pill(c, 230, 880, "missed a berry", F(BD, 32), s=ease_back(b))
        if t > ct("L6", 3): pill(c, 230, 960, "hungry", F(XB, 36), bg=(255, 235, 200), s=ease_back(prog(t, ct("L6", 3), ct("L6", 3) + 0.3)))
    if sn > 0:
        snake(c, 780, 1200, 200, t)
        pill(c, 850, 880, "missed a snake", F(BD, 32), s=ease_back(sn))
        if t > ct("L6", 5): pill(c, 850, 960, "GAME OVER", F(XB, 40), bg=KETCHUP, col=WHITE, s=ease_back(prog(t, ct("L6", 5), ct("L6", 5) + 0.3)))
    return c

def backpack(c, x, y, s, open_=0.0):
    c.rrect(x - 0.5 * s, y - 0.6 * s, x + 0.5 * s, y + 0.6 * s, 0.2 * s, fill=(240, 160, 60), outline=INK, w=6)
    c.rrect(x - 0.35 * s, y + 0.05 * s, x + 0.35 * s, y + 0.4 * s, 0.1 * s, fill=(225, 140, 45), outline=INK, w=5)

def S7(t):  # packs the rock, drops the feathers
    c = Canvas(SKYC); c.cam(540, 960, 1.0)
    off = t * 300
    c.rrect(-100, 1150, 1200, 1500, 0, fill=(200, 196, 190), outline=None); c.line([(-100, 1150), (1200, 1150)], INK, 6)
    for k in range(-1, 6):
        x = (k * 260 + off) % 1560 - 260
        c.rrect(x, 760, x + 160, 1150, 8, fill=(220, 210, 240), outline=INK, w=5)
    st = math.sin(t * 9)
    info = stickman(c, 540, 1300, 460, dict(ll=(-20 + 25 * st, 8), rl=(20 - 25 * st, -8), la=(-30 - 15 * st, 20), ra=(30 + 15 * st, -20)),
                    face="worried", look=(-1, 0.4), tilt=-0.3)
    hx, hy = info["chest"]
    backpack(c, hx + 120, hy, 180)
    rock(c, hx + 120, hy - 120, 150)
    for i in range(6):
        ph = (t * 0.6 + i / 6) % 1
        feather(c, hx + 200 + ph * 380, hy - 60 + ph * 320 + math.sin(ph * 9 + i) * 30, 70, ang=ph * 300 + i * 40)
    if t > ct("L7", 1): tag(c, 540, 360, "KEEPS THE ROCK", F(XB, 50), s=ease_back(prog(t, ct("L7", 1), ct("L7", 1) + 0.3)), bg=INK, col=WHITE)
    if t > ct("L7", 2): tag(c, 540, 480, "DROPS THE FEATHERS", F(XB, 50), s=ease_back(prog(t, ct("L7", 2), ct("L7", 2) + 0.3)), bg=WHITE, col=INK)
    return c
SKYC = (196, 226, 245)

def S8(t):  # weigh it
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    info = stickman(c, 440, 1360, 560, dict(ra=(120, -60), la=(-60, 40)), face="worried" if t < ct("L8", 2) else "neutral", look=(1, -0.8))
    hx, hy = info["hands"]["r"]
    shrink = ease(prog(t, ct("L8", 3), ct("L8", 3) + 0.8))
    rock(c, hx + 60, hy - 100, lerp(220, 120, shrink), "cringe." if shrink < 0.5 else None, F(XB, 36))
    if t > ct("L8", 2): tag(c, 540, 300, "WEIGH IT", F(XB, 60), s=ease_back(prog(t, ct("L8", 2), ct("L8", 2) + 0.3)), bg=ORANGE, col=WHITE)
    if t > ct("L8", 3):
        c.text(hx + 60, hy + 40, "1 out of 100", F(CV, 56), col=INK)
        pill(c, 300, 450, "RIGHT?", F(XB, 44), s=ease_back(prog(t, ct("L8", 3), ct("L8", 3) + 0.3)))
    if t > ct("L8", 4): pill(c, 780, 450, "OR JUST LOUD?", F(XB, 44), bg=(255, 235, 200), s=ease_back(prog(t, ct("L8", 4), ct("L8", 4) + 0.3)))
    return c

def S9(t):  # read the good ones, slowly
    c = Canvas((250, 240, 225)); paper_bg(c, col=(250, 240, 225)); c.cam(540, 960, 1.0)
    spotlight(c, 540, -100, 540, 1360, 330, 0.5)
    info = stickman(c, 540, 1360, 520, dict(ra=(30, -110), la=(-30, 110)), face="smile", look=(0, 0.8), blink=1.0 if (t % 2.2) > 2.05 else 0)
    hx, hy = info["hands"]["r"]
    c.rrect(hx - 70, hy - 110, hx + 10, hy + 20, 14, fill=(255, 245, 220), outline=INK, w=5)
    for k in range(5):
        st = 0.5 + k * 0.7
        p = prog(t, st, st + 2.5)
        if 0 < p < 1:
            def g(l, p=p, k=k): heart(l, hx - 30 + (k - 2) * 60, hy - 140 - p * 500, 70, col=PINK + (int(255 * (1 - p)),))
            c.overlay(g)
    for k, txt in enumerate(KIND[:3]):
        s = ease_back(prog(t, ct("L9", 1) + k * 0.6, ct("L9", 1) + k * 0.6 + 0.3))
        pill(c, [250, 820, 300][k], [420, 560, 700][k], txt, F(BD, 34), s=s)
    if t > ct("L9", 3): tag(c, 540, 260, "SLOWLY.", F(XB, 60), s=ease_back(prog(t, ct("L9", 3), ct("L9", 3) + 0.3)), bg=GREEN, col=WHITE)
    return c

FB = [(RND.uniform(-1, 1), RND.uniform(-1, 1), RND.uniform(0.5, 1.2), RND.uniform(0, 360)) for _ in range(30)]
def S10(t):  # puts the rock down, feathers burst
    c = Canvas(SKYC); c.cam(540, 960, 1.0)
    c.rrect(-100, 1300, 1200, 1500, 0, fill=(170, 200, 120), outline=None); c.line([(-100, 1300), (1200, 1300)], INK, 6)
    drop = ease_out(prog(t, 0.2, 0.6)); burst = prog(t, 1.5, 3.5)
    straight = ease(prog(t, 0.6, 1.6))
    info = stickman(c, 540, 1360, 520, dict(la=(-40, 40), ra=(lerp(40, -130, straight), lerp(-40, 10, straight))),
                    face="smile" if t > 1.4 else "worried", look=(0, -0.4 * straight), tilt=lerp(-0.3, 0, straight))
    rock(c, lerp(760, 820, drop), lerp(900, 1260, drop), 150)
    bx, by = 300, 1240
    backpack(c, bx, by, 130)
    for (dx, dy, sp, a0) in FB:
        if burst <= 0: break
        e = ease_out(burst)
        feather(c, bx + dx * 400 * e * sp, by - 100 - (0.6 + dy * 0.5) * 900 * e * sp + 200 * burst ** 2, 70, ang=a0 + burst * 200)
    if t > ct("L10", 1): tag(c, 540, 300, "WAIT... ALL OF THESE?", F(XB, 50), s=ease_back(prog(t, ct("L10", 1), ct("L10", 1) + 0.3)), bg=WHITE, col=INK)
    return c

def S11(t):  # count them
    c = Canvas(SKYC); c.cam(540, 960, 1.0)
    c.rrect(-100, 1300, 1200, 1500, 0, fill=(170, 200, 120), outline=None); c.line([(-100, 1300), (1200, 1300)], INK, 6)
    for i, (dx, dy, sp, a0) in enumerate(FB):
        feather(c, 540 + dx * 480, 700 + dy * 380 + math.sin(t * 1.5 + i) * 25, 70 * sp, ang=a0 + t * 30)
    stickman(c, 540, 1360, 480, dict(ra=(-150 + math.sin(t * 6) * 20, 20)), face="smile", look=(0, -0.4))
    rock(c, 880, 1280, 70)
    n = int(99 * ease_out(prog(t, 0.1, 1.6)))
    counter(c, 540, 330, max(1, n), s=ease_back(prog(t, 0.0, 0.3)))
    e = ease_back(prog(t, ct("L11", 2) + 0.4, ct("L11", 2) + 0.75))
    if e > 0:
        def band(l): l.rrect(60, 440, 1020, 760, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 545, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 670, "count the feathers", F(CV, 64), col=ORANGE)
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
