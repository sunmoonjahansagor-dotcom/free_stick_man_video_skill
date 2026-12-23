from render_ep06 import *
c = S4(5.0)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "WHY THE MEDIUM", F(XB, 96), col=WHITE)
c.text(540, 1580, "POPCORN EXISTS", F(XB, 96), col=ORANGE)
c.text(540, 1720, "nobody buys it. that's the point.", F(CV, 60), col=(210, 210, 220))
c.final().save("ZunuTales_MediumPopcorn_cover_1080x1920.png")
