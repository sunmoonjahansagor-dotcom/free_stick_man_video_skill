#!/usr/bin/env python3
"""ZunuTales Ep.3 — "Why Nobody Helped" (bystander effect + the fix). Reuses the Ep.1 rig.
  python3 render_ep03.py still 12.0 out.png
  python3 render_ep03.py video build/silent.mp4
"""
import json, math, os, sys, subprocess
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), "zunutales_ep01_stain_nobody_saw")):
    sys.path.insert(0, p)
import render as R
from render import (Canvas, stickman, clamp, lerp, ease, ease_out, ease_back, prog, mix, spotlight, tag, bubble,
                    paper_bg, font, INK, PAPER, ORANGE, TEAL, WHITE, GREY, KETCHUP, SPOT, NIGHT, W, H, SS)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
R.TL = TL
FPS = TL["format"]["fps"]; DUR = TL["format"]["duration"]
SKY = (196, 226, 245)
GREEN = (60, 180, 110)
REDHAT = (220, 50, 50)
GROUND = 1400

# ---------------------------------------------------------------- crowd
# (x, feet_y, height, shirt, who)   who: "zunu" | "red" | "other"
BACK = [(60 + i * 88, 1150, 300, c, "other") for i, c in enumerate(
    [(170, 200, 230), (240, 200, 160), (200, 230, 190), (230, 190, 220), (250, 230, 160), (180, 180, 200),
     (210, 240, 240), (240, 210, 200), (190, 210, 170), (220, 220, 240), (250, 200, 210), (200, 190, 240)])]
FRONT = [(80, 1300, 390, (200, 220, 250), "other"), (220, 1300, 400, WHITE, "zunu"), (360, 1300, 380, (245, 215, 170), "other"),
         (720, 1300, 385, (190, 235, 200), "other"), (850, 1300, 395, (235, 235, 240), "red"), (990, 1300, 380, (230, 200, 240), "other"),
         (300, 1230, 340, (210, 200, 230), "other"), (780, 1230, 340, (240, 225, 190), "other")]
CROWD = BACK + FRONT[6:] + FRONT[:6]   # draw order: back to front  (12 + 8 = 20 people)

def red_hat(c, info):
    hx, hy = info["head"]; hr = info["hr"]
    c.d.chord([*c.P(hx - hr * 1.05, hy - hr * 1.15), *c.P(hx + hr * 1.05, hy + hr * 0.6)], 180, 360, fill=REDHAT)
    c.rrect(hx - hr * 1.15, hy - hr * 0.35, hx + hr * 1.15, hy - hr * 0.12, hr * 0.1, fill=(170, 30, 30), outline=None)
    c.circle(hx, hy - hr * 1.12, hr * 0.2, fill=WHITE, outline=None)

def person(c, x, y, h, shirt, who, pose=None, face="neutral", look=(0, 0), **kw):
    w = "zunu" if who == "zunu" else "other"
    info = stickman(c, x, y, h, pose, face=face, look=look, who=w, scarf=(who == "zunu"), shirt=shirt, **kw)
    if who == "red": red_hat(c, info)
    return info

def draw_crowd(c, faces="neutral", look_fn=None, pose_fn=None, skip=(), bubbles=None, t=0.0):
    out = {}
    for i, (x, y, h, sh, who) in enumerate(CROWD):
        if i in skip: continue
        lk = look_fn(i, x) if look_fn else ((540 - x) / 540, 0.4)
        ps = pose_fn(i, who) if pose_fn else None
        fc = faces(i, who) if callable(faces) else faces
        out[i] = person(c, x, y, h, sh, who, ps, face=fc, look=lk)
    return out

