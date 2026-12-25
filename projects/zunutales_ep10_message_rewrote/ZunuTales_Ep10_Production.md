# ZunuTales Ep.10: "The Message He Rewrote Every Year" (people underestimate how much reaching out is appreciated)

**Format:** YouTube Short, 1080x1920, 34.9 s. Mixed to −14.2 LUFS with a −2.1 dBTP true peak.
**Publish:** Mon 28 Dec 2026, 5:00 PM UK (17:00 UTC).

## Story
Every year from 2016, Zunu types "I'm sorry. I miss you." to his old friend Sam, then deletes it. The study comes in the middle. In 2026 he hits send, and Sam replies "I'm sorry too. I miss you." Sam had drafted the same message every year. The video ends with "Who's the message you keep rewriting?" Sam and the story are fiction.

## Facts used (and how they're hedged)
- **The study:** Liu, Rim, Min & Min (2022 online; *Journal of Personality and Social Psychology* 124(4), 754–771, 2023), "The surprise of reaching out: Appreciated more than we think". In preregistered experiments with more than 5,900 participants (per the APA press release), initiators underestimated how much recipients appreciated being contacted. The gap was larger when the contact was more surprising, for example between more socially distant people.
- **On screen:** the bars are labelled "(bars illustrative)", with no numbers.

Sources: https://pubmed.ncbi.nlm.nih.gov/35816566/ · https://www.apa.org/news/press/releases/2022/07/friends-enjoy-being-reached

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep10.py video build/silent.mp4` → pre-limit the narration → `python3 mix.py build/silent.mp4 ZunuTales_MessageRewrote_FINAL.mp4 --vo build/vo_lim.wav` → `python3 cover.py`
