# ZunuTales Ep.6: "Why the Medium Popcorn Exists" (the decoy effect)

**Format:** YouTube Short, 1080x1920, 60.7 s. Mixed to −14.6 LUFS with a −2.0 dBTP true peak.
**Publish:** Thu 24 Dec 2026, 5:00 PM UK (17:00 UTC).

## Story
Zunu is at the cinema. The popcorn is small £3 or large £7, so he picks small. The cinema then adds a £6.50 medium. The large is now "only 50p more", so he buys the large. Nobody buys the medium; its job is to make the large look cheap.

## Facts used (and how they're hedged)
- **Decoy / attraction effect:** first named by Huber, Payne & Puto (1982), *Journal of Consumer Research*. Adding an option that is clearly worse than one existing option raises the share of that option.
- **Economist offer:** Ariely, *Predictably Irrational* (2008). In a classroom demo with about 100 MIT Sloan students:
  - With the print-only decoy: 16% chose web-only, 0% print-only, 84% print + web.
  - Without it: 68% chose web-only, 32% print + web.
  - The video says "his students" and labels it "a classroom demo". The unverified "262% more sales" claim is not used.
- **Caveat:** Frederick, Lee & Baskin (2014), "The Limits of Attraction", ran 19 studies and found the effect is often absent with realistic stimuli. The video says the trick "is weaker in real life".
- The popcorn prices are illustrative.

Sources: https://en.wikipedia.org/wiki/Decoy_effect · https://marketing.wharton.upenn.edu/wp-content/uploads/2016/10/The-Limits-of-Attraction.pdf · https://people.duke.edu/~jch8/bio/Papers/HuberPaynePutoJMR%202014.pdf

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep06.py video build/silent.mp4` → `python3 mix.py build/silent.mp4 ZunuTales_MediumPopcorn_FINAL.mp4 --vo build/vo_kokoro.wav` → `python3 cover.py`

## YouTube metadata
**Title:** Why the Medium Popcorn Exists 🍿 #psychology #shorts
**Description:** see below in this file.

```
Nobody buys the medium popcorn. That's its whole job. 🍿

It's called the decoy effect: add a worse option, and the one next to it suddenly looks like a bargain. In Predictably Irrational, Dan Ariely described an old Economist offer where a pointless "print only" option pushed 84% of his students to the bundle (32% without it). Later research found the effect is weaker with real products, but once you see it, you'll spot it on every menu.

The fix: cover the middle option and ask, "Would I still want this if the decoy wasn't there?"

Zunu's Brain Bugs: short, honest psychology with a stickman.

Sources: Huber, Payne & Puto (1982); Ariely, Predictably Irrational (2008); Frederick, Lee & Baskin (2014). Popcorn prices are illustrative.

#psychology #decoyeffect #cognitivebias #shorts #behavioraleconomics
```