def downed(c, fx, fy, s, ang=90.0, torso=None, face="closed"):
    """Simple stick figure rotated about its feet. ang 0 = standing, 90 = lying (head to the right).
    torso: extra angle of the torso relative to the legs (for sitting up)."""
    a = math.radians(ang); ta = math.radians(ang if torso is None else torso)
    def rot(px, py, aa, ox, oy):  # px,py offsets in 'up' frame (y negative = up)
        return ox + px * math.cos(aa) - py * math.sin(aa), oy + px * math.sin(aa) + py * math.cos(aa)
    w = 0.03 * s
    hip = rot(0, -0.40 * s, a, fx, fy)
    for dx in (-0.04, 0.04):
        c.line([rot(dx * s, 0, a, fx, fy), hip], INK, w)
    sh = rot(0, -0.32 * s, ta, *hip); head = rot(0, -0.47 * s, ta, *hip)
    nx, ny = math.cos(ta) * 0.085 * s, math.sin(ta) * 0.085 * s
    c.poly([(hip[0] - nx, hip[1] - ny), (hip[0] + nx, hip[1] + ny), (sh[0] + nx, sh[1] + ny), (sh[0] - nx, sh[1] - ny)], fill=(240, 220, 200), outline=INK, w=w * 0.8)
    for arm in (-1, 1):
        c.line([rot(arm * 0.085 * s, 0.02 * s, ta, *sh), rot(arm * 0.15 * s, 0.14 * s, ta, *sh), rot(arm * 0.13 * s, 0.30 * s, ta, *sh)], INK, w)
    c.circle(head[0], head[1], 0.125 * s, fill=WHITE, outline=INK, w=w)
    ex = 0.045 * s
    for sgn in (-1, 1):
        e = rot(sgn * ex, -0.01 * s, ta, *head)
        if face == "closed": c.line([(e[0] - 0.02 * s, e[1]), (e[0] + 0.02 * s, e[1])], INK, w * 0.5)
        else: c.circle(e[0], e[1], 0.014 * s, fill=INK, outline=None)
    if face == "smile":
        m = rot(0, 0.03 * s, ta, *head); c.arc(m[0], m[1] - 0.02 * s, 0.035 * s, 20, 160, INK, w * 0.5)
    return dict(head=head, hip=hip)

def street(c, freeze=0.0):
    c.d.rectangle([0, 0, W * SS, H * SS], fill=SKY + (255,))
    cols = [(244, 214, 180), (210, 196, 230), (245, 190, 170), (190, 220, 210), (240, 225, 160)]
    for i, (bx, bw, bh) in enumerate([(-40, 240, 760), (190, 200, 600), (380, 260, 860), (630, 200, 660), (820, 300, 800)]):
        c.rrect(bx, 1150 - bh, bx + bw, 1160, 6, fill=cols[i], outline=INK, w=6)
        for wy in range(1150 - bh + 60, 1080, 120):
            for wx in range(bx + 34, bx + bw - 50, 78):
                c.rrect(wx, wy, wx + 40, wy + 60, 6, fill=(170, 200, 230), outline=INK, w=4)
    c.rrect(-60, 1150, 1140, 2000, 0, fill=(205, 200, 195), outline=None)
    c.line([(-60, 1152), (1140, 1152)], INK, 6)
    for x in range(-40, 1140, 160):
        c.line([(x, 1700), (x + 90, 1700)], (180, 175, 170), 8)
    if freeze > 0:
        def f(l): l.rrect(-200, -200, 1300, 2200, 0, fill=(120, 140, 170, 90), outline=None)
        c.overlay(f, freeze)

def think(c, x, y, s, txt="", fnt=None):
    if s <= 0.01: return
    c.circle(x - 30 * s, y + 70 * s, 9 * s, fill=WHITE, outline=INK, w=4)
    c.circle(x - 14 * s, y + 52 * s, 13 * s, fill=WHITE, outline=INK, w=4)
    tw = (fnt.getlength(txt) / SS / c.z + 40) if (txt and fnt) else 80
    c.rrect(x - tw / 2 * s, y - 36 * s, x + tw / 2 * s, y + 36 * s, 30 * s, fill=WHITE, outline=INK, w=5)
    if s > 0.7 and txt: c.text(x, y + 2, txt, fnt, col=INK)

def phone_in(c, hand, u, glow=0.0):
    x, y = hand
    c.rrect(x - 0.03 * u, y - 0.07 * u, x + 0.03 * u, y + 0.02 * u, 0.01 * u, fill=(90, 110, 150) if glow == 0 else (150, 220, 255), outline=INK, w=0.01 * u)

