#!/usr/bin/env python3
"""ZunuTales Ep.10 — "The Message He Rewrote Every Year" (reaching out). Reuses the Ep.1 rig.
  python3 render_ep10.py still 12.0 out.png
  python3 render_ep10.py sheet out.png 1,2,3
  python3 render_ep10.py video build/silent.mp4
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
NIGHTB = (34, 40, 66); BLUE = (70, 130, 230); BUBG = (225, 228, 235)
MSG = "I'm sorry. I miss you."

def night(t):
    c = Canvas(NIGHTB); c.cam(540, 960, 1.0)
    random.seed(7)
    for i in range(30):
        x, y = random.uniform(0, 1080), random.uniform(0, 1900)
        c.circle(x, y, 3 + 2 * abs(math.sin(t * 2 + i)), fill=(90, 100, 140), outline=None)
    return c

def room(t):
    c = Canvas(WARM); paper_bg(c, col=WARM); c.cam(540, 960, 1.0)
    return c

PX0, PY0, PX1, PY1 = 190, 230, 890, 1330

def phone_frame(c, title="Sam"):
    c.rrect(PX0 - 24, PY0 - 24, PX1 + 24, PY1 + 24, 60, fill=(28, 28, 36), outline=INK, w=8)
    c.rrect(PX0, PY0, PX1, PY1, 40, fill=WHITE, outline=None)
    c.rrect(PX0, PY0, PX1, PY0 + 130, 40, fill=(240, 242, 246), outline=None)
    c.circle(PX0 + 80, PY0 + 70, 38, fill=(150, 190, 230), outline=INK, w=4)
    c.text(PX0 + 140, PY0 + 70, title, F(XB, 44), col=INK, anchor="lm")
    c.text(PX1 - 40, PY0 + 70, "old friend", F(BD, 28), col=GREY, anchor="rm")

def input_bar(c, txt, cursor=True, t=0.0, send_glow=0.0):
    y = PY1 - 90
    c.rrect(PX0 + 30, y - 50, PX1 - 140, y + 50, 40, fill=(244, 245, 248), outline=INK, w=4)
    show = txt + ("|" if cursor and (t * 2) % 1 < 0.6 else "")
    c.text(PX0 + 60, y, show, F(BD, 38), col=INK, anchor="lm")
    c.circle(PX1 - 70, y, 50, fill=mix(BLUE, (120, 220, 140), send_glow), outline=INK, w=4)
    c.poly([(PX1 - 92, y - 22), (PX1 - 40, y), (PX1 - 92, y + 22), (PX1 - 80, y)], fill=WHITE, outline=None)

def bubble_msg(c, txt, right=True, y=900, s=1.0):
    if s <= 0.01: return
    f = F(BD, 40); tw = f.getlength(txt) / SS
    w = tw + 70; h = 100
    if right: x1 = PX1 - 40; x0 = x1 - w * s
    else: x0 = PX0 + 40; x1 = x0 + w * s
    c.rrect(x0, y - h / 2 * s, x1, y + h / 2 * s, 36, fill=BLUE if right else BUBG, outline=None)
    if s > 0.8: c.text((x0 + x1) / 2, y, txt, f, col=WHITE if right else INK)

def typing_dots(c, y, t):
    c.rrect(PX0 + 40, y - 45, PX0 + 220, y + 45, 36, fill=BUBG, outline=None)
    for i in range(3):
        c.circle(PX0 + 85 + i * 45, y - 10 * abs(math.sin(t * 6 + i)), 13, fill=GREY2, outline=None)

def year_tag(c, yr):
    c.rrect(400, 70, 680, 150, 30, fill=GOLD, outline=INK, w=5)
    c.text(540, 110, str(yr), F(XB, 54), col=INK)

def S1(t):
    c = night(t)
    phone_frame(c)
    k = clamp((t - ct("L1", 2) + 0.4) / 1.3, 0, 1)
    input_bar(c, MSG[:int(len(MSG) * k)], t=t)
    year_tag(c, 2016)
    return c

def S2(t):
    c = night(t)
    phone_frame(c)
    k = 1 - clamp((t - ct("L2", 1)) / 0.7, 0, 1)
    input_bar(c, MSG[:int(len(MSG) * k)], t=t)
    year_tag(c, 2016 + min(3, int(t / 0.5)))
    return c

def draft(c, x, y, yr, s=1.0):
    c.rrect(x - 330 * s, y - 50 * s, x + 330 * s, y + 50 * s, 20, fill=WHITE, outline=INK, w=4)
    if s > 0.7:
        c.text(x - 290, y, MSG, F(BD, 34), col=GREY, anchor="lm")
        c.text(x + 300, y, str(yr), F(XB, 34), col=RED2, anchor="rm")
        c.line([(x - 300, y), (x + 120, y)], RED2, 4)

def S3(t):
    c = night(t)
    for i in range(10):
        k = ease_back(prog(t, i * 0.15, i * 0.15 + 0.3))
        if k > 0: draft(c, 650 + (i % 2) * 20 - 10, 1270 - i * 95, 2016 + i, k)
    stickman(c, 150, 1320, 380, face="worried", look=(1, -0.6))
    tag(c, 540, 170, "10 YEARS. NEVER SENT.", F(XB, 54), s=ease_back(prog(t, 0.3, 0.6)), bg=WHITE, col=INK)
    return c

def bar_pair(c, x, lab1, lab2, h1, h2, g):
    base = 1180
    for k, (lab, h, col) in enumerate(((lab1, h1, GREY2), (lab2, h2, ORANGE))):
        xx = x + k * 300
        c.rrect(xx - 100, base - 560, xx + 100, base, 16, fill=(235, 232, 225), outline=INK, w=5)
        hh = h * g[k]
        if hh > 5: c.rrect(xx - 100, base - max(30, hh), xx + 100, base, 16, fill=col, outline=INK, w=5)
        for j, ln in enumerate(lab.split("\n")):
            c.text(xx, base + 50 + j * 46, ln, F(XB, 34), col=INK)

def S4(t):
    c = room(t)
    c.text(540, 200, "Liu, Rim, Min & Min (2022)", F(BD, 34), col=GREY)
    if t < ct("L4", 3):
        stickman(c, 540, 1250, 480, face="neutral", look=(0, -0.4))
        bubble(c, 540, 560, 600, 150, "would they even care?", F(XB, 40), tail=(0, 1), scale=ease_back(prog(t, 0.1, 0.4)))
    c.text(540, 260, "5,900+ people across experiments", F(BD, 30), col=GREY) if t > ct("L4", 2) else None
    if t > ct("L4", 3):
        tag(c, 540, 380, "how much will they appreciate it?", F(XB, 38), s=ease_back(prog(t, ct("L4", 3), ct("L4", 3) + 0.3)), bg=WHITE, col=INK)
        g1 = ease_out(prog(t, ct("L4", 3) + 0.2, ct("L4", 3) + 0.9)); g2 = ease_out(prog(t, ct("L4", 5), ct("L4", 5) + 0.9))
        bar_pair(c, 390, "SENDER\nGUESSED", "RECEIVER\nFELT", 240, 430, (g1, g2))
        if t > ct("L4", 4): tag(c, 390, 1060 - 240 - 70, "too low", F(XB, 36), s=ease_back(prog(t, ct("L4", 4), ct("L4", 4) + 0.3)), bg=RED2, col=WHITE)
    c.text(540, 1380, "(bars illustrative)", F(BD, 26), col=GREY) if t > ct("L4", 3) else None
    return c

def S5(t):
    c = room(t)
    tag(c, 540, 230, "MORE SURPRISE = BIGGER GAP", F(XB, 46), s=ease_back(prog(t, 0.05, 0.35)), bg=ORANGE, col=WHITE)
    far = ease(prog(t, 0.3, ct("L5", 1) + 0.3))
    zx = 240; fx = lerp(520, 880, far)
    stickman(c, zx, 1150, 380, dict(ra=(100, -20)), face="neutral", look=(1, 0))
    stickman(c, fx, 1150, 380, face="neutral", look=(-1, 0), who="other", scarf=False)
    c.line([(zx + 80, 760), (fx - 80, 760)], ORANGE, 8)
    c.poly([(fx - 80, 740), (fx - 50, 760), (fx - 80, 780)], fill=ORANGE, outline=None)
    c.text((zx + fx) / 2, 700, "old friend" if far > 0.5 else "close friend", F(CV, 56), col=INK)
    if t > ct("L5", 1):
        tag(c, 540, 1290, "the gap grows", F(XB, 44), s=ease_back(prog(t, ct("L5", 1), ct("L5", 1) + 0.3)), bg=WHITE, col=INK)
    return c

def S6(t):
    c = night(t)
    phone_frame(c)
    send = ct("L6", 1) + 0.5
    if t < send:
        input_bar(c, MSG, t=t, send_glow=ease(prog(t, send - 0.6, send)))
    else:
        input_bar(c, "", t=t)
        fly = ease_out(prog(t, send, send + 0.4))
        bubble_msg(c, MSG, True, lerp(PY1 - 90, 600, fly), 0.6 + 0.4 * fly)
        if t > send + 0.9:
            c.text(PX1 - 50, 670, "sent", F(BD, 26), col=GREY, anchor="rm")
            typing_dots(c, 780, t)
    year_tag(c, 2026)
    return c

def S7(t):
    c = night(t)
    phone_frame(c)
    input_bar(c, "", t=t)
    bubble_msg(c, MSG, True, 600)
    c.text(PX1 - 50, 670, "seen", F(BD, 26), col=GREY, anchor="rm")
    rep = ct("L7", 1)
    if t < rep: typing_dots(c, 780, t)
    else:
        bubble_msg(c, "I'm sorry too.", False, 790, ease_back(prog(t, rep, rep + 0.3)))
        if t > rep + 0.7: bubble_msg(c, "I miss you.", False, 910, ease_back(prog(t, rep + 0.7, rep + 1.0)))
        if t > ct("L7", 2):
            def g(l): l.rrect(PX0 + 40, 990, PX1 - 40, 1150, 24, fill=(255, 240, 200, 255), outline=None)
            c.overlay(g)
            c.text(540, 1035, "Sam's drafts:", F(XB, 34), col=INK)
            c.text(540, 1095, "2016, 2017, 2018 ... 2025", F(BD, 34), col=RED2)
    year_tag(c, 2026)
    return c

def S8(t):
    c = night(t)
    phone_frame(c)
    input_bar(c, "", t=t)
    bubble_msg(c, MSG, True, 600)
    bubble_msg(c, "I'm sorry too.", False, 790); bubble_msg(c, "I miss you.", False, 910)
    e = ease_back(prog(t, ct("L8", 1), ct("L8", 1) + 0.35))
    if e > 0:
        def band(l): l.rrect(60, 1000, 1020, 1300, 40, fill=PAPER + (255,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 1100, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 1220, "send it.", F(CV, 70), col=ORANGE)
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
