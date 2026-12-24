# ZunuTales Ep.7: "This Video Will Stop Mid-" (the Zeigarnik effect, honestly)

**Format:** YouTube Short, 1080x1920, 40.7 s (cut down from a 69.5 s first version, kept in `v1/`, after the channel review showed shorter Shorts keep more of their viewers). Mixed to −14.4 LUFS with a −2.0 dBTP true peak (narration pre-limited to remove a plosive spike).
**Publish:** Fri 25 Dec 2026, 12:00 PM UK (12:00 UTC).

## Story
(Short cut: 8 lines. It drops the title card and the "itch" beat and ends on a question for comments.)
Zunu's video freezes at the best part, and three days later he still wonders what was in the chest. The video then tells the famous waiter story and Zeigarnik's experiment. The twist: a 2025 meta-analysis found no reliable memory advantage for unfinished tasks. What did hold up is the urge to resume. The fix is to write down your next step.

## Facts used (and how they're hedged)
- **Waiter story:** usually attributed to Kurt Lewin in a Berlin café, but probably apocryphal, so the video says "As the story goes". The source is Boring (1957), as retold.
- **Zeigarnik (1927):** *Psychologische Forschung* 9, 1–85. Interrupted tasks were recalled roughly twice as often, so the video says "about twice" and shows "~2x".
- **The twist:** Ghibellini & Meier (2025), *Humanities and Social Sciences Communications*, a meta-analysis of the Zeigarnik and Ovsiankina effects. It found no memory advantage for unfinished tasks, but a general tendency to resume them. The unverified "two thirds resumed" figure is not used.
- **The fix:** Masicampo & Baumeister (2011), *Journal of Personality and Social Psychology*, "Consider it done!". Making a specific plan reduced intrusive thoughts about an unfinished goal. The video says "one study found".

Sources: https://en.wikipedia.org/wiki/Zeigarnik_effect · https://ideas.repec.org/a/pal/palcom/v12y2025i1d10.1057_s41599-025-05000-w.html · https://www.simplypsychology.org/zeigarnik-effect.html

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep07.py video build/silent.mp4` → `ffmpeg -i build/vo_kokoro.wav -af "alimiter=limit=0.5:attack=1:release=30:level=false" build/vo_lim.wav` → `python3 mix.py build/silent.mp4 ZunuTales_StopMid_FINAL.mp4 --vo build/vo_lim.wav` → `python3 cover.py`

## YouTube metadata
**Title:** This Video Will Stop Mid- 🧠 #psychology #shorts