def check(c, x, y, s, col=GREEN):
    c.line([(x - 0.5 * s, y), (x - 0.1 * s, y + 0.4 * s), (x + 0.6 * s, y - 0.5 * s)], col, 0.22 * s)

def cross(c, x, y, s, k=1.0):
    c.line([(x - s, y - s), (x - s + 2 * s * min(1, k * 2), y - s + 2 * s * min(1, k * 2))], KETCHUP, s * 0.22)
    if k > 0.5: c.line([(x + s, y - s), (x + s - 2 * s * (k - 0.5) * 2, y - s + 2 * s * (k - 0.5) * 2)], KETCHUP, s * 0.22)

# ---------------------------------------------------------------- scenes
def S1(t):  # collapse; camera pulls out to 20 witnesses
    c = Canvas(SKY)
    z = lerp(1.9, 1.0, ease(prog(t, 1.4, 2.4)))
    c.cam(lerp(420, 540, ease(prog(t, 1.4, 2.4))), lerp(1020, 900, ease(prog(t, 1.4, 2.4))), z)
    street(c)
    turn = ease(prog(t, 1.9, 2.2))
    if t > 1.3:
        draw_crowd(c, faces=lambda i, w: "wide" if turn > 0.5 else "neutral",
                   look_fn=lambda i, x: (lerp(1 if i % 2 else -1, (540 - x) / 400, turn), lerp(0, 0.6, turn)))
    fall = ease(prog(t, 0.5, 0.8))
    if t < 0.5:
        stickman(c, 380, 1330, 380, dict(la=(-20, 120), ra=(30, -10)), face="worried", who="guy", scarf=False, shirt=(240, 220, 200), sweat=t)
    else:
        downed(c, 380, 1330, 380, ang=90 * fall, face="closed")
    if t > 0.55 and t < 1.2:
        k = prog(t, 0.55, 1.2)
        for i in range(5):
            a = math.radians(-160 + i * 35)
            c.line([(520 + math.cos(a) * 60 * (1 + k), 1310 + math.sin(a) * 40 * (1 + k)), (520 + math.cos(a) * 90 * (1 + k), 1310 + math.sin(a) * 60 * (1 + k))], INK, 6)
    s = ease_back(prog(t, 2.35, 2.6))
    if s > 0: tag(c, 540, 560, "20 WITNESSES", font("Poppins-ExtraBold.ttf", 58), s=s, bg=ORANGE, col=WHITE)
    return c

BUB_ORDER = [19, 13, 9, 16, 4, 17, 0, 14, 11, 18, 7, 15]
def S2(t):  # everyone thinks the same thing: thought bubbles pop
    c = Canvas(SKY); c.cam(540, lerp(900, 860, ease(t / 3.3)), lerp(1.0, 1.04, ease(t / 3.3)))
    street(c)
    infos = draw_crowd(c, faces="neutral")
    downed(c, 380, 1330, 380, 90)
    for k, i in enumerate(BUB_ORDER):
        s = ease_back(prog(t, 0.55 + k * 0.12, 0.8 + k * 0.12))
        if i in infos:
            hx, hy = infos[i]["head"]
            think(c, hx + 40, hy - 130, s * 1.15)
            if s > 0.9: c.text(hx + 40, hy - 130, "...", font("Poppins-ExtraBold.ttf", 46), col=INK)
    return c

