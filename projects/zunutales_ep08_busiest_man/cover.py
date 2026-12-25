from render_ep08 import *
c = S1(2.0)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "12 HOURS BUSY.", F(XB, 96), col=WHITE)
c.text(540, 1580, "0 PROGRESS.", F(XB, 110), col=ORANGE)
c.text(540, 1720, "the trap that feels like work", F(CV, 60), col=(210, 210, 220))
c.final().save("ZunuTales_BusiestMan_cover_1080x1920.png")
