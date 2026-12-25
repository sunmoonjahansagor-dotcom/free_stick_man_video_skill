from render_ep09 import *
c = S2(2.5)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "WHY A RAISE", F(XB, 104), col=WHITE)
c.text(540, 1580, "NEVER FEELS", F(XB, 104), col=ORANGE)
c.text(540, 1720, "like enough for long", F(CV, 62), col=(210, 210, 220))
c.final().save("ZunuTales_RaiseNeverEnough_cover_1080x1920.png")