def S3(t):  # "someone else will call" — the freeze
    c = Canvas(SKY); c.cam(540, 820, lerp(1.04, 1.12, ease(t / 2.2)))
    street(c, freeze=ease(prog(t, 0.0, 0.5)))
    infos = draw_crowd(c, faces="neutral", look_fn=lambda i, x: (0, 0))
    downed(c, 380, 1330, 380, 90)
    for k, i in enumerate(BUB_ORDER[:8]):
        if i in infos:
            hx, hy = infos[i]["head"]
            think(c, hx + 40, hy - 130, 1.15)
            c.text(hx + 40, hy - 130, "...", font("Poppins-ExtraBold.ttf", 46), col=INK)
    s = ease_back(prog(t, 0.15, 0.45))
    if s > 0:
        def band(l): l.rrect(70, 330, 1010, 560, 36, fill=(255, 255, 255, 245), outline=None)
        c.overlay(band, min(1, s))
        c.text(540, 400, "\u201cSOMEONE ELSE", font("Poppins-ExtraBold.ttf", max(1, 74 * s)), col=INK)
        c.text(540, 490, "WILL CALL.\u201d", font("Poppins-ExtraBold.ttf", max(1, 74 * s)), col=ORANGE)
    return c

def S4(t):  # concept card: alone vs group (Darley & Latané 1968)
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, 960, lerp(1.0, 1.03, ease(t / 8.8)))
    s = ease_back(prog(t, 0.2, 0.5))
    if s > 0:
        c.text(540, 250, "THE BYSTANDER", font("Poppins-ExtraBold.ttf", max(1, 84 * s)), col=INK)
        c.text(540, 355, "EFFECT", font("Poppins-ExtraBold.ttf", max(1, 110 * s)), col=ORANGE)
    if t > 0.8: c.text(540, 445, "classic studies: Darley & Latané, 1968", font("Caveat.ttf", 50), col=GREY)
    # panels
    a = ease_back(prog(t, 3.3, 3.6)); b = ease_back(prog(t, 6.8, 7.1))
    for k, (px, lab, sc) in enumerate(((290, "ALONE", a), (790, "IN A GROUP", b))):
        if sc <= 0: continue
        c.rrect(px - 230 * sc, 560, px + 230 * sc, 1290, 30, fill=WHITE, outline=INK, w=7)
        if sc > 0.8: c.text(px, 630, lab, font("Poppins-ExtraBold.ttf", 52), col=ORANGE if k == 0 else INK)
    if a > 0.8:
        downed(c, 210, 1200, 230, 90)
        run = ease(prog(t, 5.0, 5.6))
        info = stickman(c, lerp(400, 330, run), 1220, 300, dict(la=(-60 * run, 60 * run), ra=(60, -60)) if run < 1 else dict(la=(-150, 40), ra=(-120, 30)),
                        face="wide" if run > 0 else "neutral", look=(-1, 0.6), who="other", scarf=False, shirt=(200, 230, 250))
        if run >= 1: check(c, 290, 820, 90)
    if b > 0.8:
        downed(c, 700, 1200, 230, 90)
        for j, (x, y) in enumerate(((640, 1080), (720, 1060), (800, 1080), (880, 1060), (940, 1220))):
            stickman(c, x, y, 220, None, face="neutral", look=((-1) ** j, 0), who="other", scarf=False, shirt=(230, 225, 245))
        q = ease_back(prog(t, 7.3, 7.6))
        if q > 0: c.text(790, 790, "?  ?  ?", font("Poppins-ExtraBold.ttf", max(1, 80 * q)), col=GREY)
    return c

def S5(t):  # more eyes, less "my job"
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, 900, 1.0)
    n = 1 + int(19 * ease(prog(t, 0.15, 1.5)))
    cx, cy, r = 540, 900, 290
    for i in range(n):
        a0 = -90 + 360 * i / n; a1 = -90 + 360 * (i + 1) / n
        X, Y = c.P(cx, cy); RR = r * SS
        c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], a0, a1, fill=ORANGE if i == 0 else (232, 228, 220), outline=INK, width=c.L(5))
    c.text(cx, 300, "FEELS LIKE MY JOB:", font("Poppins-ExtraBold.ttf", 56), col=INK)
    c.text(cx, 400, f"{100 / n:.0f}%", font("Poppins-ExtraBold.ttf", 90), col=ORANGE)
    # eyes ring
    for i in range(n):
        a = math.radians(-90 + 360 * i / 20)
        ex, ey = cx + math.cos(a) * (r + 80), cy + math.sin(a) * (r + 80)
        R.eye(c, ex, ey, 34, 1.0, cx, cy)
    if t > 1.6: c.text(540, 1330, "(an illustration, not a measurement)", font("Caveat.ttf", 46), col=GREY)
    return c

