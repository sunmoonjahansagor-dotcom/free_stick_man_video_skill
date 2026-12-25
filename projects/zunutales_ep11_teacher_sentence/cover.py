from render_ep11 import *
c = S2(1.5)
c.cam(540, 960, 1.0)
def band(l): l.rrect(40, 1330, 1040, 1820, 40, fill=(24, 24, 30, 240), outline=None)
c.overlay(band)
c.text(540, 1440, "ONE SENTENCE", F(XB, 104), col=WHITE)
c.text(540, 1580, "FOR 30 YEARS", F(XB, 104), col=ORANGE)
c.text(540, 1720, "what a teacher's words can do", F(CV, 60), col=(210, 210, 220))
c.final().save("ZunuTales_TeacherSentence_cover_1080x1920.png")
