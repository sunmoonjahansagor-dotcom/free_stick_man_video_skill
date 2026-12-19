#!/usr/bin/env python3
"""ZunuTales Ep.2 — "Night-You vs Morning-You". Reuses the Ep.1 rig (../render.py).
  python3 render_ep02.py still 12.0 out.png
  python3 render_ep02.py video build/silent.mp4
"""
import json, math, os, sys, subprocess
from multiprocessing import Pool
from PIL import Image, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "zunutales_ep01_stain_nobody_saw"))  # repo layout
import render as R
from render import (Canvas, stickman, clamp, lerp, ease, ease_out, ease_back, prog, mix, spotlight, tag, bubble,
                    paper_bg, coffee_cup, font, INK, PAPER, ORANGE, WHITE, GREY, KETCHUP, SPOT, NIGHT, W, H, SS, DEFAULT_POSE)

TL = json.load(open(os.path.join(HERE, "timeline.json")))
R.TL = TL  # captions in render.py read this module-level timeline
FPS = TL["format"]["fps"]; DUR = TL["format"]["duration"]
HOODIE = (72, 70, 130)       # Night-Zunu's indigo shirt
PHONE = (120, 200, 255)
MOONGOLD = (255, 205, 90)
BEDROOM = (24, 28, 52)

def eyebags(c, info, k=1.0):
    hx, hy = info["head"]; u = info["u"]
    for s in (-1, 1):
        c.arc(hx + s * 0.045 * u, hy + 0.012 * u, 0.028 * u, 20, 160, (150, 120, 160), 0.012 * u * k)

def mask(c, info):
    hx, hy = info["head"]; u = info["u"]
    c.rrect(hx - 0.14 * u, hy - 0.05 * u, hx + 0.14 * u, hy + 0.025 * u, 0.03 * u, fill=INK, outline=None)
    c.line([(hx + 0.13 * u, hy - 0.02 * u), (hx + 0.2 * u, hy + 0.02 * u)], INK, 0.02 * u)
    for s in (-1, 1):
        c.circle(hx + s * 0.05 * u, hy - 0.012 * u, 0.022 * u, fill=WHITE, outline=None)
        c.circle(hx + s * 0.05 * u + 0.006 * u, hy - 0.012 * u, 0.01 * u, fill=INK, outline=None)

def phone(c, hand, u, glow_to=None, a=1.0):
    x, y = hand
    if glow_to and a > 0:
        def g(l):
            l.poly([(x - 0.03 * u, y - 0.06 * u), (x + 0.03 * u, y - 0.06 * u), (glow_to[0] + 0.16 * u, glow_to[1]), (glow_to[0] - 0.16 * u, glow_to[1])], fill=PHONE + (70,), outline=None)
            l.circle(glow_to[0], glow_to[1], 0.15 * u, fill=PHONE + (60,), outline=None)
        c.overlay(g, a)
    c.rrect(x - 0.035 * u, y - 0.07 * u, x + 0.035 * u, y + 0.03 * u, 0.01 * u, fill=PHONE, outline=INK, w=0.012 * u)

def digital_clock(c, x, y, s, txt, col=(255, 80, 80)):
    c.rrect(x - 1.6 * s, y - 0.6 * s, x + 1.6 * s, y + 0.6 * s, 0.2 * s, fill=(20, 20, 26), outline=INK, w=0.08 * s)
    c.text(x, y + 0.04 * s, txt, font("Poppins-ExtraBold.ttf", 0.8 * s * c.z), col=col)

def pie(c, cx, cy, r, a0h, a1h, fill, k=1.0):
    """wedge from hour a0h to a1h on a 24h dial (0 at top, clockwise)."""
    if k <= 0: return
    X, Y = c.P(cx, cy); RR = r * c.z * SS * k
    c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], a0h * 15 - 90, a1h * 15 - 90, fill=fill, outline=INK, width=c.L(6))

