#!/usr/bin/env python3
"""ZunuTales Ep.6 — "Why the Medium Popcorn Exists" (decoy effect). Reuses the Ep.1 rig.
  python3 render_ep06.py still 12.0 out.png
  python3 render_ep06.py sheet out.png 1,2,3
  python3 render_ep06.py video build/silent.mp4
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



SKYC = (196, 226, 245); GOLD = (245, 195, 60); GREY2 = (150, 150, 160); RED2 = (220, 60, 60)
CINEMA = (70, 40, 60)

def bucket(c, x, y, s, label=None, price=None, col=RED2, glow=0.0):
    """popcorn bucket, base centre (x,y), height s"""
    w0, w1 = 0.32 * s, 0.45 * s
    if glow > 0:
        def g(l): l.circle(x, y - 0.5 * s, 0.75 * s, fill=(255, 230, 120, int(110 * glow)), outline=None)
        c.overlay(g)
    for i in range(7):
        c.circle(x - w1 * 0.8 + i * w1 * 0.27, y - s - 0.04 * s * (i % 2), 0.13 * s, fill=(255, 245, 200), outline=INK, w=4)
    c.poly([(x - w1, y - s), (x + w1, y - s), (x + w0, y), (x - w0, y)], fill=WHITE, outline=INK, w=6)
    for k in (-2, 0, 2):
        xt = x + k * w1 / 3; xb = x + k * w0 / 3
        c.poly([(xt - w1 / 7, y - s), (xt + w1 / 7, y - s), (xb + w0 / 7, y), (xb - w0 / 7, y)], fill=col, outline=None)
    c.poly([(x - w1, y - s), (x + w1, y - s), (x + w0, y), (x - w0, y)], fill=None, outline=INK, w=6)
    if label: c.text(x, y + 50, label, F(XB, 40), col=WHITE if c.bg_dark else INK)
    if price: pill(c, x, y - s - 90, price, F(XB, 44), bg=GOLD)

def counter_bg(c):
    c.bg_dark = True
    c.rrect(-100, 1200, 1200, 1500, 0, fill=(150, 90, 60), outline=INK, w=8)
    c.rrect(80, 120, 1000, 260, 20, fill=(30, 20, 30), outline=INK, w=8)
    c.text(540, 190, "SNACKS", F(XB, 70), col=GOLD)
    for i in range(10):
        c.circle(120 + i * 93, 290, 12, fill=GOLD if int(c_t * 4 + i) % 2 else (120, 90, 40), outline=None)

c_t = 0.0
def base(t, dark=True):
    global c_t; c_t = t
    if dark:
        c = Canvas(CINEMA); c.cam(540, 960, 1.0); counter_bg(c)
    else:
        c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0); c.bg_dark = False
    return c

SM, MD, LG = (190, 1200, 210), (510, 1200, 310), (860, 1200, 400)

def zunu_top(c, t, face="neutral", pose=None, look=(0, 0.6)):
    stickman(c, 540, 760, 360, pose or dict(la=(-110, -60), ra=(110, 60)), face=face, look=look, blink=(t % 3.1) < 0.12)

def S1(t):
    c = base(t); zunu_top(c, t, look=(-0.6 if t < ct("L1", 2) else 0.6, 0.6))
    bucket(c, SM[0], SM[1], SM[2] * ease_back(prog(t, 0.0, 0.3)), "SMALL", "£3" if t > 0.3 else None)
    k = ease_back(prog(t, ct("L1", 2), ct("L1", 2) + 0.3))
    if k > 0: bucket(c, LG[0], LG[1], LG[2] * k, "LARGE", "£7" if k > 0.9 else None)
    return c

def S2(t):
    c = base(t); zunu_top(c, t, "smile", dict(la=(-60, -30), ra=(110, 60)), look=(-0.7, 0.5))
    pick = ease_back(prog(t, 0.2, 0.5))
    bucket(c, SM[0], SM[1], SM[2], "SMALL", "£3", glow=pick)
    bucket(c, LG[0], LG[1], LG[2], "LARGE", "£7")
    if pick > 0: check(c, SM[0], 700, 80 * pick)
    tag(c, 800, 400, "EASY.", F(XB, 56), s=ease_back(prog(t, ct("L2", 1), ct("L2", 1) + 0.3)), bg=WHITE, col=INK)
    return c

def check(c, x, y, s, col=(60, 180, 110)):
    c.line([(x - 0.5 * s, y), (x - 0.1 * s, y + 0.4 * s), (x + 0.6 * s, y - 0.5 * s)], col, 0.22 * s)

def S3(t):
    c = base(t); zunu_top(c, t, "surprised" if t > ct("L3", 1) + 0.3 else "neutral")
    bucket(c, SM[0], SM[1], SM[2], "SMALL", "£3")
    bucket(c, LG[0], LG[1], LG[2], "LARGE", "£7")
    k = ease_back(prog(t, ct("L3", 1), ct("L3", 1) + 0.35))
    if k > 0: bucket(c, MD[0], MD[1], MD[2] * k, None, "£6.50" if k > 0.9 else None, col=(240, 140, 50))
    if k > 0.9: c.text(MD[0], MD[1] + 50, "MEDIUM", F(XB, 40), col=WHITE)
    return c

def S4(t):
    c = base(t)
    bucket(c, SM[0], SM[1], SM[2], "SMALL", "£3")
    bucket(c, MD[0], MD[1], MD[2], None, "£6.50", col=(240, 140, 50))
    c.text(MD[0], MD[1] + 50, "MEDIUM", F(XB, 40), col=WHITE)
    buy = t > ct("L4", 2)
    zunu_top(c, t, "smile" if buy else "neutral", dict(la=(-150, 20), ra=(150, -20)) if buy else None, look=(0.7, 0.5))
    bucket(c, LG[0], LG[1], LG[2], "LARGE", "£7", glow=ease(prog(t, ct("L4", 1), ct("L4", 1) + 0.4)))
    if t > ct("L4", 1):
        tag(c, 860, 360, "ONLY +50p!", F(XB, 54), s=ease_back(prog(t, ct("L4", 1), ct("L4", 1) + 0.3)), bg=GOLD, col=INK)
    return c

def S5(t):
    c = Canvas((20, 16, 26)); c.cam(540, 960, 1.0); c.bg_dark = True
    spotlight(c, 540, -100, 540, 1250, 300, 0.6)
    c.rrect(-100, 1200, 1200, 1500, 0, fill=(110, 70, 50), outline=INK, w=8)
    bucket(c, 540, 1200, 420, None, "£6.50", col=(240, 140, 50))
    c.text(540, 1270, "MEDIUM", F(XB, 44), col=WHITE)
    s = ease_back(prog(t, ct("L5", 0) + 0.6, ct("L5", 0) + 0.9))
    tag(c, 540, 300, "SOLD: 0", F(XB, 60), s=s, bg=WHITE, col=INK)
    if t > ct("L5", 1): tag(c, 540, 440, "NEVER ITS JOB", F(XB, 56), s=ease_back(prog(t, ct("L5", 1), ct("L5", 1) + 0.3)), bg=ORANGE, col=WHITE)
    return c

def duck(c, x, y, s):
    c.ellipse(x, y, 0.6 * s, 0.32 * s, fill=(150, 110, 70), outline=INK, w=6)
    c.circle(x + 0.45 * s, y - 0.4 * s, 0.22 * s, fill=(40, 110, 70), outline=INK, w=5)
    c.poly([(x + 0.62 * s, y - 0.42 * s), (x + 0.92 * s, y - 0.36 * s), (x + 0.62 * s, y - 0.3 * s)], fill=GOLD, outline=INK, w=4)
    c.circle(x + 0.5 * s, y - 0.46 * s, 0.04 * s, fill=INK, outline=None)

def S6(t):
    c = base(t, dark=False)
    s = ease_back(prog(t, ct("L6", 1), ct("L6", 1) + 0.35))
    if s > 0:
        c.text(540, 300, "THE DECOY", F(XB, max(1, 110 * s)), col=INK)
        c.text(540, 430, "EFFECT", F(XB, max(1, 140 * s)), col=ORANGE)
    duck(c, 540, 700 + math.sin(t * 3) * 10, 200 * max(0.01, s))
    k2 = ease_back(prog(t, ct("L6", 2), ct("L6", 2) + 0.3)); k3 = ease_back(prog(t, ct("L6", 4), ct("L6", 4) + 0.35))
    if k2 > 0:
        c.rrect(140, 950, 480, 1260, 24, fill=(235, 232, 225), outline=INK, w=6)
        c.text(310, 1040, "WORSE", F(XB, 48), col=GREY2)
        c.text(310, 1150, "OPTION", F(XB, 44), col=GREY2)
    if k3 > 0:
        glow = 0.5 + 0.5 * math.sin(t * 6)
        def g(l): l.rrect(570, 920, 970, 1290, 34, fill=(255, 220, 100, int(120 * glow)), outline=None)
        c.overlay(g)
        c.rrect(600, 950, 940, 1260, 24, fill=WHITE, outline=INK, w=6)
        c.text(770, 1040, "LOOKS", F(XB, 48), col=INK)
        c.text(770, 1150, "AMAZING", F(XB, 44), col=(60, 180, 110))
        c.line([(490, 1105), (585, 1105)], INK, 8); c.poly([(585, 1085), (610, 1105), (585, 1125)], fill=INK, outline=INK, w=3)
    return c

def offer(c, x, y, title, price, s, hl=False, dim=False):
    if s <= 0.01: return
    w, h = 290 * s, 420 * s
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 24, fill=(255, 245, 210) if hl else WHITE, outline=ORANGE if hl else INK, w=8 if hl else 6)
    if s > 0.8:
        for i, ln in enumerate(title.split("\n")):
            c.text(x, y - 110 + i * 60, ln, F(XB, 46), col=GREY2 if dim else INK)
        c.text(x, y + 110, price, F(XB, 64), col=GREY2 if dim else ORANGE)

def S7(t):
    c = base(t, dark=False)
    c.text(540, 240, "Ariely, Predictably Irrational (2008)", F(BD, 34), col=GREY)
    c.text(540, 330, "an old magazine offer", F(CV, 64), col=INK) if t > ct("L7", 1) else None
    offer(c, 220, 800, "WEB\nONLY", "$59", ease_back(prog(t, ct("L7", 3), ct("L7", 3) + 0.3)))
    offer(c, 540, 800, "PRINT\nONLY", "$125", ease_back(prog(t, ct("L7", 4), ct("L7", 4) + 0.3)), dim=t > ct("L7", 6))
    offer(c, 860, 800, "PRINT\n+ WEB", "$125", ease_back(prog(t, ct("L7", 5), ct("L7", 5) + 0.3)), hl=t > ct("L7", 6))
    if t > ct("L7", 6) + 0.3: tag(c, 540, 1130, "SAME PRICE?!", F(XB, 56), s=ease_back(prog(t, ct("L7", 6) + 0.3, ct("L7", 6) + 0.6)), bg=KETCHUP, col=WHITE)
    return c

def S8(t):
    c = base(t, dark=False)
    c.text(540, 220, "who picked PRINT + WEB?", F(BD, 44), col=INK)
    for k, (lab, pct, st) in enumerate((("WITH the decoy", 84, ct("L8", 1)), ("WITHOUT it", 32, ct("L8", 4)))):
        g = ease_out(prog(t, st, st + 0.9))
        x = 330 + k * 420; base_y = 1180; hgt = 700 * pct / 100 * g
        c.rrect(x - 110, base_y - 700, x + 110, base_y, 18, fill=(235, 232, 225), outline=INK, w=5)
        if g > 0:
            c.rrect(x - 110, base_y - max(30, hgt), x + 110, base_y, 18, fill=ORANGE if k == 0 else GREY2, outline=INK, w=5)
            c.text(x, base_y - hgt - 60, f"{int(round(pct * g))}%", F(XB, 72), col=ORANGE if k == 0 else INK)
        c.text(x, base_y + 60, lab, F(XB, 38), col=INK)
    c.text(540, 1330 - 1330 + 300, "", F(BD, 10), col=INK)
    c.text(540, 290, "~100 MIT students, a classroom demo", F(BD, 30), col=GREY)
    return c

def S9(t):
    c = base(t, dark=False)
    if t < ct("L9", 2): tag(c, 540, 260, "A FAIR NOTE", F(XB, 54), s=ease_back(prog(t, 0.1, 0.4)), bg=WHITE, col=INK)
    else: tag(c, 540, 260, "WEAKER IN REAL LIFE", F(XB, 54), s=ease_back(prog(t, ct("L9", 2), ct("L9", 2) + 0.3)), bg=WHITE, col=INK)
    if t < ct("L9", 3):
        k = ease_back(prog(t, ct("L9", 1), ct("L9", 1) + 0.3))
        if k > 0:
            c.rrect(240, 560, 840, 1000, 30, fill=WHITE, outline=INK, w=6)
            c.text(540, 680, "real products,", F(XB, 54), col=INK)
            c.text(540, 780, "real choices:", F(XB, 54), col=INK)
            c.text(540, 900, "smaller effect", F(XB, 58), col=ORANGE)
    c.text(540, 360, "Frederick, Lee & Baskin (2014)", F(BD, 32), col=GREY) if t > ct("L9", 2) else None
    if t > ct("L9", 3):
        items = [(270, 700, "COFFEE"), (810, 700, "PHONE PLANS"), (270, 1060, "SUBSCRIPTIONS"), (810, 1060, "MEAL DEALS")]
        for i, (x, y, lab) in enumerate(items):
            s = ease_back(prog(t, ct("L9", 3) + i * 0.25, ct("L9", 3) + 0.3 + i * 0.25))
            if s <= 0: continue
            c.rrect(x - 230 * s, y - 130 * s, x + 230 * s, y + 130 * s, 24, fill=WHITE, outline=INK, w=6)
            for j in range(3):
                c.rrect(x - 150 + j * 110 - 30 * s, y - 20 - j * 20, x - 150 + j * 110 + 30 * s, y + 60, 8, fill=[GREY2, ORANGE, RED2][j], outline=INK, w=4)
            c.text(x, y - 90, lab, F(XB, 32), col=INK)
    return c

def S10(t):
    c = base(t)
    bucket(c, SM[0], SM[1], SM[2], "SMALL", "£3")
    bucket(c, LG[0], LG[1], LG[2], "LARGE", "£7")
    bucket(c, MD[0], MD[1], MD[2], None, "£6.50", col=(240, 140, 50))
    cov = ease_out(prog(t, ct("L10", 1), ct("L10", 1) + 0.5))
    if cov > 0:
        y = lerp(-300, 1000, cov)
        c.rrect(MD[0] - 170, y - 260, MD[0] + 170, y + 260, 20, fill=(40, 40, 50), outline=INK, w=8)
        c.text(MD[0], y, "?", F(XB, 160), col=WHITE)
    if t > ct("L10", 3):
        bubble(c, 540, 560, 900, 170, "still want the large?", F(XB, 50), tail=(0, 1), scale=ease_back(prog(t, ct("L10", 3), ct("L10", 3) + 0.3)))
    return c

def S11(t):
    c = base(t, dark=False)
    stickman(c, 420, 1360, 480, dict(ra=(60, -80)), face="smile", look=(1, -0.3))
    bucket(c, 600, 1060, 200, col=RED2)
    for i in range(4):
        k = ease_back(prog(t, ct("L11", 2) + i * 0.15, ct("L11", 2) + 0.3 + i * 0.15))
        if k > 0:
            c.circle(820, 1300 - i * 50, 60 * k, fill=GOLD, outline=INK, w=5)
            c.text(820, 1300 - i * 50, "£", F(XB, 50), col=(170, 120, 20))
    if t > ct("L11", 2): tag(c, 820, 940, "+£4", F(XB, 64), s=ease_back(prog(t, ct("L11", 2), ct("L11", 2) + 0.3)), bg=(60, 180, 110), col=WHITE)
    e = ease_back(prog(t, ct("L11", 2) + 0.8, ct("L11", 2) + 1.15))
    if e > 0:
        def band(l): l.rrect(60, 300, 1020, 620, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 405, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 530, "spot the decoy", F(CV, 64), col=ORANGE)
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
