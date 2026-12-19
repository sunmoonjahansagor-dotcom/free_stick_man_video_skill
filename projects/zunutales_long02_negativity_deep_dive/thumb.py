import sys
from render_long02 import *
c = Canvas(PAPER); paper(c)
scale(c, 660, 400, 1.0, 0, left=feathers_in(10, 80), right=rock_in(170, "cringe."), ltxt=("99 KIND", GREEN), rtxt=("1 MEAN", KETCHUP), arm=330)
zunu(c, 140, 1010, 400, dict(la=(-40, 60), ra=(40, -60)), face="shock", look=(1, -0.3))
c.cam(960, 540, 1.0)
def band(l): l.rrect(1180, -100, 2400, 2400, 0, fill=(24, 24, 30, 245), outline=None)
c.overlay(band)
c.text(1560, 230, "WHY 1", F(XB, 160), col=WHITE)
c.text(1560, 420, "BEATS", F(XB, 160), col=WHITE)
c.text(1560, 630, "99", F(XB, 230), col=ORANGE)
c.text(1560, 860, "negativity bias", F(CV, 84), col=(210, 210, 220))
im = c.final().resize((1280, 720), Image.LANCZOS)
im.save("ZunuTales_NegativityDeepDive_thumb_1280x720.png")
