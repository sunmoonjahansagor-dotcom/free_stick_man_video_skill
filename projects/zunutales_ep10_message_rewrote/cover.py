from render_ep10 import *
c = S1(4.0)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "HE DELETED IT", F(XB, 100), col=WHITE)
c.text(540, 1580, "FOR 10 YEARS", F(XB, 104), col=ORANGE)
c.text(540, 1720, "then he finally hit send", F(CV, 62), col=(210, 210, 220))
c.final().save("ZunuTales_MessageRewrote_cover_1080x1920.png")
