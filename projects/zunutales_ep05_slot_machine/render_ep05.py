#!/usr/bin/env python3
"""ZunuTales Ep.5 — "The Slot Machine in Your Pocket" (variable rewards). Reuses the Ep.1 rig.
  python3 render_ep05.py still 12.0 out.png
  python3 render_ep05.py sheet out.png 1,2,3
  python3 render_ep05.py video build/silent.mp4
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


SKYC = (196, 226, 245); GOLD = (245, 195, 60); GREY2 = (150, 150, 160)

def clock(c, x, y, r, minutes, hour=7):
    c.circle(x, y, r, fill=WHITE, outline=INK, w=8)
    for i in range(12):
        a = math.radians(i * 30)
        c.line([(x + math.sin(a) * r * 0.82, y - math.cos(a) * r * 0.82), (x + math.sin(a) * r * 0.92, y - math.cos(a) * r * 0.92)], INK, 5)
    am = math.radians(minutes * 6); ah = math.radians((hour % 12) * 30 + minutes * 0.5)
    c.line([(x, y), (x + math.sin(ah) * r * 0.5, y - math.cos(ah) * r * 0.5)], INK, 10)
    c.line([(x, y), (x + math.sin(am) * r * 0.78, y - math.cos(am) * r * 0.78)], ORANGE, 7)
    c.circle(x, y, 10, fill=INK, outline=None)

def couch(c, x, y):
    c.rrect(x - 330, y - 200, x + 330, y - 40, 40, fill=(110, 150, 200), outline=INK, w=8)
    c.rrect(x - 380, y - 120, x + 380, y + 20, 40, fill=(90, 130, 185), outline=INK, w=8)

def hphone(c, x, y, w, h, glow=0.0):
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 14, fill=(40, 44, 60), outline=INK, w=6)
    c.rrect(x - w / 2 + 9, y - h / 2 + 14, x + w / 2 - 9, y + h / 2 - 14, 6, fill=mix(WHITE, (190, 225, 255), glow), outline=None)

def screen_face(c, info, glow):
    if glow <= 0: return
    hx, hy = info["head"]; hr = info["hr"]
    def g(l): l.circle(hx, hy, hr * 1.4, fill=(160, 210, 255, int(90 * glow)), outline=None)
    c.overlay(g)

def S1(t):  # picks up phone to check the time
    c = Canvas((250, 238, 220)); paper_bg(c, col=(250, 238, 220)); c.cam(540, 960, 1.0)
    clock(c, 780, 420, 150, 0)
    couch(c, 540, 1360)
    lift = ease(prog(t, 0.2, 0.8))
    info = stickman(c, 420, 1300, 480, dict(ra=(lerp(20, 110, lift), lerp(10, -120, lift))), face="neutral", look=(1, 0.3 if lift > 0.5 else -0.2))
    hx, hy = info["hands"]["r"]
    hphone(c, hx + 20, hy - 30, 90, 160, glow=lift)
    if t > ct("L1", 1): pill(c, 380, 520, "just the time...", F(BD, 40), s=ease_back(prog(t, ct("L1", 1), ct("L1", 1) + 0.3)))
    return c

def S2(t):  # forty minutes later
    c = Canvas((60, 66, 96)); c.cam(540, 960, 1.0)
    spin = ease(prog(t, 0.1, 1.8))
    clock(c, 780, 420, 150, 40 * spin)
    couch(c, 540, 1360)
    info = stickman(c, 420, 1300, 480, dict(ra=(110, -120)), face="wide", look=(1, 0.3), blink=0)
    hx, hy = info["hands"]["r"]
    hphone(c, hx + 20, hy - 30, 90, 160, glow=1.0)
    screen_face(c, info, 0.8 + 0.2 * math.sin(t * 9))
    tag(c, 540, 220, "40 MINUTES LATER", F(XB, 56), s=ease_back(prog(t, 0.0, 0.3)), bg=ORANGE, col=WHITE)
    if t > ct("L2", 1): c.text(560, 700, "what time is it?", F(CV, 56), col=(220, 220, 240))
    return c

def pigeon(c, x, y, s, peck=0.0, sleep=False, look=1):
    by = y - 0.5 * s
    c.ellipse(x, by, 0.55 * s, 0.38 * s, fill=(170, 175, 190), outline=INK, w=6)
    c.ellipse(x - 0.1 * look * s, by, 0.3 * s, 0.2 * s, fill=(140, 145, 165), outline=INK, w=4)
    hx = x + look * (0.45 + 0.25 * peck) * s; hy = by - 0.35 * s + 0.35 * peck * s
    c.line([(x + look * 0.35 * s, by - 0.15 * s), (hx, hy)], (150, 155, 175), 0.2 * s)
    c.circle(hx, hy, 0.2 * s, fill=(170, 175, 190), outline=INK, w=5)
    c.poly([(hx + look * 0.17 * s, hy - 0.05 * s), (hx + look * 0.36 * s, hy + 0.03 * s), (hx + look * 0.17 * s, hy + 0.08 * s)], fill=ORANGE, outline=INK, w=3)
    if sleep: c.line([(hx + look * 0.03 * s, hy - 0.04 * s), (hx + look * 0.11 * s, hy - 0.04 * s)], INK, 4)
    else: c.circle(hx + look * 0.07 * s, hy - 0.05 * s, 0.045 * s, fill=INK, outline=None)
    for dx in (-0.1, 0.1):
        c.line([(x + dx * s, by + 0.35 * s), (x + dx * s, y), (x + dx * s + look * 0.1 * s, y)], ORANGE, 5)

def skinner_box(c, x, y, w, h, food=0.0, light=False):
    c.rrect(x - w / 2, y - h, x + w / 2, y, 16, fill=(235, 240, 245), outline=INK, w=8)
    kx, ky = x + w / 2 - 70, y - h * 0.55
    c.circle(kx, ky, 34, fill=ORANGE if light else (230, 190, 120), outline=INK, w=6)
    c.rrect(kx - 50, y - 120, kx + 10, y - 70, 8, fill=(200, 205, 215), outline=INK, w=5)
    if food > 0:
        for i in range(3): c.circle(kx - 35 + i * 14, y - 85 - food * 4, 8, fill=GOLD, outline=INK, w=2)
    return kx, ky

def S3(t):  # Skinner + pigeons
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    k = ease_back(prog(t, ct("L3", 1), ct("L3", 1) + 0.35))
    if k > 0: tag(c, 540, 260, "B. F. SKINNER", F(XB, 60), s=k, bg=INK, col=WHITE)
    info = stickman(c, 230, 1340, 420, dict(ra=(70, -40)), face="neutral", look=(1, 0), who="other", scarf=False, shirt=WHITE)
    hx, hy = info["head"]; hr = info["hr"]
    for sx in (-1, 1): c.circle(hx + sx * hr * 0.38, hy - hr * 0.05, hr * 0.3, fill=None, outline=INK, w=4)
    kx, ky = skinner_box(c, 700, 1340, 600, 560, food=0)
    pk = max(0, math.sin(t * 7)) if t > ct("L3", 3) else 0
    pigeon(c, 640, 1340, 220, peck=pk * 0.6)
    if t > ct("L3", 2): c.text(700, 680, "peck the key, get food", F(CV, 56), col=GREY)
    return c

def S4(t):  # every peck pays, then stops -> gives up
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    stop = ct("L4", 2)
    pecking = t < stop + 0.8
    ph = (t * 2) % 1
    pk = max(0, math.sin(ph * math.pi * 2)) if pecking else 0
    food = 1.0 if (pecking and t < stop and ph < 0.4) else 0
    skinner_box(c, 540, 1340, 760, 640, food=food, light=pk > 0.5)
    pigeon(c, 480, 1340, 260, peck=pk * 0.6, sleep=t > ct("L4", 3) + 0.3)
    tag(c, 540, 300, "EVERY PECK = FOOD", F(XB, 52), s=ease_back(prog(t, 0.1, 0.4)) * (1 if t < stop else 0), bg=GREEN, col=WHITE)
    if t > stop: tag(c, 540, 300, "FOOD STOPS", F(XB, 56), s=ease_back(prog(t, stop, stop + 0.3)), bg=KETCHUP, col=WHITE)
    if t > ct("L4", 3):
        for i in range(3):
            zz = (t * 0.8 + i * 0.33) % 1
            c.text(620 + zz * 120, 880 - zz * 200, "z", F(XB, int(40 + 30 * zz)), col=GREY2)
        c.text(540, 560, "...gave up", F(CV, 60), col=GREY)
    return c

def S5(t):  # random -> frantic
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    fast = t > ct("L5", 4)
    rate = 6.0 if fast else 2.5
    pk = max(0, math.sin(t * rate * math.pi))
    food = 1.0 if (int(t * 1.3) * 7919) % 5 == 0 and not t > ct("L5", 6) else 0
    skinner_box(c, 540, 1340, 760, 640, food=food, light=pk > 0.5)
    pigeon(c, 480 + (math.sin(t * 40) * 6 if fast else 0), 1340, 260, peck=pk * 0.6)
    tag(c, 540, 260, "FOOD AT RANDOM", F(XB, 56), s=ease_back(prog(t, ct("L5", 1), ct("L5", 1) + 0.3)), bg=ORANGE, col=WHITE)
    for k, (txt, x) in enumerate((("2 pecks...", 300), ("50 pecks...", 780))):
        s = ease_back(prog(t, ct("L5", 2 + k), ct("L5", 2 + k) + 0.3))
        pill(c, x, 420, txt, F(BD, 44), s=s)
    if t > ct("L5", 5): tag(c, 540, 560, "KEPT GOING", F(XB, 56), s=ease_back(prog(t, ct("L5", 5), ct("L5", 5) + 0.3)), bg=KETCHUP, col=WHITE)
    return c

SYM = ["heart", "blank", "msg", "blank", "star", "blank", "blank"]
def symbol(c, x, y, kind, s=1.0):
    if kind == "heart": heart(c, x, y, 90 * s)
    elif kind == "msg":
        c.rrect(x - 50 * s, y - 35 * s, x + 50 * s, y + 30 * s, 12, fill=TEAL, outline=INK, w=4)
        c.poly([(x - 20 * s, y + 28 * s), (x - 30 * s, y + 52 * s), (x, y + 28 * s)], fill=TEAL, outline=INK, w=4)
    elif kind == "star":
        pts = []
        for j in range(10):
            a = math.radians(-90 + j * 36); r = 50 * s if j % 2 == 0 else 22 * s
            pts.append((x + math.cos(a) * r, y + math.sin(a) * r))
        c.poly(pts, fill=GOLD, outline=INK, w=4)
    else:
        c.line([(x - 30 * s, y), (x + 30 * s, y)], GREY2, 8)

def slot_machine(c, x, y, t, spin_until, result, lever=0.0):
    c.rrect(x - 300, y - 360, x + 300, y + 360, 40, fill=KETCHUP, outline=INK, w=10)
    c.rrect(x - 240, y - 200, x + 240, y + 40, 20, fill=WHITE, outline=INK, w=8)
    for i in range(3):
        rx = x - 160 + i * 160
        c.line([(rx + 80, y - 200), (rx + 80, y + 40)], INK, 4) if i < 2 else None
        if t < spin_until + i * 0.3:
            kind = SYM[int(t * 14 + i * 3) % len(SYM)]
            symbol(c, rx, y - 80 + ((t * 900) % 120) - 60, kind, 0.8)
        else:
            symbol(c, rx, y - 80, result[i])
    c.rrect(x - 200, y + 120, x + 200, y + 260, 20, fill=GOLD, outline=INK, w=6)
    c.text(x, y + 190, "PULL", F(XB, 56), col=INK)
    lx = x + 300
    ay = lerp(y - 360, y - 40, lever)
    c.line([(lx, y - 60), (lx + 90, y - 60), (lx + 90, ay)], INK, 16)
    c.circle(lx + 90, ay, 40, fill=KETCHUP, outline=INK, w=6)

def S6(t):  # variable reward = slot machine
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    s = ease_back(prog(t, ct("L6", 1), ct("L6", 1) + 0.35))
    if s > 0:
        c.text(540, 230, "VARIABLE", F(XB, max(1, 100 * s)), col=INK)
        c.text(540, 340, "REWARD", F(XB, max(1, 120 * s)), col=ORANGE)
    st = ct("L6", 3)
    if t > st - 0.4:
        lever = math.sin(prog(t, st - 0.4, st + 0.1) * math.pi)
        slot_machine(c, 500, 900, t, st + 0.6, ["star", "star", "star"], lever)
        if t > st + 1.4:
            for i in range(12):
                a = math.radians(i * 30); r = 380 + 30 * math.sin(t * 6)
                c.circle(500 + math.cos(a) * r, 820 + math.sin(a) * r * 0.9, 14, fill=GOLD, outline=INK, w=3)
    else:
        pigeon(c, 540, 1100, 300, peck=max(0, math.sin(t * 15)) * 0.6)
    return c

def feed_screen(c, x, y, w, h, kind, pull):
    phone(c, x, y, w, h, glow=0.0)
    top = y - h / 2 + 70
    if pull > 0.05:
        a = t_spin = pull * 720
        for i in range(8):
            aa = math.radians(i * 45 + a)
            c.line([(x + math.cos(aa) * 20, top + 60 + math.sin(aa) * 20), (x + math.cos(aa) * 36, top + 60 + math.sin(aa) * 36)], GREY2, 6)
    off = 140 * pull
    for i in range(4):
        yy = top + 40 + off + i * 170
        if yy > y + h / 2 - 120: break
        c.rrect(x - w / 2 + 50, yy, x + w / 2 - 50, yy + 140, 16, fill=(240, 240, 245), outline=INK, w=4)
        if i == 0 and kind != "blank": symbol(c, x, yy + 70, kind)

def S7(t):  # pull to refresh
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    pulls = [(ct("L7", 1), "blank"), (ct("L7", 2) + 0.2, "blank"), (ct("L7", 3), "heart"), (ct("L7", 4), "msg"), (ct("L7", 5), "star")]
    kind = "blank"; pull = 0.0
    for st, kd in pulls:
        if t >= st:
            kind = kd if t > st + 0.6 else "blank"
            pull = math.sin(clamp((t - st) / 0.6) * math.pi)
    feed_screen(c, 540, 860, 560, 1000, kind, pull)
    stickman(c, 900, 1360, 300, dict(la=(-110, 40)), face="smile" if kind in ("heart", "msg", "star") else "neutral", look=(-1, -0.6))
    hand_y = 420 + 200 * pull
    c.circle(540, hand_y, 30, fill=(255, 225, 200), outline=INK, w=5)
    if t > ct("L7", 2): tag(c, 540, 260, "NOTHING..." if kind == "blank" else "SOMETHING!", F(XB, 56), s=1.0, bg=GREY2 if kind == "blank" else PINK, col=WHITE)
    return c

def S8(t):  # phone = slot machine
    c = Canvas((60, 66, 96)); c.cam(540, 960, 1.0)
    period = 1.1
    n = int(t / period); ph = (t % period) / period
    res = [["blank", "heart", "blank"], ["blank", "blank", "blank"], ["msg", "blank", "blank"], ["blank", "blank", "blank"]][n % 4]
    lever = math.sin(clamp(ph / 0.3) * math.pi)
    slot_machine(c, 500, 860, ph * period + n * period, n * period + 0.5, res, lever)
    c.rrect(200, 410, 800, 470, 20, fill=(40, 44, 60), outline=INK, w=6)
    c.text(500, 440, "your phone", F(BD, 34), col=WHITE)
    tag(c, 540, 230, "WHICH PULL PAYS?", F(XB, 56), s=ease_back(prog(t, 0.1, 0.4)), bg=WHITE, col=INK)
    return c

def S9(t):  # check at set times
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    tag(c, 540, 230, "NO MORE SURPRISES", F(XB, 54), s=ease_back(prog(t, ct("L9", 1), ct("L9", 1) + 0.3)), bg=GREEN, col=WHITE)
    clock(c, 540, 760, 260, (t * 20) % 60, 9)
    for k, (hh, lab) in enumerate(((9, "9:00"), (13, "1:00"), (18, "6:00"))):
        s = ease_back(prog(t, ct("L9", 2) + k * 0.3, ct("L9", 2) + 0.3 + k * 0.3))
        a = math.radians((hh % 12) * 30)
        px, py = 540 + math.sin(a) * 340, 760 - math.cos(a) * 340
        if s > 0:
            c.circle(px, py, 50 * s, fill=ORANGE, outline=INK, w=5)
            if s > 0.8: c.text(px, py, lab, F(XB, 30), col=WHITE)
    if t > ct("L9", 2): c.text(540, 1180, "check at set times", F(CV, 64), col=INK)
    return c

def toggle(c, x, y, on, lab):
    c.rrect(x - 70, y - 38, x + 70, y + 38, 38, fill=GREEN if on else (200, 200, 205), outline=INK, w=5)
    c.circle(x + (32 if on else -32), y, 30, fill=WHITE, outline=INK, w=5)
    c.text(x - 110, y, lab, F(XB, 42), col=INK, anchor="rm")

def S10(t):  # notifications off, phone out of reach
    c = Canvas(PAPER); paper_bg(c); c.cam(540, 960, 1.0)
    away = ease(prog(t, ct("L10", 2), ct("L10", 3) + 0.4))
    if away < 0.5:
        phone(c, 540, 820, 600, 920)
        for i, lab in enumerate(("likes", "promos", "app tips", "streaks")):
            toggle(c, 700, 560 + i * 140, t < ct("L10", 0) + 0.3 + i * 0.35, lab)
        c.text(540, 1180, "calls & family: ON", F(BD, 34), col=GREY)
    else:
        c.rrect(640, 520, 1000, 560, 8, fill=(170, 120, 80), outline=INK, w=6)
        phone(c, 820, 470, 90, 150)
        stickman(c, 380, 1360, 460, None, face="smile", look=(1, -1))
        tag(c, 540, 260, "OUT OF REACH", F(XB, 56), s=ease_back(prog(t, ct("L10", 3), ct("L10", 3) + 0.3)), bg=ORANGE, col=WHITE)
    return c

def S11(t):  # checks the time, puts it down, end card
    c = Canvas((250, 238, 220)); paper_bg(c, col=(250, 238, 220)); c.cam(540, 960, 1.0)
    clock(c, 780, 420, 150, 5)
    couch(c, 540, 1360)
    down = ease(prog(t, ct("L11", 2), ct("L11", 2) + 0.5))
    info = stickman(c, 420, 1300, 480, dict(ra=(lerp(110, 20, down), lerp(-120, 10, down))), face="smile", look=(1, -0.6) if t < ct("L11", 2) else (0, 0))
    hx, hy = info["hands"]["r"]
    if down < 1: hphone(c, hx + 20, hy - 30, 90, 160)
    else: c.rrect(690, 1270, 830, 1300, 10, fill=(40, 44, 60), outline=INK, w=5)
    e = ease_back(prog(t, ct("L11", 2) + 0.6, ct("L11", 2) + 0.95))
    if e > 0:
        def band(l): l.rrect(60, 620, 1020, 940, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 725, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 850, "pull less, live more", F(CV, 64), col=ORANGE)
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