def S6(t):  # Zunu reaches for his phone... stops
    c = Canvas(SKY)
    c.cam(lerp(270, 470, ease(prog(t, 4.9, 5.8))), 940, lerp(1.75, 1.15, ease(prog(t, 4.9, 5.8))))
    street(c)
    reach = ease(prog(t, 1.4, 2.4)); stop = prog(t, 3.2, 3.4)
    def pose_fn(i, who):
        if who == "zunu":
            k = reach if t < 3.2 else reach
            return dict(la=(-20, 20), ra=(lerp(20, -10, k), lerp(10, -120, k)))
        r_ = ease(prog(t, 5.0, 5.6))
        return dict(ra=(lerp(20, -10, r_), lerp(10, -110, r_)))
    infos = draw_crowd(c, faces=lambda i, w: ("worried" if t > 3.3 else "neutral") if w == "zunu" else "neutral", pose_fn=pose_fn,
                       look_fn=lambda i, x: (1, 0.6) if CROWD[i][4] == "zunu" else ((540 - x) / 540, 0.4))
    downed(c, 380, 1330, 380, 90)
    for i, inf in infos.items():
        who = CROWD[i][4]
        if who == "zunu" and reach > 0.3:
            phone_in(c, inf["hands"]["r"], inf["u"])
        elif who != "zunu" and t > 5.2:
            phone_in(c, inf["hands"]["r"], inf["u"])
    zi = [i for i in infos if CROWD[i][4] == "zunu"][0]; zh = infos[zi]["head"]
    if 3.25 < t < 4.2:
        c.text(zh[0] + 90, zh[1] - 110, "!", font("Poppins-ExtraBold.ttf", 90), col=ORANGE)
    s = ease_back(prog(t, 4.5, 4.8))
    if s > 0:
        f = font("Poppins-ExtraBold.ttf", 30)
        think(c, zh[0] + 150, zh[1] - 150, s, "SURELY SOMEONE CALLED", f)
    if t > 5.6:
        tag(c, 540, 520, "EVERYONE IS WAITING", font("Poppins-ExtraBold.ttf", 50), s=ease_back(prog(t, 5.6, 5.9)), bg=INK, col=WHITE)
    return c

def S7(t):  # real CCTV: someone helps ~9 out of 10 times (Philpot et al., 2020)
    c = Canvas((24, 30, 48)); c.cam(540, 960, lerp(1.0, 1.04, ease(t / 7.7)))
    s = ease_back(prog(t, 0.6, 0.9))
    if s > 0: c.text(540, 250, "REAL STREET CAMERAS", font("Poppins-ExtraBold.ttf", max(1, 64 * s)), col=WHITE)
    for k in range(10):
        col, row = k % 2, k // 2
        x0, y0 = 150 + col * 400, 330 + row * 180
        on = prog(t, 1.6 + k * 0.1, 1.8 + k * 0.1)
        if on <= 0: continue
        helped = k != 6 and t > 4.7 + (k if k < 6 else k - 1) * 0.22
        fill = (40, 120, 80) if helped else (70, 80, 100)
        c.rrect(x0, y0, x0 + 380, y0 + 160, 14, fill=fill, outline=(150, 160, 180), w=6)
        c.text(x0 + 30, y0 + 25, "REC", font("Poppins-Bold.ttf", 20), col=KETCHUP, anchor="lm")
        stickman(c, x0 + 130, y0 + 140, 90, dict(la=(-80, 0), ra=(80, 0)) if helped else None, face="neutral", who="other", scarf=False, shirt=(220, 220, 230), line_col=(230, 230, 240))
        stickman(c, x0 + 190, y0 + 140, 90, None, face="neutral", who="other", scarf=False, shirt=(200, 200, 210), line_col=(230, 230, 240))
        if helped: check(c, x0 + 300, y0 + 80, 45, col=(120, 255, 160))
    n = ease_back(prog(t, 6.8, 7.1))
    if n > 0:
        def band(l): l.rrect(140, 1225, 940, 1345, 30, fill=(255, 255, 255, 235), outline=None)
        c.overlay(band, min(1, n))
        c.text(540, 1285, "SOMEONE HELPED: ~9 IN 10", font("Poppins-ExtraBold.ttf", max(1, 54 * n)), col=GREEN)
    if t > 2.2: c.text(540, 1700, "Philpot et al., 2020 — 219 real conflicts, 3 cities", font("Poppins-Bold.ttf", 28), col=(170, 180, 200))
    return c

