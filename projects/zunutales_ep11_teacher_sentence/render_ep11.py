#!/usr/bin/env python3
"""ZunuTales Ep.11 — "One Sentence a Teacher Said" (wise feedback). Reuses the Ep.1 rig.
  python3 render_ep11.py still 12.0 out.png
  python3 render_ep11.py sheet out.png 1,2,3
  python3 render_ep11.py video build/silent.mp4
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
BOARD = (46, 84, 66); SKY = (120, 170, 230)

def room(t):
    c = Canvas(WARM); paper_bg(c, col=WARM); c.cam(540, 960, 1.0)
    return c

def chalkboard(c, txt=None, k=1.0):
    c.rrect(90, 170, 990, 640, 18, fill=BOARD, outline=(120, 80, 50), w=16)
    if txt and k > 0:
        n = int(len(txt) * clamp(k, 0, 1))
        c.text(540, 405, txt[:n], F(CV, 78), col=(240, 240, 230))

def drawing(c, x, y, s=1.0, rot_hold=True):
    w, h = 220 * s, 170 * s
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 6, fill=WHITE, outline=INK, w=4)
    c.circle(x + w * 0.28, y - h * 0.22, 20 * s, fill=GOLD, outline=None)
    c.poly([(x - w * 0.3, y + h * 0.3), (x - w * 0.3, y - h * 0.02), (x - w * 0.1, y - h * 0.25), (x + w * 0.1, y - h * 0.02), (x + w * 0.1, y + h * 0.3)], fill=(240, 130, 110), outline=INK, w=3)
    c.line([(x - w * 0.45, y + h * 0.32), (x + w * 0.45, y + h * 0.32)], GREEN, 6)

def kid(c, x, y, face="smile", pose=None, look=(0, -0.3)):
    return stickman(c, x, y, 320, pose or dict(la=(-70, -10), ra=(-70, 10)), face=face, look=look)

def S1(t):
    c = room(t)
    chalkboard(c)
    tag(c, 540, 120, "AGE 9", F(XB, 52), s=ease_back(prog(t, 0.1, 0.4)), bg=GOLD, col=INK)
    kid(c, 360, 1330, face="neutral")
    drawing(c, 360, 1040, 0.9)
    lean = ease(prog(t, ct("L1", 1), ct("L1", 1) + 0.6))
    stickman(c, 760, 1330, 540, dict(la=(lerp(20, 60, lean), lerp(10, -30, lean))), face="neutral", look=(-1, 0.5), who="mira")
    return c

def S2(t):
    c = room(t)
    chalkboard(c, "You're good at this.", prog(t, 0.0, 0.8))
    kid(c, 360, 1330, face="smile" if t > 0.3 else "neutral")
    drawing(c, 360, 1040, 0.9)
    stickman(c, 760, 1330, 540, dict(la=(60, -30)), face="smile", look=(-1, 0.5), who="mira")
    if t > 0.3:
        for i in range(5):
            a = i * 1.25 + t * 2
            c.circle(360 + math.cos(a) * 190, 1010 + math.sin(a) * 130, 9, fill=GOLD, outline=None)
    return c

def easel(c, x, y):
    c.line([(x - 120, y), (x, y - 560)], (140, 95, 60), 12); c.line([(x + 120, y), (x, y - 560)], (140, 95, 60), 12)
    c.rrect(x - 170, y - 520, x + 170, y - 200, 8, fill=WHITE, outline=INK, w=6)
    c.circle(x - 60, y - 410, 50, fill=GOLD, outline=None)
    c.poly([(x - 150, y - 220), (x - 40, y - 340), (x + 40, y - 270), (x + 100, y - 360), (x + 150, y - 220)], fill=SKY, outline=None)

def S3(t):
    c = room(t)
    tag(c, 540, 200, "30 YEARS LATER", F(XB, 60), s=ease_back(prog(t, 0.05, 0.35)), bg=INK, col=WHITE)
    easel(c, 760, 1330)
    stickman(c, 340, 1330, 500, dict(ra=(60, -20)), face="smile", look=(1, -0.2))
    if t > ct("L3", 1):
        k = ease_back(prog(t, ct("L3", 1), ct("L3", 1) + 0.35))
        bubble(c, 340, 470, 520, 140, "You're good at this.", F(CV, 52), tail=(0, 1), scale=k)
    return c

def essay(c, x, y, s=1.0):
    w, h = 380 * s, 500 * s
    c.rrect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, 10, fill=WHITE, outline=INK, w=6)
    c.text(x, y - h / 2 + 50, "ESSAY", F(XB, 40), col=INK)
    for i in range(7):
        yy = y - h / 2 + 110 + i * 45
        c.line([(x - w / 2 + 30, yy), (x + w / 2 - 30 - (60 if i % 3 == 2 else 0), yy)], (200, 200, 210), 6)
    c.line([(x - 60, y - 40), (x + 80, y - 40)], RED2, 5); c.line([(x - 100, y + 50), (x + 40, y + 50)], RED2, 5)
    c.text(x + 120, y + 5, "?", F(XB, 50), col=RED2)

def S4(t):
    c = room(t)
    if t < ct("L4", 1):
        stickman(c, 540, 1330, 500, face="worried", look=(0, -0.4))
        bubble(c, 540, 520, 640, 150, "can ONE sentence matter?", F(XB, 42), tail=(0, 1), scale=ease_back(prog(t, 0.05, 0.35)))
    else:
        c.text(540, 210, "Yeager et al. (2014), J. Exp. Psych.: General", F(BD, 30), col=GREY)
        essay(c, 540, 820, ease_back(prog(t, ct("L4", 1), ct("L4", 1) + 0.35)))
        if t > ct("L4", 2):
            k = ease_back(prog(t, ct("L4", 2), ct("L4", 2) + 0.35))
            c.rrect(560, 1020 - 70 * k, 900, 1020 + 70 * k, 8, fill=(255, 230, 120), outline=INK, w=5)
            if k > 0.8: c.text(730, 1020, "+ ONE LINE", F(XB, 46), col=INK)
    return c

def S5(t):
    c = room(t)
    k = ease_back(prog(t, 0.0, 0.35))
    c.rrect(110, 560 - 300 * k, 970, 560 + 300 * k, 14, fill=(255, 236, 140), outline=INK, w=6)
    if k > 0.8:
        a = clamp((t - 0.1) / max(0.5, ct("L5", 1) - 0.2), 0, 1); b = clamp((t - ct("L5", 1)) / 0.9, 0, 1)
        l1 = "I have very high"; l2 = "expectations, and"; l3 = "I know you can"; l4 = "reach them."
        full = [l1, l2, l3, l4]; prog_chars = int((len(l1) + len(l2)) * a) + int((len(l3) + len(l4)) * b)
        y = 380
        for ln in full:
            n = min(len(ln), max(0, prog_chars)); prog_chars -= len(ln)
            if n > 0: c.text(540, y, ln[:n], F(CV, 84), col=INK)
            y += 120
    c.text(540, 960, "(the teacher's note, shortened)", F(BD, 30), col=GREY)
    stickman(c, 540, 1360, 340, face="wide", look=(0, -0.8))
    return c

def S6(t):
    c = room(t)
    c.text(540, 200, "students who REVISED their essay", F(XB, 44), col=INK)
    c.text(540, 260, "one group of students, Study 1", F(BD, 30), col=GREY)
    base = 1250; top = 400
    for k, (lab, v, col, t0) in enumerate((("WITH THE LINE", 71, ORANGE, ct("L6", 1) - 0.1), ("WITHOUT", 17, GREY2, ct("L6", 3) - 0.1))):
        x = 340 + k * 400
        c.rrect(x - 130, top, x + 130, base, 18, fill=(235, 232, 225), outline=INK, w=5)
        g = ease_out(prog(t, t0, t0 + 0.8))
        hh = (base - top) * v / 100 * g
        if hh > 10: c.rrect(x - 130, base - hh, x + 130, base, 18, fill=col, outline=INK, w=5)
        if g > 0.05: c.text(x, base - hh - 60, f"{int(round(v * g))}%", F(XB, 80), col=INK)
        c.text(x, base + 55, lab, F(XB, 40), col=INK)
    return c

def S7(t):
    c = room(t)
    if t < ct("L7", 2) + 0.15:
        tag(c, 540, 300, "NOT MAGIC", F(XB, 60), s=ease_back(prog(t, 0.05, 0.35)), bg=WHITE, col=INK)
        if t > ct("L7", 1): tag(c, 540, 460, "BUT A PUSH", F(XB, 60), s=ease_back(prog(t, ct("L7", 1), ct("L7", 1) + 0.3)), bg=ORANGE, col=WHITE)
        p = ease(prog(t, ct("L7", 1), ct("L7", 1) + 0.6))
        x = lerp(300, 620, p)
        stickman(c, x, 1330, 420, face="smile", look=(1, 0))
        c.line([(140, 1335), (940, 1335)], INK, 6)
    else:
        tag(c, 540, 200, "TODAY", F(XB, 60), s=ease_back(prog(t, ct("L7", 2) + 0.15, ct("L7", 2) + 0.45)), bg=GOLD, col=INK)
        stickman(c, 720, 1330, 540, dict(la=(60, -30)), face="smile", look=(-1, 0.5))
        kid(c, 330, 1330, face="smile" if t > ct("L7", 3) + 0.8 else "neutral", look=(0.4, -0.5))
        drawing(c, 330, 1040, 0.9)
        if t > ct("L7", 3):
            bubble(c, 700, 560, 300, 130, ". . .", F(XB, 60), tail=(0, 1), scale=ease_back(prog(t, ct("L7", 3), ct("L7", 3) + 0.3)))
    return c

def S8(t):
    c = room(t)
    stickman(c, 720, 1330, 540, dict(la=(60, -30)), face="smile", look=(-1, 0.5))
    kid(c, 330, 1330, face="smile", look=(0.4, -0.5))
    drawing(c, 330, 1040, 0.9)
    e = ease_back(prog(t, 0.2, 0.55))
    if e > 0:
        def band(l): l.rrect(60, 170, 1020, 500, 40, fill=PAPER + (255,), outline=None)
        c.overlay(band, min(1, e))
        c.text(540, 280, "ZunuTales", F(XB, max(1, 104 * e)), col=INK)
        c.text(540, 410, "who said YOURS?", F(CV, 70), col=ORANGE)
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
