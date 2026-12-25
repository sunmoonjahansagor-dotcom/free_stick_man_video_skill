# ZunuTales Ep.9: "Why a Raise Never Feels Like Enough" (hedonic adaptation)

**Format:** YouTube Short, 1080x1920, 40.8 s. Mixed to −14.4 LUFS with a −1.8 dBTP true peak.
**Publish:** Sun 27 Dec 2026, 5:00 PM UK (17:00 UTC).

## Story
Zunu gets a raise and is thrilled. Three months later it feels normal and he wants another. This is hedonic adaptation.
- **The famous 1978 lottery study:** winners weren't much happier than other people.
- **The twist:** it had only 22 winners, and a much bigger Swedish study found lasting gains in life satisfaction.
- **The takeaway:** money can help, but the thrill fades. Notice what you have, on purpose.
- **The ending:** a comment question.

## Facts used (and how they're hedged)
- **Brickman, Coates & Janoff-Bulman (1978),** *Journal of Personality and Social Psychology* 36(8): 22 major lottery winners were not significantly happier than controls.
- **Lindqvist, Östling & Cesarini (2020),** *Review of Economic Studies* 87(6), 2703–2726: Swedish lottery players surveyed 5–22 years later. Large-prize winners showed sustained increases in overall life satisfaction lasting over a decade, with smaller effects on happiness and mental health. The video says "life satisfaction", not "happiness".
- **The chart:** illustrative, with no values.
- **"Notice what you have, on purpose":** offered as a suggestion ("one way to slow it"), not as a study finding.

Sources: https://www.nber.org/papers/w24667 · https://econpapers.repec.org/RePEc:oup:restud:v:87:y:2020:i:6:p:2703-2726.

## Pipeline
`python3 tts.py` → `python3 build_timeline.py` → `python3 render_ep09.py video build/silent.mp4` → pre-limit the narration (`alimiter=limit=0.5`) → `python3 mix.py build/silent.mp4 ZunuTales_RaiseNeverEnough_FINAL.mp4 --vo build/vo_lim.wav` → `python3 cover.py`