def S8(t):  # don't shout "somebody call!"
    c = Canvas(SKY); c.cam(540, 880, 1.0)
    street(c)
    confused = t > 2.3
    infos = draw_crowd(c, faces=lambda i, w: "smile" if False else ("worried" if confused and w != "zunu" else "shock" if w == "zunu" and 1.8 < t < 3.0 else "neutral"),
                       pose_fn=lambda i, w: dict(la=(-150, 20), ra=(150, -20)) if w == "zunu" and 1.8 < t < 3.0 else None,
                       look_fn=lambda i, x: ((-1) ** i, 0) if confused else ((540 - x) / 540, 0.4))
    downed(c, 380, 1330, 380, 90)
    zi = [i for i in infos if CROWD[i][4] == "zunu"][0]; zh = infos[zi]["head"]
    s = ease_back(prog(t, 1.8, 2.05))
    if s > 0: bubble(c, 420, 640, 560, 150, "SOMEBODY CALL!", font("Poppins-ExtraBold.ttf", 56), tail=(-1, 1), scale=s)
    if confused:
        for i, inf in infos.items():
            if CROWD[i][4] != "zunu" and i % 3 == 0:
                c.text(inf["head"][0] + 40, inf["head"][1] - 90, "?", font("Poppins-ExtraBold.ttf", 60), col=GREY)
    k = prog(t, 3.0, 3.35)
    if k > 0: cross(c, 420, 640, 120, k)
    return c

def S9(t):  # point at ONE person
    c = Canvas(SKY)
    pan = ease(prog(t, 1.2, 1.7))
    c.cam(lerp(380, 700, pan), lerp(1060, 960, pan), lerp(1.45, 1.6, pan))
    street(c)
    pt = ease_back(prog(t, 0.3, 0.55))
    def pose_fn(i, who):
        if who == "zunu": return dict(ra=(lerp(20, 100, pt), lerp(5, -10, pt)), la=(-20, 10))
        if who == "red" and t > 3.0: return dict(ra=(-20, -150 * ease(prog(t, 3.0, 3.3))))
        return None
    sp = ease(prog(t, 1.4, 1.6))
    if sp > 0:
        spotlight(c, 850, 200, 850, 1300, 130, 0.7 * sp)
    infos = draw_crowd(c, faces=lambda i, w: "smile" if w == "zunu" and pt > 0.5 else ("wide" if w == "red" and t > 1.5 else "neutral"),
                       pose_fn=pose_fn, look_fn=lambda i, x: (1, 0) if CROWD[i][4] == "zunu" else (-1, 0.2) if CROWD[i][4] == "red" else ((540 - x) / 540, 0.4))
    downed(c, 380, 1330, 380, 90)
    if sp > 0.5:
        ri = [i for i in infos if CROWD[i][4] == "red"][0]; rh = infos[ri]["head"]
        tag(c, rh[0], rh[1] - 180, "YOU.", font("Poppins-ExtraBold.ttf", 60), s=ease_back(prog(t, 1.45, 1.75)), bg=ORANGE, col=WHITE)
    if t > 3.0:
        ri = [i for i in infos if CROWD[i][4] == "red"][0]; rh = infos[ri]["head"]
        phone_in(c, infos[ri]["hands"]["r"], infos[ri]["u"], glow=1)
    return c

