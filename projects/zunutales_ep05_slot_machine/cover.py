from render_ep05 import *
c = S8(0.75)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1180, 1040, 1700, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1290, "YOUR PHONE IS", F(XB, 100), col=WHITE)
c.text(540, 1430, "A SLOT MACHINE", F(XB, 100), col=ORANGE)
c.text(540, 1580, "and you keep pulling the lever", F(CV, 64), col=(210, 210, 220))
c.final().save("ZunuTales_SlotMachine_cover_1080x1920.png")