def bed(c, x, y, w_, blanket_top, layer="back"):
    if layer == "back":
        c.rrect(x - w_ / 2, y - 520, x + w_ / 2, y + 40, 30, fill=(120, 86, 60), outline=INK, w=8)
        c.rrect(x - w_ / 2 + 60, y - 330, x - w_ / 2 + 330, y - 220, 40, fill=(235, 235, 245), outline=INK, w=6)
    else:
        c.rrect(x - w_ / 2 - 20, blanket_top, x + w_ / 2 + 20, y + 260, 40, fill=(90, 120, 190), outline=INK, w=8)
        for k in range(3):
            c.line([(x - w_ / 2 + 80 + k * 240, blanket_top + 60), (x - w_ / 2 + 160 + k * 240, blanket_top + 160)], (70, 98, 160), 8)

def sleep_jar(c, x, y, s, fill_level, glow=0.0):
    if glow > 0:
        def g(l): l.circle(x, y - 1.0 * s, 1.25 * s, fill=MOONGOLD + (120,), outline=None)
        c.overlay(g, glow)
    c.rrect(x - 0.75 * s, y - 2.0 * s, x + 0.75 * s, y, 0.25 * s, fill=(225, 235, 250), outline=INK, w=0.06 * s)
    c.rrect(x - 0.85 * s, y - 2.25 * s, x + 0.85 * s, y - 1.95 * s, 0.08 * s, fill=(150, 150, 165), outline=INK, w=0.05 * s)
    n = int(round(12 * fill_level))
    for i in range(n):
        cx_ = x - 0.45 * s + (i % 4) * 0.3 * s + (0.15 * s if (i // 4) % 2 else 0)
        cy_ = y - 0.25 * s - (i // 4) * 0.32 * s
        c.circle(cx_, cy_, 0.14 * s, fill=MOONGOLD, outline=INK, w=0.03 * s)
        c.arc(cx_ + 0.03 * s, cy_, 0.07 * s, 120, 300, INK, 0.025 * s)
    c.text(x, y - 1.45 * s, "SLEEP", font("Poppins-ExtraBold.ttf", 0.32 * s * c.z), col=INK)

def heart(c, x, y, r):
    c.circle(x - r * 0.5, y, r * 0.6, fill=KETCHUP, outline=None)
    c.circle(x + r * 0.5, y, r * 0.6, fill=KETCHUP, outline=None)
    c.poly([(x - r * 1.08, y + r * 0.15), (x + r * 1.08, y + r * 0.15), (x, y + r * 1.3)], fill=KETCHUP, outline=None)

def coin(c, x, y, r):
    c.circle(x, y, r, fill=MOONGOLD, outline=INK, w=r * 0.2)
    c.arc(x + r * 0.2, y, r * 0.5, 120, 300, INK, r * 0.18)

def fog(c, x, y, r, a):
    if a <= 0: return
    def f(l):
        for i in range(9):
            ang = i * 40 + 10
            l.circle(x + math.cos(math.radians(ang)) * r * 0.7, y + math.sin(math.radians(ang)) * r * 0.45, r * 0.45, fill=(205, 205, 215, 200), outline=None)
    c.overlay(f, a)

def moon_window(c, x, y):
    c.rrect(x - 140, y - 180, x + 140, y + 180, 16, fill=(40, 50, 90), outline=INK, w=8)
    c.circle(x + 40, y - 60, 55, fill=(250, 245, 215), outline=None)
    c.circle(x + 70, y - 80, 50, fill=(40, 50, 90), outline=None)
    c.line([(x, y - 180), (x, y + 180)], INK, 6); c.line([(x - 140, y), (x + 140, y)], INK, 6)

# ---------------------------------------------------------------- scenes (t = seconds from scene start)
def S1(t):  # hook: 2:47 AM, awake in bed
    c = Canvas(BEDROOM)
    c.cam(lerp(520, 480, ease(t / 5.3)), lerp(1000, 1020, ease(t / 5.3)), lerp(1.12, 1.35, ease(prog(t, 3.6, 5.2))))
    moon_window(c, 860, 560)
    bed(c, 540, 1500, 900, 1180, "back")
    info = stickman(c, 470, 1500, 760, dict(la=(-25, -10), ra=(70, -110)), face="wide" if t > 3.7 else "neutral",
                    look=(0.6, 0.6), shirt=HOODIE)
    eyebags(c, info, 1.0 + prog(t, 3.6, 4.2))
    bed(c, 540, 1500, 900, 1180, "front")
    phone(c, info["hands"]["r"], info["u"], glow_to=info["head"], a=0.9 + 0.1 * math.sin(t * 20))
    blink = (int(t * 2) % 2) == 0
    digital_clock(c, 540, 330, 120, "2:47" if blink or t < 0.4 else "2 47")
    s = ease_back(prog(t, 1.95, 2.25))
    if s > 0:
        tag(c, 230, 600, "WORK 8:00", font("Poppins-ExtraBold.ttf", 46), s=s, bg=ORANGE, col=WHITE)
    q = ease_back(prog(t, 3.7, 4.0))
    if q > 0:
        c.text(700, 760, "?", font("Poppins-ExtraBold.ttf", 150 * q + 1), col=ORANGE)
    c.vignette(0.35)
    return c

def S2(t):  # close-up: Night-Zunu knows a secret
    c = Canvas(BEDROOM)
    c.cam(500, 900, lerp(1.75, 1.95, ease(t / 2.1)))
    moon_window(c, 860, 560)
    bed(c, 540, 1500, 900, 1180, "back")
    shh = ease_out(prog(t, 0.9, 1.2))
    info = stickman(c, 470, 1500, 760, dict(la=(-25, -10), ra=(70, -110)),
                    face="smile" if t > 0.6 else "neutral", look=(lerp(0.6, -0.2, prog(t, 0.2, 0.6)), lerp(0.6, 0, prog(t, 0.2, 0.6))), shirt=HOODIE)
    eyebags(c, info)
    phone(c, info["hands"]["r"], info["u"], glow_to=info["head"], a=1.0)
    if shh > 0.8:
        hx, hy = info["head"]; u = info["u"]
        c.text(hx + 0.24 * u, hy - 0.13 * u, "shh...", font("Caveat.ttf", 0.09 * u * c.z), col=WHITE)
    bed(c, 540, 1500, 900, 1180, "front")
    return c

def S3(t):  # the 24h pie: boss, chores, a sliver of "ME"
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, 900, lerp(1.0, 1.06, ease(t / 5.5)))
    cx, cy, r = 540, 860, 360
    c.circle(cx, cy, r, fill=(238, 236, 230), outline=INK, w=8)
    pie(c, cx, cy, r, 9, 18, (140, 150, 180), ease_back(prog(t, 0.45, 0.75)))
    pie(c, cx, cy, r, 18, 23, (205, 175, 130), ease_back(prog(t, 2.05, 2.35)))
    g = ease_back(prog(t, 4.2, 4.5))
    if g > 0:
        def glow(l): l.circle(cx + math.sin(math.radians(23.5 * 15)) * r * 0.55, cy - math.cos(math.radians(23.5 * 15)) * r * 0.55, 130, fill=MOONGOLD + (110,), outline=None)
        c.overlay(glow, min(1, g))
        pie(c, cx, cy, r * 1.08, 23, 24.6, MOONGOLD, g)
    f = font("Poppins-ExtraBold.ttf", 46)
    def at(hh, k=0.6):
        a = math.radians(hh * 15); return cx + math.sin(a) * r * k, cy - math.cos(a) * r * k
    if t > 0.75: c.text(*at(13.5), "BOSS", f, col=WHITE)
    if t > 2.35: c.text(*at(20.5), "CHORES", f, col=INK)
    if t > 4.5: c.text(cx - 40, cy - r - 70, "ME", font("Poppins-ExtraBold.ttf", 64), col=ORANGE)
    for hh, lab in ((0, "12AM"), (6, "6AM"), (12, "12PM"), (18, "6PM")):
        a = math.radians(hh * 15)
        c.text(cx + math.sin(a) * (r + 70), cy - math.cos(a) * (r + 70) + (0 if hh else 0), lab if hh != 0 else "", font("Poppins-Bold.ttf", 34), col=GREY)
    # small Zunu pointing at the ME sliver at the end
    zi = stickman(c, 880, 1520, 380, dict(ra=(-160, 10) if t > 4.3 else (18, 8)), face="smile" if t > 4.3 else "worried", look=(-1, -1), shirt=HOODIE)
    return c

def S4(t):  # steals it: thief mask, sleep jar, coins to sack
    c = Canvas(BEDROOM)
    c.cam(540, 1000, lerp(1.0, 1.1, ease(t / 4.8)))
    moon_window(c, 860, 460)
    steals = [1.35, 2.45, 3.6]
    n = sum(1 for s in steals if t > s)
    sleep_jar(c, 300, 1460, 200, 1.0 - n * 0.22)
    reach = 0.0
    for s in steals:
        reach = max(reach, 1 - abs(t - s) / 0.35) if abs(t - s) < 0.35 else reach
    info = stickman(c, 660, 1500, 720, dict(la=(lerp(-30, -95, reach), lerp(-20, -10, reach)), ra=(30, -20), ll=(-15, 10), rl=(20, -10)),
                    face="smile", look=(-1, 0), shirt=HOODIE, tilt=-0.3)
    mask(c, info)
    # sack
    c.ellipse(860, 1400, 120, 110, fill=(170, 130, 85), outline=INK, w=8)
    c.text(860, 1410, "MY TIME", font("Poppins-ExtraBold.ttf", 30), col=INK)
    for i, s in enumerate(steals):
        k = prog(t, s, s + 0.45)
        if 0 < k < 1:
            x = lerp(320, 860, k); y = lerp(1200, 1320, k) - math.sin(k * math.pi) * 260
            coin(c, x, y, 38)
        ts = ease_back(prog(t, s - 0.05, s + 0.2))
        if ts > 0:
            tag(c, 540, 420 + i * 120, ["+1 VIDEO", "+1 SCROLL", "+1 EPISODE"][i], font("Poppins-ExtraBold.ttf", 46), s=ts,
                bg=ORANGE if i == n - 1 else WHITE, col=WHITE if i == n - 1 else INK)
    return c

def S5(t):  # morning pays the bill
    c = Canvas((255, 244, 214)); paper_bg(c, (255, 244, 214))
    c.cam(540, 1000, lerp(1.0, 1.12, ease(t / 4.7)))
    c.circle(900, 330, 90, fill=(255, 210, 90), outline=None)
    c.rrect(80, 1300, 1000, 1370, 12, fill=(185, 140, 100), outline=INK, w=8)  # desk
    sip = ease(prog(t, 1.75, 2.1)) * (1 - ease(prog(t, 2.35, 2.6)))
    yawn = 2.45 < t < 3.1
    info = stickman(c, 540, 1560, 720, dict(la=(-20, -5), ra=(lerp(30, 140, sip), lerp(10, -120, sip))),
                    face="shock" if yawn else "closed" if t > 3.3 else "worried", look=(0, 0.5), tilt=-0.3 if t > 3.3 else 0)
    eyebags(c, info, 1.8)
    hx, hy = info["hands"]["r"]
    coffee_cup(c, hx + 10, hy + 70, 120, tilt=lerp(0, -40, sip))
    # receipt printing down from top
    k = ease_out(prog(t, 0.9, 1.5))
    if k > 0:
        top = 260; bot = lerp(260, 760, k)
        c.rrect(640, top, 980, bot, 6, fill=WHITE, outline=INK, w=6)
        fr = font("Poppins-Bold.ttf", 30)
        rows = ["NIGHT TAB", "videos x 7", "scrolls x 99", "episodes x 3", "-----------", "SLEEP: 3 hrs", "PAID BY:", "MORNING-ZUNU"]
        for i, rw in enumerate(rows):
            yy = top + 50 + i * 56
            if yy < bot - 20:
                c.text(810, yy, rw, fr, col=KETCHUP if "PAID" in rw or "MORNING" in rw else INK)
    hd = info["head"]
    fog(c, hd[0], hd[1] - 20, 230, ease(prog(t, 3.1, 3.7)))
    if t > 2.45 and yawn:
        c.text(hd[0] + 200, hd[1] - 120, "yaaawn", font("Caveat.ttf", 70), col=INK)
    return c

def S6(t):  # vicious cycle speeds up
    c = Canvas(PAPER); paper_bg(c)
    shake = 6 * math.sin(t * 50) * prog(t, 3.5, 4.8)
    c.cam(540 + shake, 960, 1.0)
    cx, cy, r = 540, 900, 330
    nodes = [(-90, "DAY ISN'T\nMINE", (140, 150, 180)), (30, "STEAL\nTHE NIGHT", HOODIE), (150, "TIRED\nMORNING", (205, 205, 215))]
    for i, (ang, lab, col) in enumerate(nodes):
        k = ease_back(prog(t, 0.15 + i * 0.35, 0.45 + i * 0.35))
        x = cx + math.cos(math.radians(ang)) * r; y = cy + math.sin(math.radians(ang)) * r
        if k > 0:
            c.circle(x, y, 140 * k, fill=col, outline=INK, w=8)
            if k > 0.8:
                for j, part in enumerate(lab.split("\n")):
                    c.text(x, y - 22 + j * 46, part, font("Poppins-ExtraBold.ttf", 34), col=WHITE if i < 2 else INK)
    # arrows between nodes
    if t > 1.2:
        for i in range(3):
            a0 = nodes[i][0] + 28; a1 = nodes[(i + 1) % 3][0] - 28 + (360 if i == 2 else 0)
            pts = [(cx + math.cos(math.radians(a)) * r, cy + math.sin(math.radians(a)) * r) for a in range(int(a0), int(a1), 4)]
            c.line(pts, INK, 8)
            ex, ey = pts[-1]; ar = math.radians(pts and (a1 - 4))
            dx, dy = -math.sin(ar), math.cos(ar)   # clockwise tangent
            nx, ny = -dy, dx
            c.poly([(ex + dx * 34, ey + dy * 34), (ex + nx * 22, ey + ny * 22), (ex - nx * 22, ey - ny * 22)], fill=INK, outline=None)
    # Zunu running in the loop, accelerating after "steals even more"
    speed = 60 + 400 * ease(prog(t, 2.9, 4.8))
    ang = -90 + 60 * t + 0.5 * 400 * max(0, t - 2.9) ** 2 / 1.9 if t > 2.9 else -90 + 60 * t
    x = cx + math.cos(math.radians(ang)) * (r - 0); y = cy + math.sin(math.radians(ang)) * (r - 0)
    step = math.sin(t * (12 + speed / 20)) * 30
    stickman(c, x, y + 60, 200, dict(ll=(-25 + step, 10), rl=(25 - step, -10), la=(-40 - step, 20), ra=(40 + step, -20)),
             face="worried", look=(1, 0), shirt=HOODIE if (ang % 360) < 200 else WHITE)
    if t > 3.0:
        c.text(cx, cy, "x" + str(1 + int(ease(prog(t, 3.0, 4.8)) * 4)), font("Poppins-ExtraBold.ttf", 110), col=ORANGE)
    return c

def S7(t):  # name it: bedtime procrastination
    c = Canvas(PAPER); paper_bg(c)
    c.cam(540, 960, lerp(1.0, 1.04, ease(t / 8)))
    s = ease_back(prog(t, 0.6, 0.95))
    c.text(540, 290, "BEDTIME", font("Poppins-ExtraBold.ttf", max(1, 100 * s)), col=INK)
    c.text(540, 400, "PROCRASTINATION", font("Poppins-ExtraBold.ttf", max(1, 84 * s)), col=ORANGE)
    if s > 0.8: c.text(540, 490, "(a studied sleep behaviour)", font("Caveat.ttf", 54), col=GREY)
    # LAZY? stamp, then crossed out
    k = ease_back(prog(t, 3.25, 3.5))
    if k > 0:
        tag(c, 300, 640, "LAZY?", font("Poppins-ExtraBold.ttf", 60), s=k, bg=WHITE, col=INK)
        x = prog(t, 3.6, 3.9)
        if x > 0: c.line([(170, 700), (lerp(170, 430, x), lerp(700, 580, x))], KETCHUP, 14)
    # hungry Zunu with plate; a clock lands on the plate
    h = ease_back(prog(t, 5.0, 5.3))
    if h > 0:
        tag(c, 760, 640, "HUNGRY FOR ME-TIME", font("Poppins-ExtraBold.ttf", 40), s=h, bg=ORANGE, col=WHITE)
    info = stickman(c, 540, 1560, 640, dict(la=(-20, 100), ra=(20, -100)), face="worried" if t < 5.6 else "smile", look=(0, 1), shirt=HOODIE)
    hx = (info["hands"]["l"][0] + info["hands"]["r"][0]) / 2; hy = info["hands"]["l"][1]
    hy += 10
    c.ellipse(hx, hy, 160, 42, fill=WHITE, outline=INK, w=8)
    d = ease_out(prog(t, 5.6, 6.0))
    if d > 0:
        cy_ = lerp(hy - 500, hy - 60, d)
        c.circle(hx, cy_, 55, fill=MOONGOLD, outline=INK, w=7)
        c.line([(hx, cy_), (hx, cy_ - 32)], INK, 6); c.line([(hx, cy_), (hx + 24, cy_)], INK, 6)
    return c

def S8(t):  # one hour every evening
    warm = (255, 226, 190)
    c = Canvas(warm); paper_bg(c, warm)
    c.cam(540, 1000, lerp(1.0, 1.1, ease(t / 6.1)))
    lamp_on = ease(prog(t, 2.4, 2.6))
    if lamp_on > 0:
        def g(l): l.poly([(250, 700), (330, 700), (620, 1550), (-60, 1550)], fill=SPOT + (90,), outline=None)
        c.overlay(g, lamp_on)
    c.line([(290, 1550), (290, 700)], INK, 10); c.poly([(220, 700), (360, 700), (330, 600), (250, 600)], fill=(240, 180, 90), outline=INK, w=8)
    # wall clock with gold 8-9 PM wedge
    pie_k = ease_back(prog(t, 2.6, 2.9))
    c.circle(780, 480, 170, fill=WHITE, outline=INK, w=8)
    if pie_k > 0:
        X, Y = c.P(780, 480); RR = 170 * c.z * SS * pie_k
        c.d.pieslice([X - RR, Y - RR, X + RR, Y + RR], 8 * 30 - 90, 9 * 30 - 90, fill=MOONGOLD, outline=INK, width=c.L(6))
        if pie_k > 0.8: tag(c, 780, 720, "ZUNU HOUR", font("Poppins-ExtraBold.ttf", 44), s=1, bg=ORANGE, col=WHITE)
    c.line([(780, 480), (780, 380)], INK, 8); c.line([(780, 480), (700, 440)], INK, 8)
    # armchair + Zunu drawing in a sketchbook
    c.rrect(120, 1250, 620, 1560, 60, fill=(200, 110, 90), outline=INK, w=8)
    happy = t > 2.6
    info = stickman(c, 380, 1520, 600, dict(la=(-40, 110), ra=(40, -110)), face="smile" if happy else "neutral", look=(0.4, 0.6) if happy else (1, -1))
    hx, hy = info["hands"]["r"]
    c.rrect(hx - 110, hy - 70, hx + 30, hy + 20, 8, fill=WHITE, outline=INK, w=6)
    if happy: c.arc(hx - 40, hy - 25, 30, 200, 340 + 60 * math.sin(t * 6), ORANGE, 6)
    if t < 2.4:
        c.text(620, 900, "?!", font("Poppins-ExtraBold.ttf", 110), col=ORANGE)
    if t > 4.0:
        for i in range(3):
            k = prog(t, 4.0 + i * 0.3, 4.6 + i * 0.3)
            if 0 < k < 1:
                heart(c, 520 + i * 70, 1000 - k * 220, 26)
    return c

def S9(t):  # night thief finds nothing to steal
    c = Canvas(BEDROOM)
    c.cam(540, 1000, lerp(1.05, 1.15, ease(t / 3.8)))
    moon_window(c, 860, 460)
    digital_clock(c, 540, 300, 90, "2:47")
    sleep_jar(c, 300, 1460, 200, 1.0, glow=0.6)
    sneak = ease(prog(t, 0.3, 1.6))
    shrug = ease_back(prog(t, 2.35, 2.6))
    x = lerp(1100, 640, sneak)
    step = math.sin(t * 10) * 15 * (1 - sneak)
    pose = dict(la=(-60, -30), ra=(60, 30), ll=(-10 + step, 5), rl=(10 - step, -5)) if shrug == 0 else dict(la=(-110 * shrug, -60), ra=(110 * shrug, 60))
    info = stickman(c, x, 1500, 720, pose, face="wide" if 1.7 < t < 2.4 else "smile" if t > 2.6 else "neutral", look=(-1, 0.3), shirt=HOODIE)
    if t < 3.0:
        mask(c, info)
    if t > 1.8:
        c.text(300, 930, "FULL", font("Poppins-ExtraBold.ttf", 70), col=MOONGOLD, stroke=4)
    if shrug > 0.6:
        hd = info["head"]
        c.text(hd[0] + 150, hd[1] - 150, "...oh.", font("Caveat.ttf", 80), col=WHITE)
    return c

def S10(t):  # both Zunus, one bed, finally asleep + end card
    c = Canvas(BEDROOM)
    c.cam(540, 1050, lerp(1.0, 1.08, ease(t / 6.8)))
    moon_window(c, 860, 460)
    bed(c, 540, 1500, 900, 1180, "back")
    # sleeping head on pillow (Morning-Zunu)
    hx, hy = 290, 1150
    c.circle(hx, hy, 85, fill=WHITE, outline=INK, w=10)
    c.line([(hx - 15, hy - 85), (hx - 30, hy - 125)], INK, 8)
    c.arc(hx - 50, hy - 150, 30, 200, 470, INK, 8)
    for s in (-1, 1): c.arc(hx + s * 30, hy - 5, 14, 20, 160, INK, 6)
    c.arc(hx, hy + 30, 22, 20, 160, INK, 6)
    bed(c, 540, 1500, 900, 1180, "front")
    c.rrect(hx - 110, 1180, hx + 110, 1225, 15, fill=ORANGE, outline=None)  # scarf over blanket edge
    # Night-Zunu ghost drifts in and merges
    m = ease(prog(t, 0.2, 2.2))
    if m < 1:
        def ghost(l):
            stickman(l, lerp(860, hx + 60, m), lerp(1500, 1250, m), lerp(560, 200, m), dict(la=(-30, -20), ra=(30, 20)),
                     face="smile", shirt=HOODIE, line_col=(200, 200, 240))
        c.overlay(ghost, 0.75 * (1 - m))
    for i in range(3):
        k = ((t * 0.6) + i / 3) % 1
        if t > 2.0:
            c.text(hx + 120 + k * 160, hy - 120 - k * 260, "z", font("Poppins-ExtraBold.ttf", 50 + 40 * k), col=(220, 220, 255))
    e = ease_back(prog(t, 4.9, 5.25))
    if e > 0:
        def band(l): l.rrect(60, 300, 1020, 640, 40, fill=PAPER + (240,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 420, "ZunuTales", font("Poppins-ExtraBold.ttf", max(1, 104 * e)), col=INK)
        c.text(540, 545, "tiny stories, big truths", font("Caveat.ttf", 64), col=ORANGE)
    return c

SCENES = {f"S{i}": f for i, f in enumerate([S1, S2, S3, S4, S5, S6, S7, S8, S9, S10], 1)}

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
            for k, im in enumerate(pool.imap(frame, range(n), chunksize=6)):
                p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait(); print("done", out)