def S10(t):  # red hat dials, two run over, someone kneels
    c = Canvas(SKY); c.cam(560, 950, lerp(1.25, 1.15, ease(t / 3.7)))
    street(c)
    run = ease(prog(t, 1.1, 1.9)); kneel = ease(prog(t, 2.3, 2.7))
    skip = [i for i, p in enumerate(CROWD) if p[0] in (360, 720) and p[1] == 1400]
    draw_crowd(c, faces=lambda i, w: "smile" if w == "zunu" else "neutral", skip=skip,
               pose_fn=lambda i, w: dict(ra=(-20, -150)) if w == "red" else None,
               look_fn=lambda i, x: (-1, 0.5) if CROWD[i][4] == "red" else ((540 - x) / 540, 0.5))
    # red hat on the phone: call waves
    for k in range(3):
        a = ((t * 1.5) + k / 3) % 1
        c.arc(905, 930, 40 + 60 * a, 300, 360, mix(INK, SKY, a), 5)
    downed(c, 380, 1330, 380, 90)
    st = 0.4 * math.sin(t * 18) * (1 - run)
    stickman(c, lerp(-80, 300, run), 1330, 360, dict(ll=(-25 + 30 * st, 10), rl=(25 - 30 * st, -10), la=(-50, 30), ra=(50, -30)),
             face="wide", look=(1, 0.5), who="other", scarf=False, shirt=(245, 215, 170))
    if kneel > 0:
        stickman(c, lerp(lerp(1160, 760, run), 740, kneel), lerp(1330, 1370, kneel), lerp(360, 280, kneel),
                 dict(la=(-60, -30), ra=(-70, 0), ll=(-60 * kneel, 80 * kneel), rl=(20, 60 * kneel)),
                 face="worried", look=(-1, 1), who="other", scarf=False, shirt=(190, 235, 200))
    else:
        stickman(c, lerp(1160, 760, run), 1330, 360, dict(ll=(-25 - 30 * st, 10), rl=(25 + 30 * st, -10), la=(-50, 30), ra=(50, -30)),
                 face="wide", look=(-1, 0.5), who="other", scarf=False, shirt=(190, 235, 200))
    return c

def S11(t):  # twenty strangers into a team; end card
    c = Canvas(SKY); c.cam(540, lerp(900, 860, ease(t / 8.7)), lerp(1.08, 1.0, ease(t / 8.7)))
    street(c)
    gather = ease(prog(t, 1.2, 2.6))
    def look_fn(i, x): return ((540 - x) / 400, 0.6)
    for i, (x, y, h, sh, who) in enumerate(CROWD):
        tx = lerp(x, 540 + (x - 540) * 0.8, gather)
        person(c, tx, y, h, sh, who, dict(la=(-30, 20), ra=(30, -20)) if who != "red" else dict(ra=(-20, -150)),
               face="smile" if t > 2.2 else "neutral", look=look_fn(i, tx))
    sit = ease(prog(t, 0.6, 1.6))
    downed(c, 330, 1330, 380, 90, torso=lerp(90, 20, sit), face="smile" if sit > 0.8 else "closed")
    stickman(c, 740, 1370, 280, dict(la=(-70, -20), ra=(-80, 0), ll=(-60, 80), rl=(20, 60)), face="smile", look=(-1, 0.5), who="other", scarf=False, shirt=(190, 235, 200))
    s = ease_back(prog(t, 2.6, 2.9))
    if s > 0 and t < 6.0:
        tag(c, 540, 520, "20 STRANGERS = 1 TEAM", font("Poppins-ExtraBold.ttf", 52), s=s, bg=GREEN, col=WHITE)
    e = ease_back(prog(t, 6.0, 6.35))
    if e > 0:
        def band(l): l.rrect(60, 300, 1020, 640, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 420, "ZunuTales", font("Poppins-ExtraBold.ttf", max(1, 104 * e)), col=INK)
        c.text(540, 545, "be the one who points", font("Caveat.ttf", 64), col=ORANGE)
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

if __name__ == "__main__":
    if sys.argv[1] == "still":
        frame(int(round(float(sys.argv[2]) * FPS))).save(sys.argv[3])
    else:
        out = sys.argv[2]; n = int(DUR * FPS)
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        with Pool(4) as pool:
            for im in pool.imap(frame, range(n), chunksize=6):
                p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print("done", out)
