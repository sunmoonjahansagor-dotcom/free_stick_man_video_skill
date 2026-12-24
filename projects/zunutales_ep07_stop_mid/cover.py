from render_ep07 import *
c = S1(4.6)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "THIS VIDEO WILL", F(XB, 96), col=WHITE)
c.text(540, 1580, "STOP MID-", F(XB, 110), col=ORANGE)
c.text(540, 1720, "and you'll keep thinking about it", F(CV, 58), col=(210, 210, 220))
c.final().save("ZunuTales_StopMid_cover_1080x1920.png")
