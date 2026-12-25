# ZunuTales Ep.8: "The Busiest Man Who Did Nothing" (the mere urgency effect)

**Format:** YouTube Short, 1080x1920, 36.9 s (new 30–40 s target). Mixed to −14.4 LUFS with a −2.0 dBTP true peak.
**Publish:** Sat 26 Dec 2026, 5:00 PM UK (17:00 UTC).

## Story
Zunu works 12 hours on emails, calls and meetings, while the one important project sits untouched. The trap is the mere urgency effect. The fix: ask what one thing would matter most today, and keep each task's payoff in mind. Zunu does the project first and is done by noon. The video ends on a comment question.

## Facts used (and how they're hedged)
- **The study:** Zhu, Yang & Hsee (2018), "The Mere Urgency Effect", *Journal of Consumer Research* 45(3), 673–690. In five experiments, people chose tasks with spurious urgency (an "illusion of expiration") over tasks with objectively larger payoffs.
- **The fix:** in one experiment, reminding people of the payoffs at the moment of choice reduced the effect. The video says "In the study, reminding people what each task was worth weakened the trap."
- **On screen:** the coins and timer are illustrative, with no numbers shown.

Sources: https://hub.jhu.edu/2018/05/31/meeting-deadlines-time-management-behaviors · https://medicalxpress.com/news/2018-06-people-tend-impractical-ineffective-approaches.pdf

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep08.py video build/silent.mp4` → pre-limit the narration (`alimiter=limit=0.5`) → `python3 mix.py build/silent.mp4 ZunuTales_BusiestMan_FINAL.mp4 --vo build/vo_lim.wav` → `python3 cover.py`
