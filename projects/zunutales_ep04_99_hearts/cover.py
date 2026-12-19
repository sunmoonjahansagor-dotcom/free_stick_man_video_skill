from render_ep04 import *
c = S2(2.0)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1180, 1040, 1700, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1290, "99 LOVED IT.", F(XB, 110), col=WHITE)
c.text(540, 1430, "1 DIDN'T.", F(XB, 120), col=ORANGE)
c.text(540, 1580, "guess which one he remembers", F(CV, 64), col=(210, 210, 220))
c.final().save("ZunuTales_99Hearts_cover_1080x1920.png")
