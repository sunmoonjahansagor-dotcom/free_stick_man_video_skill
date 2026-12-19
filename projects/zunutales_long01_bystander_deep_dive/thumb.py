import sys
from render_long01 import *
c = Canvas(SKY); c.cam(934, 1000, 0.95)
street(c)
draw_crowd(c, faces=lambda i, w: "smile" if w == "zunu" else "neutral", look_fn=lambda i, x: ((380 - x) / 400, 0.6),
           pose_fn=lambda i, w: dict(ra=(100, -10)) if w == "zunu" else None)
downed(c, 380, 1330, 380)
c.cam(960, 540, 1.0)
def band(l): l.rrect(1100, -100, 2400, 2400, 0, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(1500, 250, "WHY", F(XB, 150), col=WHITE)
c.text(1500, 420, "CROWDS", F(XB, 150), col=WHITE)
c.text(1500, 600, "FREEZE", F(XB, 160), col=ORANGE)
c.text(1500, 790, "(and how to", F(CV, 84), col=(210, 210, 220))
c.text(1500, 880, "break it)", F(CV, 84), col=(210, 210, 220))
im = c.final().resize((1280, 720), Image.LANCZOS)
im.save("ZunuTales_BystanderDeepDive_thumb_1280x720.png")
