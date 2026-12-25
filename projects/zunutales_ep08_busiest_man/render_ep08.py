#!/usr/bin/env python3
"""ZunuTales Ep.8 — "The Busiest Man Who Did Nothing" (mere urgency effect). Reuses the Ep.1 rig.
  python3 render_ep08.py still 12.0 out.png
  python3 render_ep08.py sheet out.png 1,2,3
  python3 render_ep08.py video build/silent.mp4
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
WALL = (232, 236, 240); BOXC = (205, 160, 110)

def office(t, dark=False):
    c = Canvas((60, 66, 96) if dark else WALL); c.cam(540, 960, 1.0)
    c.rrect(-50, 1250, 1130, 1500, 0, fill=(190, 195, 205) if not dark else (45, 48, 70), outline=INK, w=8)
    return c

def room(t):
    c = Canvas(WARM); paper_bg(c, col=WARM); c.cam(540, 960, 1.0)
    return c

def box(c, x, y, w, h, label=None, f=None, col=BOXC, dust=0.0):
    c.rrect(x - w / 2, y - h, x + w / 2, y, 8, fill=col, outline=INK, w=6)
    c.line([(x - w / 2, y - h * 0.78), (x + w / 2, y - h * 0.78)], (170, 125, 80), 6)
    if label: c.text(x, y - h * 0.4, label, f or F(XB, 34), col=INK)
    if dust > 0:
        for k in range(5):
            c.circle(x - w / 2 + 30 + k * (w - 60) / 4, y - h - 6, 6, fill=(170, 170, 175), outline=None)
        c.line([(x - w / 2, y - h), (x - w / 2 - 60 * dust, y - h - 80 * dust)], (180, 180, 185), 3)
        c.line([(x - w / 2 - 60 * dust, y - h - 80 * dust), (x - w / 2 + 40, y - h)], (180, 180, 185), 3)

def wallclock(c, x, y, r, hours):
    c.circle(x, y, r, fill=WHITE, outline=INK, w=8)
    a = hours / 12 * 2 * math.pi - math.pi / 2; m = hours * 2 * math.pi - math.pi / 2
    c.line([(x, y), (x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5)], INK, 10)
    c.line([(x, y), (x + math.cos(m) * r * 0.8, y + math.sin(m) * r * 0.8)], INK, 6)

SMALL = ["EMAIL", "CALL", "MEETING"]

def urgent_sticker(c, x, y, s=1.0):
    if s <= 0.01: return
    c.rrect(x - 70 * s, y - 24 * s, x + 70 * s, y + 24 * s, 8, fill=RED2, outline=INK, w=4)
    if s > 0.7: c.text(x, y, "URGENT!", F(XB, 26), col=WHITE)

def S1(t):  # running in circles with small boxes
    c = office(t)
    wallclock(c, 820, 330, 120, 9 + min(12, t * 3.5))
    box(c, 160, 1250, 240, 260, "PROJECT", F(XB, 36), col=(150, 190, 230))
    run = (t * 1.3) % 2.0
    x = 300 + (run if run < 1 else 2 - run) * 500
    face_r = 1 if run < 1 else -1
    k = int(t / 0.75) % 3
    if t > ct("L1", 2): k = min(2, int((t - ct("L1", 2)) / 0.7))
    info = stickman(c, x, 1250, 400, dict(la=(-110, -80), ra=(110, -80), ll=(15 * math.sin(t * 16), 0), rl=(-15 * math.sin(t * 16), 0)), face="worried", look=(face_r, 0), sweat=0.8)
    hx, hy = info["head"]
    box(c, x, hy - 70, 170, 110, SMALL[k], F(XB, 28))
    urgent_sticker(c, x, hy - 210, 1.0)
    if t > ct("L1", 1):
        tag(c, 540, 170, "12 HOURS", F(XB, 60), s=ease_back(prog(t, ct("L1", 1), ct("L1", 1) + 0.3)), bg=ORANGE, col=WHITE)
    return c

def S2(t):  # project untouched
    c = Canvas((30, 28, 40)); c.cam(540, 960, 1.0)
    spotlight(c, 540, -100, 540, 1250, 330, 0.6)
    c.rrect(-50, 1250, 1130, 1500, 0, fill=(45, 48, 70), outline=INK, w=8)
    box(c, 540, 1250, 520, 520, "THE PROJECT", F(XB, 58), col=(150, 190, 230), dust=1.0)
    if t > ct("L2", 1):
        tag(c, 540, 380, "UNTOUCHED", F(XB, 70), s=ease_back(prog(t, ct("L2", 1), ct("L2", 1) + 0.3)), bg=WHITE, col=INK)
    return c

def S3(t):  # title
    c = room(t)
    s = ease_back(prog(t, ct("L3", 1), ct("L3", 1) + 0.35))
    if s > 0:
        c.text(540, 280, "THE MERE", F(XB, max(1, 100 * s)), col=INK)
        c.text(540, 410, "URGENCY EFFECT", F(XB, max(1, 104 * s)), col=ORANGE)
    for i, lab in enumerate(SMALL):
        x = 220 + i * 320; y = 1050 + math.sin(t * 6 + i) * 8
        box(c, x, y, 230, 170, lab, F(XB, 34))
        urgent_sticker(c, x, y - 215, 0.6 + 0.4 * abs(math.sin(t * 5 + i)))
    c.text(540, 1330, "feels urgent... but does it matter?", F(CV, 54), col=INK)
    return c

def coins(c, x, y, n):
    for i in range(n):
        c.ellipse(x, y - i * 26, 60, 20, fill=GOLD, outline=INK, w=4)

def timer(c, x, y, r, frac, col=RED2):
    c.circle(x, y, r, fill=WHITE, outline=INK, w=6)
    c.rrect(x - 16, y - r - 30, x + 16, y - r, 4, fill=INK, outline=None)
    a0 = -math.pi / 2
    pts = [(x, y)] + [(x + math.cos(a0 + 2 * math.pi * frac * k / 24) * (r - 10), y + math.sin(a0 + 2 * math.pi * frac * k / 24) * (r - 10)) for k in range(25)]
    if frac > 0.02: c.poly(pts, fill=col, outline=None)

def S4(t):  # the study
    c = room(t)
    c.text(540, 200, "Zhu, Yang & Hsee (2018)", F(BD, 34), col=GREY)
    k1 = ease_back(prog(t, ct("L4", 1), ct("L4", 1) + 0.3))
    if k1 > 0:
        c.rrect(80, 330, 500, 800, 24, fill=WHITE, outline=INK, w=6)
        c.text(290, 390, "TASK A", F(XB, 44), col=INK)
        timer(c, 290, 540, 90, 0.85 - 0.1 * ((t * 2) % 1))
        c.text(290, 680, "expires soon!", F(CV, 48), col=RED2)
        coins(c, 290, 770, 2)
        c.rrect(580, 330, 1000, 800, 24, fill=WHITE, outline=INK, w=6)
        c.text(790, 390, "TASK B", F(XB, 44), col=INK)
        c.text(790, 560, "no rush", F(CV, 54), col=GREY)
        coins(c, 790, 770, 5)
    if t > ct("L4", 3):
        tag(c, 790, 860, "PAYS MORE", F(XB, 40), s=ease_back(prog(t, ct("L4", 3), ct("L4", 3) + 0.3)), bg=(60, 180, 110), col=WHITE)
    walk = ease(prog(t, ct("L4", 2), ct("L4", 2) + 1.8))
    for i in range(3):
        x0 = 440 + i * 100
        x = lerp(x0, 170 + i * 90, walk)
        stickman(c, x, 1300, 250, dict(ll=(12 * math.sin(t * 12 + i), 0), rl=(-12 * math.sin(t * 12 + i), 0)) if 0 < walk < 1 else None,
                 face="neutral", look=(-1, 0), who="other", scarf=False)
    return c

def S5(t):  # fake deadline beats bigger reward
    c = room(t)
    tilt = ease_back(prog(t, ct("L5", 1), ct("L5", 1) + 0.5))
    ang = -0.22 * tilt
    cx, cy = 540, 900
    c.poly([(cx - 60, 1250), (cx + 60, 1250), (cx, cy)], fill=GREY2, outline=INK, w=6)
    lx, rx = cx - math.cos(ang) * 360, cx + math.cos(ang) * 360
    ly, ry = cy + 360 * math.sin(0.22 * tilt), cy - 360 * math.sin(0.22 * tilt)
    c.line([(lx, ly), (rx, ry)], INK, 14)
    timer(c, lx, ly - 110, 100, 0.85)
    c.text(lx, ly + 60, "FAKE DEADLINE", F(XB, 36), col=RED2)
    coins(c, rx, ry - 20, 6)
    c.text(rx, ry + 60, "BIGGER REWARD", F(XB, 36), col=(60, 140, 90))
    tag(c, 540, 300, "URGENCY WINS?!", F(XB, 60), s=ease_back(prog(t, ct("L5", 1), ct("L5", 1) + 0.3)), bg=RED2, col=WHITE)
    return c

def notepad(c, x, y, k1, k2):
    c.rrect(x - 260, y - 300, x + 260, y + 300, 20, fill=(255, 250, 215), outline=INK, w=8)
    c.rrect(x - 90, y - 330, x + 90, y - 270, 12, fill=GREY2, outline=INK, w=6)
    for i in range(6):
        c.line([(x - 220, y - 190 + i * 80), (x + 220, y - 190 + i * 80)], (190, 200, 230), 4)
    t1 = "ONE THING TODAY:"; t2 = "the project"
    if k1 > 0: c.text(x, y - 220, t1[:max(1, int(len(t1) * k1))], F(XB, 46), col=INK)
    if k2 > 0: c.text(x, y - 110, t2[:max(1, int(len(t2) * k2))], F(CV, 80), col=ORANGE)

def S6(t):
    c = room(t)
    k1 = ease(prog(t, ct("L6", 1) - 0.4, ct("L6", 1) + 0.6)); k2 = ease(prog(t, ct("L6", 2), ct("L6", 2) + 0.8))
    notepad(c, 620, 760, k1, k2)
    stickman(c, 220, 1320, 380, dict(ra=(lerp(30, 70, k1), -40 + 10 * math.sin(t * 12) * (0 < k1 < 1 or 0 < k2 < 1))), face="neutral", look=(1, -0.3))
    tag(c, 540, 200, "THE FIX", F(XB, 60), s=ease_back(prog(t, 0.1, 0.4)), bg=(60, 180, 110), col=WHITE)
    return c

def S7(t):  # remind the payoff
    c = room(t)
    c.text(540, 200, "same study", F(BD, 34), col=GREY)
    box(c, 360, 1200, 380, 380, "THE PROJECT", F(XB, 42), col=(150, 190, 230))
    k = ease_back(prog(t, ct("L7", 1), ct("L7", 1) + 0.4))
    if k > 0:
        def g(l): l.circle(800, 1000, 220 * k, fill=(255, 230, 120, 120), outline=None)
        c.overlay(g)
        coins(c, 800, 1150, max(1, int(7 * k)))
        c.text(800, 1230, "what it's WORTH", F(XB, 38), col=INK)
    for i, lab in enumerate(SMALL):
        s = 1 - 0.25 * ease(prog(t, ct("L7", 2), ct("L7", 2) + 0.6))
        urgent_sticker(c, 240 + i * 300, 480, s)
    if t > ct("L7", 2):
        tag(c, 540, 330, "TRAP WEAKENED", F(XB, 54), s=ease_back(prog(t, ct("L7", 2), ct("L7", 2) + 0.3)), bg=WHITE, col=INK)
    return c

def S8(t):  # done by noon
    c = office(t)
    hrs = 9 + 3 * ease(prog(t, 0.2, ct("L8", 1)))
    wallclock(c, 820, 330, 120, hrs)
    push = ease(prog(t, 0.1, ct("L8", 1)))
    done = t > ct("L8", 1)
    box(c, lerp(560, 640, push), 1250, 360, 360, "THE PROJECT", F(XB, 40), col=(150, 190, 230))
    if done:
        c.line([(570, 780), (630, 840), (750, 700)], (60, 180, 110), 26)
    stickman(c, lerp(300, 380, push), 1250, 420, dict(la=(100, -10), ra=(100, 10)) if not done else dict(la=(-150, -40), ra=(150, 40)), face="smile", look=(1, 0) if not done else (0, 0))
    if done: tag(c, 820, 520, "DONE BY NOON", F(XB, 46), s=ease_back(prog(t, ct("L8", 1), ct("L8", 1) + 0.3)), bg=(60, 180, 110), col=WHITE)
    e = ease_back(prog(t, ct("L8", 2), ct("L8", 2) + 0.35))
    if e > 0:
        def band(l): l.rrect(60, 140, 1020, 440, 40, fill=PAPER + (255,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 240, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 360, "what's YOUR one thing?", F(CV, 62), col=ORANGE)
    return c

SCENES = {f"S{i}": f for i, f in enumerate([S1, S2, S3, S4, S5, S6, S7, S8], 1)}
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
