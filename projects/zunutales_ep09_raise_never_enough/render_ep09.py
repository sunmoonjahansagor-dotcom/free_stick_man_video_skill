#!/usr/bin/env python3
"""ZunuTales Ep.9 — "The Raise That's Never Enough" (hedonic adaptation). Reuses the Ep.1 rig.
  python3 render_ep09.py still 12.0 out.png
  python3 render_ep09.py sheet out.png 1,2,3
  python3 render_ep09.py video build/silent.mp4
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








GOLD = (245, 195, 60); GREY2 = (150, 150, 160); RED2 = (220, 60, 60); WARM = (250, 238, 220); GREEN = (60, 180, 110)

def room(t, dark=False):
    c = Canvas((60, 66, 96) if dark else WARM)
    if not dark: paper_bg(c, col=WARM)
    c.cam(540, 960, 1.0)
    return c

def payslip(c, x, y, s=1.0, dull=0.0):
    w, h = 300 * s, 380 * s
    col = mix(WHITE, (215, 215, 220), dull)
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 14, fill=col, outline=INK, w=6)
    c.text(x, y - h / 2 + 50 * s, "PAYSLIP", F(XB, int(38 * s)), col=INK)
    for i in range(3):
        c.line([(x - w / 2 + 30, y - 60 * s + i * 50 * s), (x + w / 2 - 30, y - 60 * s + i * 50 * s)], (200, 200, 210), 6)
    c.rrect(x - w / 2 + 30, y + h / 2 - 110 * s, x + w / 2 - 30, y + h / 2 - 40 * s, 10, fill=mix(GREEN, GREY2, dull), outline=INK, w=4)
    c.text(x, y + h / 2 - 75 * s, "+ RAISE", F(XB, int(40 * s)), col=WHITE)

def confetti(c, t, k):
    random.seed(3)
    for i in range(40):
        x = random.uniform(80, 1000); y0 = random.uniform(-200, 600); sp = random.uniform(200, 420)
        y = y0 + t * sp
        col = random.choice([ORANGE, GOLD, GREEN, (110, 150, 230), (255, 110, 140)])
        if k > 0 and y < 1300: c.rrect(x, y, x + 18, y + 30, 4, fill=col, outline=None)

def S1(t):
    c = room(t)
    confetti(c, t, 1)
    info = stickman(c, 420, 1320, 480, dict(la=(-150, -20), ra=(-150, 20)), face="smile", look=(0.6, -0.6))
    payslip(c, 760, 800, 1.0)
    if t > ct("L1", 1): tag(c, 540, 220, "THRILLED!", F(XB, 64), s=ease_back(prog(t, ct("L1", 1), ct("L1", 1) + 0.3)), bg=GREEN, col=WHITE)
    return c

def calendar(c, x, y, txt):
    c.rrect(x - 150, y - 150, x + 150, y + 150, 20, fill=WHITE, outline=INK, w=6)
    c.rrect(x - 150, y - 150, x + 150, y - 70, 20, fill=RED2, outline=INK, w=6)
    c.text(x, y - 110, "LATER", F(XB, 40), col=WHITE)
    c.text(x, y + 30, txt, F(XB, 70), col=INK)

def S2(t):
    c = room(t)
    m = 1 + min(2, int(t / 0.5))
    calendar(c, 820, 300, f"{m} MO")
    dull = ease(prog(t, ct("L2", 1) - 0.3, ct("L2", 1) + 0.5))
    payslip(c, 760, 830, 0.85, dull)
    stickman(c, 380, 1320, 480, face="neutral", look=(1, 0.2))
    if t > ct("L2", 2):
        k = ease_back(prog(t, ct("L2", 2), ct("L2", 2) + 0.3))
        bubble(c, 340, 420, 480, 150, "another raise?", F(XB, 44), tail=(0, 1), scale=k)
    return c

def gauge(c, x, y, r, val, lab=None):
    """val 0..1"""
    pts = [(x + math.cos(math.pi + math.pi * k / 30) * r, y + math.sin(math.pi + math.pi * k / 30) * r) for k in range(31)]
    c.poly([(x, y)] + pts, fill=WHITE, outline=INK, w=6)
    for k, col in enumerate([(230, 120, 110), GOLD, GREEN]):
        a0 = math.pi + math.pi * k / 3; a1 = a0 + math.pi / 3
        arc = [(x + math.cos(a0 + (a1 - a0) * j / 10) * r * 0.92, y + math.sin(a0 + (a1 - a0) * j / 10) * r * 0.92) for j in range(11)]
        arc2 = [(x + math.cos(a1 - (a1 - a0) * j / 10) * r * 0.72, y + math.sin(a1 - (a1 - a0) * j / 10) * r * 0.72) for j in range(11)]
        c.poly(arc + arc2, fill=col, outline=None)
    a = math.pi + math.pi * clamp(val, 0, 1)
    c.line([(x, y), (x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8)], INK, 12)
    c.circle(x, y, 20, fill=INK, outline=None)
    if lab: c.text(x, y + 60, lab, F(XB, 38), col=INK)

def S3(t):
    c = room(t)
    s = ease_back(prog(t, ct("L3", 1), ct("L3", 1) + 0.35))
    if s > 0:
        c.text(540, 270, "HEDONIC", F(XB, max(1, 120 * s)), col=INK)
        c.text(540, 410, "ADAPTATION", F(XB, max(1, 120 * s)), col=ORANGE)
    up = ease_out(prog(t, 0.3, 1.2)); back = ease(prog(t, ct("L3", 2), ct("L3", 2) + 1.4))
    gauge(c, 540, 1000, 300, 0.5 + 0.42 * up - 0.42 * back, "happiness")
    if back > 0.5: c.text(540, 1180, "back to normal", F(CV, 58), col=GREY)
    return c

def ticket(c, x, y, s=1.0):
    c.rrect(x - 200 * s, y - 110 * s, x + 200 * s, y + 110 * s, 16, fill=GOLD, outline=INK, w=6)
    c.rrect(x - 170 * s, y - 80 * s, x + 170 * s, y + 80 * s, 10, fill=(255, 235, 150), outline=INK, w=3)
    c.text(x, y - 15, "WINNER!", F(XB, int(64 * s)), col=INK)
    c.text(x, y + 45 * s, "LOTTERY", F(BD, int(30 * s)), col=INK)

def S4(t):
    c = room(t)
    c.text(540, 200, "Brickman, Coates & Janoff-Bulman (1978)", F(BD, 30), col=GREY)
    k = ease_back(prog(t, ct("L4", 1), ct("L4", 1) + 0.35))
    if k > 0: ticket(c, 540, 420, k)
    if t > ct("L4", 2):
        g = ease(prog(t, ct("L4", 2), ct("L4", 2) + 0.8))
        gauge(c, 290, 1000, 200, 0.5 + 0.1 * g, "WINNERS")
        gauge(c, 790, 1000, 200, 0.5 + 0.06 * g, "EVERYONE ELSE")
        if t > ct("L4", 3): c.text(540, 1200, "not much different", F(CV, 60), col=INK)
    return c

def person(c, x, y, s, col=INK):
    c.circle(x, y - s * 0.8, s * 0.22, fill=WHITE, outline=col, w=3)
    c.line([(x, y - s * 0.58), (x, y - s * 0.2)], col, 4)
    c.line([(x, y - s * 0.2), (x - s * 0.15, y)], col, 4); c.line([(x, y - s * 0.2), (x + s * 0.15, y)], col, 4)

def S5(t):
    c = room(t)
    tag(c, 540, 220, "THE TWIST", F(XB, 64), s=ease_back(prog(t, 0.05, 0.35)), bg=RED2, col=WHITE)
    n = int(22 * ease(prog(t, ct("L5", 1), ct("L5", 2) + 0.3)))
    for i in range(n):
        r, q = divmod(i, 6)
        x = 290 + q * 100; y = 620 + r * 150
        person(c, x, y, 110, INK)
    if t > ct("L5", 2):
        tag(c, 540, 1250, "ONLY 22 WINNERS", F(XB, 58), s=ease_back(prog(t, ct("L5", 2), ct("L5", 2) + 0.3)), bg=WHITE, col=INK)
    return c

def S6(t):
    c = room(t)
    c.text(540, 200, "Lindqvist, Östling & Cesarini (2020), Sweden", F(BD, 30), col=GREY)
    n = int(120 * ease(prog(t, 0.2, ct("L6", 1) + 0.5)))
    for i in range(n):
        r, q = divmod(i, 20)
        person(c, 110 + q * 45, 340 + r * 60, 50, (90, 90, 110))
    if t > ct("L6", 2):
        x0, y0, x1, y1 = 140, 1290, 960, 960
        c.line([(x0, y0), (x0, y1 - 40)], INK, 6); c.line([(x0, y0), (x1 + 20, y0)], INK, 6)
        c.text(x0 - 10, y1 - 70, "life satisfaction", F(BD, 30), col=INK, anchor="lm")
        g = ease(prog(t, ct("L6", 2), ct("L6", 4) + 0.5))
        pts_w = [(x0 + (x1 - x0) * k / 20, y0 - 200 - 140 * min(1, k / 3)) for k in range(int(20 * g) + 1)]
        pts_c = [(x0 + (x1 - x0) * k / 20, y0 - 200) for k in range(int(20 * g) + 1)]
        if len(pts_c) > 1: c.line(pts_c, GREY2, 10)
        if len(pts_w) > 1: c.line(pts_w, ORANGE, 12)
        if g > 0.9:
            c.text(x1, y0 - 380, "winners", F(XB, 36), col=ORANGE, anchor="rm")
            c.text(x1, y0 - 160, "others", F(XB, 36), col=GREY2, anchor="rm")
        c.text(540, y0 + 50, "years after winning", F(BD, 30), col=INK)
        if t > ct("L6", 4): tag(c, 760, 790, "10+ YEARS", F(XB, 54), s=ease_back(prog(t, ct("L6", 4), ct("L6", 4) + 0.3)), bg=ORANGE, col=WHITE)
    return c

def S7(t):
    c = room(t)
    if t < ct("L7", 2):
        tag(c, 540, 260, "MONEY CAN HELP", F(XB, 56), s=ease_back(prog(t, 0.05, 0.35)), bg=GREEN, col=WHITE)
        f = 1 - ease(prog(t, ct("L7", 1), ct("L7", 1) + 1.2))
        payslip(c, 540, 820, 1.0)
        for i in range(8):
            a = i * math.pi / 4 + t
            r = 280
            s = 30 * f
            if s > 1:
                x, y = 540 + math.cos(a) * r, 820 + math.sin(a) * r
                c.poly([(x, y - s), (x + s * 0.3, y - s * 0.3), (x + s, y), (x + s * 0.3, y + s * 0.3), (x, y + s), (x - s * 0.3, y + s * 0.3), (x - s, y), (x - s * 0.3, y - s * 0.3)], fill=GOLD, outline=INK, w=3)
        if t > ct("L7", 1): c.text(540, 1200, "the THRILL fades", F(CV, 62), col=INK)
    else:
        tag(c, 540, 260, "NOTICE IT, ON PURPOSE", F(XB, 50), s=ease_back(prog(t, ct("L7", 2), ct("L7", 2) + 0.3)), bg=WHITE, col=INK)
        payslip(c, 700, 820, 0.9)
        k = ease(prog(t, ct("L7", 3), ct("L7", 3) + 0.6))
        stickman(c, 330, 1320, 460, dict(ra=(lerp(30, 100, k), lerp(20, -40, k))), face="smile", look=(1, -0.1))
        if k > 0.5:
            c.circle(640, 820, 140, fill=None, outline=INK, w=12)
            c.line([(540, 920), (470, 990)], INK, 18)
    return c

def S8(t):
    c = room(t)
    stickman(c, 380, 1320, 480, dict(ra=(100, -60)), face="smile", look=(1, -0.2))
    payslip(c, 760, 820, 0.95)
    if t > ct("L8", 1):
        c.line([(680, 590), (730, 640), (840, 520)], GREEN, 24)
        tag(c, 760, 1110, "STILL A WIN", F(XB, 50), s=ease_back(prog(t, ct("L8", 1), ct("L8", 1) + 0.3)), bg=GREEN, col=WHITE)
    e = ease_back(prog(t, ct("L8", 2), ct("L8", 2) + 0.35))
    if e > 0:
        def band(l): l.rrect(60, 120, 1020, 420, 40, fill=PAPER + (255,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 220, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 340, "what did YOU stop noticing?", F(CV, 58), col=ORANGE)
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
