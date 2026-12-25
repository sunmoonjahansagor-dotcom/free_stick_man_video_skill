# ZunuTales Ep.11: "One Sentence a Teacher Said" (wise feedback, teacher expectations)

**Format:** YouTube Short, 1080x1920, 40.8 s. Mixed to −14.3 LUFS with a −2.0 dBTP true peak.
**Publish:** Tue 29 Dec 2026, 12:00 PM UK (12:00 UTC). It goes out at noon because the spotlight-effect deep dive goes out at 5 PM the same day.

## Story
At nine, Zunu's teacher looks at his drawing and says "You're good at this." Thirty years later he's an artist and still remembers the words. In the middle comes the study. The video then says words aren't magic but can push. Today Zunu says one sentence to a kid looking at their drawing, and it ends with "Who said yours?" Zunu's story is fiction.

## Facts used (and how they're hedged)
- **The study:** Yeager, Purdie-Vaughns, Garcia, et al. (2014), "Breaking the cycle of mistrust: Wise interventions to provide critical feedback across the racial divide", *Journal of Experimental Psychology: General* 143(2), 804–824. In Study 1, teachers attached a note to essay feedback: "I'm giving you these comments because I have very high expectations and I know that you can reach them." Among African-American students, 71% of those who got the note revised their essays, against 17% in the control group. The difference for white students was not significant.
- **How the video says it:** "In one group of students", so it doesn't claim the result for everyone. On screen it says "one group of students, Study 1", and the note is labelled "shortened".
- **Context:** teacher-expectation effects are real but usually small (Jussim & Harber 2005), hence "Words aren't magic."

Sources:
- https://sparq.stanford.edu/sites/g/files/sbiybj19021/files/media/file/yeager_et_al._2014_-_breaking_the_cycle_of_mistrust.pdf
- https://www.Gwern.net/doc/statistics/bias/publication/2005-jussim.pdf

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep11.py video build/silent.mp4` → pre-limit the narration → `python3 mix.py build/silent.mp4 ZunuTales_TeacherSentence_FINAL.mp4 --vo build/vo_lim.wav` → `python3 cover.py`
