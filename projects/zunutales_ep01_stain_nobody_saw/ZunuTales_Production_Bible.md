# ZunuTales — Production Bible, Episode 1: "The Stain Nobody Saw"

**Deliverables in this folder**

| File | What it is |
|---|---|
| `ZunuTales_StainNobodySaw_FINAL.mp4` | **Finished 9:16 Short**: 1080×1920, 30 fps, 41.5 s. Narration, burned-in captions, music and timed SFX, mastered to −14.7 LUFS / −1.9 dBTP. |
| `ZunuTales_StainNobodySaw_narration_stem.wav` | The narration track alone (for re-mixes or a replacement voice) |
| `ZunuTales_StainNobodySaw_cover_1080x1920.png` | Shorts cover / thumbnail |
| `render.py` | Stickman renderer (pure code: PIL + FFmpeg). Includes the Zunu character rig. |
| `mix.py` | Audio mixer: VO + ducked music + SFX, two-pass loudness to −14 LUFS with a −1.5 dBTP-safe limiter |
| `timeline.json` | Single source of truth: narration windows, caption chunks, scene times, every SFX cue, music cues |
| `audio/` | Licensed music and SFX actually used, with license evidence, hashes and `CREDITS.md` |
| `fonts/` | Poppins and Caveat (SIL OFL), with license files |

---

## PHASE 1 — Repository research: what we took from each repo

### `stickman-video-director` (the deepest resource)
- **Narrative blueprints** (`references/narrative-blueprints.md`): 36 story archetypes in 7 tracks, all built on **Hook → Setup → Escalation → Turn → Button**. Episode 1 uses track 3, "Whiteboard Psychology", archetype 3.3, the *Named-Concept Relief Map*: describe a private mental spiral in plain detail, then give it its real name, then relieve it. Its guardrails became our rules: reuse structure only, never copy wording, never invent statistics.
- **Opening direction** (`b4-opening-direction.md`): the first 3 seconds need a *readable change in the main picture*, not just a title over a static image. We applied this: the drop falls, then the SPLAT lands, then the spotlight slams on, all inside 1.3 s. Its "unchanged picture ≤ 3 s" rule shaped our pacing.
- **Action review and B1 style docs**: every new idea gets a whole new picture or prop state. The eye is led to the exact spot that matters; here that is always the stain.
- **Audio library** (`b-audio-library.md`, `music-sourcing-and-license.md`): 774 offline SFX and 31 music tracks, each with a license record and hash. We used its `export` tool, which copied evidence and credits into `audio/`. License rule applied: no "copyright-free" claims without the actual license. Every track's license is recorded.
- **Title formats** (`youtube-title-formats.md`): 30 title structures in 10 psychological angles. The kit itself says they carry **no guaranteed CTR**. Our 5 titles use 5 different angles.
- **Thumbnail & publishing kit**: one true story conflict, a clear silhouette, a single focal point, mobile-readable text.

### `free_stick_man_video_skill` (GrowKaz / Comicron-style harness)
- **6-step pipeline**: script breakdown → audio → staging → motion → render → QC. We followed the same order.
- **"Camera never stops" + 2.0–2.8 s visual-change law**: every scene has a slow push or drift, and a new visual event lands roughly every 1.5–3 s.
- **FK stickman rig idea** (rotate joints, never move endpoints) → our rig computes each limb from shoulder/hip angles, so limbs never detach.
- **Captions doctrine**: 1–4 words visible, the active punch-word in an accent colour, kept clear of the 9:16 dead zones. Our captions sit at y≈1450–1550 with ALL-CAPS punch words in brand orange.
- **Audio mastering checklist**: −14 LUFS, −1.5 dBTP, music ducked under VO. Implemented in `mix.py`.
- ⚠️ **Flagged, not trusted:** `faceless-shorts/SKILL.md` says "retention drops by 35%" if a frame lingers past 3 s. No source is given, so we treat it as folklore, not data.

### `remotion`
- A React video framework with `template-tiktok` (vertical, captions), `@remotion/captions`, `transitions` and `sfx`. **Not used to render Ep. 1**, because a pure-Python renderer was faster to build and run offline here. **Recommended for scaling**: once the brand look is locked, porting the rig to a Remotion component allows templated episodes.

### `FFmpeg`
- The encoding/mixing backbone: libx264 encode, `sidechaincompress` ducking, `loudnorm` mastering and `ebur128` loudness measurement.

---

## PHASE 2 — Trend research

### A. Verified (from primary or reputable sources)
1. **Shorts view counting changed on 31 March 2025.** A view now counts every time a Short starts or replays, with no minimum watch time. The old metric became **"engaged views"**, which drive YPP monetization ([TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted), [Digital Music News](https://www.digitalmusicnews.com/2025/03/27/how-does-youtube-shorts-count-views-2025/), [Sprout Social](https://support.sproutsocial.com/hc/en-us/articles/35874991211533-YouTube-Shorts-View-Count-Update-March-2025)). → *Implication:* loops inflate views, but **engaged views are what pay**, so design for staying past the first seconds, not just for replays.
2. **YouTube's "inauthentic content" monetization policy** (renamed July 2025, clarified July 2026) targets mass-produced, repetitive, template-swapped content across the **whole channel** ([TechCrunch 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows), [TechCrunch 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/), [Tubefilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/), [YouTube Help](https://support.google.com/youtube/answer/1311392)). → *Implication:* ZunuTales must be a **recurring character + original stories + its own point of view**, never a reskinned template farm. This is the biggest strategic risk for faceless stickman channels.
3. **The spotlight effect is real, peer-reviewed psychology**: Gilovich, Medvec & Savitsky (2000), *JPSP* 78(2), 211–222. People wearing an embarrassing T-shirt overestimated how many others noticed it ([PubMed](https://pubmed.ncbi.nlm.nih.gov/10707330/), [Kellogg](https://www.kellogg.northwestern.edu/academics-research/research/detail/2000/the-spotlight-effect-in-social-judgment-an-egocentric-bias), [Wikipedia summary](https://en.wikipedia.org/wiki/Spotlight_effect), [Psychology Today](https://www.psychologytoday.com/us/blog/between-you-and-me/201311/have-you-fallen-prey-to-the-spotlight-effect)). The often-quoted "~50% guessed vs ~25% actual" figures could **not** be confirmed in my search, so **the script uses no numbers.**

### B. Reported by secondary sources (directional only, unverified)
- Shorts are a large share of discovery. A Metricool 2026 study says 6 in 10 organic views come from the Shorts feed ([Metricool](https://metricool.com/faceless-youtube-channel/)).
- Stickman channels are shifting from fight/skill clips to **storytelling**: mystery, true-crime-style tales, psychology ([Medium guide](https://medium.com/no-time/how-to-build-a-profitable-stickman-animation-channel-using-ai-5fb2a48595d7), [Satura AI](https://saturaai.com/blog/why-stick-figure-youtube-videos-keep-breaking-out-in-2026-jpkuyd)).
- Stick-figure explainers on psychology, money and self-improvement have individual videos in the millions of views, e.g. *Psychology of Money* summaries and addiction explainers ([AutonoLab – psychology](https://blog.autonolab.com/niches/2026-01-23-faceless-youtube-psychology/), [AutonoLab – self-improvement](https://blog.autonolab.com/niches/2025-11-11-faceless-youtube-self-improvement/)).
- Creator blogs consistently say the first ~3 seconds and an early, clear payoff matter most; numbers like "1.7 s average swipe" are **unsourced** ([vidIQ blog](https://vidiq.com/blog/post/youtube-shorts-algorithm/), [ContentStudio](https://contentstudio.io/blog/youtube-shorts-analytics-guide)).
- Other sources: [vidIQ faceless ideas](https://vidiq.com/blog/post/faceless-youtube-channel-ideas/), [Fliki niches](https://fliki.ai/blog/best-faceless-youtube-niches), [AutonoLab animation](https://blog.autonolab.com/niches/2026-01-01-faceless-youtube-animation/), [AutonoLab storytelling](https://blog.autonolab.com/niches/2026-01-26-faceless-youtube-storytelling/), [Search Engine Journal](https://searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/), [Windows Central](https://www.windowscentral.com/software-apps/youtube-ramps-up-campaign-against-ai-slop-with-stricter-monetization-caveats-on-inauthentic-and-repetitive-videos), [Social Media Today](https://www.socialmediatoday.com/news/youtube-clarifies-monetization-update-inauthentic-repeated-content/752892/), [Entrepreneur](https://www.entrepreneur.com/business-news/youtube-shorts-will-see-more-view-counts-earnings/489190), [Epidemic Sound](https://www.epidemicsound.com/blog/what-counts-as-a-youtube-view/).

### C. Not done, needs your approval
Channel-level data (breakout outliers, keyword volume, competitor channels) needs the **vidIQ** tools, which cost **5 credits per call**. I did not spend credits without your OK. A useful first pass would be about 4 calls (~20 credits): outliers for "stickman psychology" and "stickman story" Shorts, plus keyword research on "spotlight effect" and "overthinking".

### D. Our predictions (professional judgement, not data)
- **Stop-scroll:** a concrete, physical micro-disaster in frame 1 (a drip, a splat) beats a text question.
- **Watch to the end:** a story question opened at 0 s ("did everyone see it?") and answered at ~24 s, then a **second twist** at ~32 s (everyone has a stain).
- **Replay:** the last frame flows back into the first (coffee/stain motif), and the final reveal rewards a second look at earlier crowd shots.
- **Comments/shares:** universal insecurity plus a non-preachy truth people want to send to a friend who overthinks.
- **Brand:** one recurring character (Zunu: curl of hair, orange scarf, white shirt) makes episodes recognisable, and helps against the "inauthentic/repetitive" risk.

---

## PHASE 3 — 15 original concepts

Viral scores are **estimates**, a professional judgement rather than a prediction or guarantee.

| # | Title | Topic / audience | First-2-second hook | Story (short) | Why watch / trigger | Retention potential | Length | Score* |
|---|---|---|---|---|---|---|---|---|
| 1 | **The Stain Nobody Saw** | Spotlight effect · 16–35, overthinkers | A coffee drop SPLATS on a white shirt; spotlight slams on | Zunu hides a stain all day and stays silent in the meeting. "What shirt?" Everyone's hiding a stain. | Self-recognition, social anxiety relief, double twist | High: question opens at 0 s, answered at 24 s, second twist at 32 s | 40–45 s | **8.5** |
| 2 | The Mirror Is One Second Late | Micro-horror · 13–30 | Zunu waves; the reflection waves… late | Each day the lag grows. Final: Zunu stops smiling; the reflection doesn't. | Dread, "rewatch to check" | High (loop: lag resets) | 30 s | 7.5 |
| 3 | Why a Raise Never Feels Like Enough | Hedonic adaptation · 20–40 | A paycheck lands; Zunu's treadmill speeds up | Each raise speeds up the treadmill; happiness meter returns to the same mark | Money relatability, "aha" | Medium-high | 40 s | 7.5 |
| 4 | Night-You vs Morning-You | Revenge bedtime procrastination · students, workers | 2:47 AM, phone glow, "one more video" | Night-Zunu steals sleep to "get his time back"; Morning-Zunu pays. Twist: they take turns punishing each other. | Painfully relatable (watched at night!) | High | 35 s | 8.0 |
| 5 | The Message He Rewrote Every Year | Regret, friendship · 18–45 | "I'm sorry" typed… deleted | Ten years of unsent apologies. Twist: his friend's chat showed "typing…" every year too. | Emotion, shares ("text them") | High | 40 s | 8.0 |
| 6 | The Shop That Buys Your Hours | Money/time parable · 18–35 | A shop sign: "WE BUY HOURS" | Zunu sells an hour a day for cash; old Zunu tries to buy them back at 100× | Life-lesson gut punch | Medium-high | 45 s | 7.5 |
| 7 | There's a Slot Machine in Your Pocket | Variable rewards · teens–30s | Thumb pulls down… "ka-ching" | Pull-to-refresh as a lever; random rewards keep the hand pulling | Curiosity + self-awareness | Medium | 35 s | 7.0 |
| 8 | Why Nobody Helped | Bystander effect + the fix · all ages | A man collapses; 20 people look at each other | Everyone waits for someone else. Zunu points: "YOU in the red hat, call for help." | Useful, could save a life, shareable | High | 40 s | 8.0 |
| 9 | The Paper Plane at 3:33 AM | Mystery · 13–30 | A plane lands on his desk, dated tomorrow | Every night, tomorrow's note comes true. Twist: Zunu folds them himself, sleepwalking. | Suspense, theory comments | Medium-high | 45 s | 7.0 |
| 10 | The Busiest Man Who Did Nothing | Busyness vs progress · workers | Zunu sprints with a box… back to the start | 12 hours moving the same box; a calm coworker moves one box and finishes | Satire, workplace | Medium | 35 s | 6.5 |
| 11 | One Sentence a Teacher Said | Power of words · 16–45 | Chalk: "You're good at this." | One remark steers his whole life; ends: "Who said yours?" | Nostalgia, comment bait (genuine) | Medium-high | 40 s | 7.5 |
| 12 | Why the Medium Popcorn Exists | Decoy effect · 16–40 | Three popcorn sizes; the medium sweats | The medium only exists to make the large look smart | Money "gotcha" | Medium-high | 35 s | 7.5 |
| 13 | The Extra Person in Every Photo | Horror twist · 13–25 | A class photo… one blurry face too many | Each year the figure gets closer. Last photo: Zunu is the blur. | Creepy, rewatch | Medium | 35 s | 7.0 |
| 14 | 99 Hearts and 1 Rock | Negativity bias · creators, students | Zunu's backpack: 99 feathers, 1 heavy rock | He carries only the rock all day; drops it, finally sees the feathers | Relief, creator community shares | High | 40 s | 8.0 |
| 15 | This Video Will Stop Mid- | Zeigarnik effect (meta) · curious viewers | The narrator cuts off mid-sentence | Explains why unfinished things haunt you, then finishes the sentence on the loop | Novelty, loop | Medium (risky: may annoy) | 30 s | 7.0 |

### The best 5, and why they beat the rest
1. **#1 The Stain Nobody Saw (8.5):** the most *visual* psychology (a literal spotlight, literal eyes), universal, grounded in a real study, and it has two payoffs ("What shirt?" + "everyone's hiding one"). Its props are a cup and a stain, so stickman can carry it completely. **→ Produced as Episode 1.**
2. **#4 Night-You vs Morning-You (8.0):** the audience watches it at the exact moment it describes. Two versions of the same character is a strong visual device.
3. **#8 Why Nobody Helped (8.0):** high share value, because it is practical and safety-positive. "Point at one specific person" is a concrete takeaway.
4. **#14 99 Hearts and 1 Rock (8.0):** one simple metaphor object, very loopable, and it speaks directly to creators, who share it.
5. **#5 The Message He Rewrote Every Year (8.0):** the strongest emotion, and its twist is a call to action people take outside the app.

**Why the other 10 rank lower:** they are less visually self-explanatory (#7, #12), riskier in tone or format (#15, #13), closer to existing genre clichés (#2, #9), or narrower in audience (#10, #11). #3 and #6 are good but more "lesson", less "story twist".

**Brand series recommendation:** "Zunu's Brain Bugs". Each episode is one real psychological bias told as a 40-second everyday tale with Zunu. Every episode keeps the same intro grammar (an object close-up plus a sound in frame 1) and the same end card. That gives a recognisable identity and avoids "mass-produced" sameness, because every story, set and twist is new.

---

## PHASE 4 — Final script: "The Stain Nobody Saw" (41.5 s as recorded, 9:16)

| Time | Beat | Narration |
|---|---|---|
| 0.0–3.0 | **HOOK** | "One drop of coffee… and Zunu's whole day fell apart." |
| 3.0–6.4 | Setup | "White shirt. Big meeting. A brown stain, dead center." |
| 6.4–9.4 | Escalation 1 | "On the train, he was sure everyone was staring." |
| 9.4–14.2 | Escalation 2 (comic) | "So he hid it. Behind his folder. Then his hand. Then… his whole arm." |
| 14.2–19.6 | Cost | "In the meeting, he didn't say a word. His best idea stayed trapped in his head." |
| 19.6–23.4 | Turn setup | "That night, he finally asked a coworker, 'Did you see my shirt?'" |
| 23.4–26.0 | **TWIST 1** | "She blinked. 'What shirt?'" |
| 26.0–31.4 | Name it (fact) | "Psychologists call it the spotlight effect. We feel watched far more than we really are." |
| 31.4–36.4 | **TWIST 2** | "But look closer. She's hiding a stain too. So is he. So is everyone." |
| 36.4–41.0 | **Final line** | "We're all too busy hiding our own stain… to ever notice yours." |
| 41.0–42.0 | End card / loop | (music only) *ZunuTales: tiny stories, big truths* |

About 115 words at ~2.7 words/second. Every line either moves the story forward or pays it off; no greetings, no "in this video".

---

## PHASE 5 — Voiceover

**Status: ✅ recorded and mixed into the final video.**
- **Engine:** Kokoro-82M, an open-source neural TTS (Apache-2.0 licence, commercial use allowed), run offline in this session. ElevenLabs had no credits left; vidIQ voiceover was not used, so no credits were spent.
- **Narrator:** Kokoro voice `am_michael`, a warm American male, at 1.1× speed.
- **Mira's line "What shirt?":** a second voice, `af_heart`, so the twist lands as a real other person speaking.
- **Recording method:** each line was recorded separately and silence-trimmed, then placed with deliberate pauses: short between setup lines, 0.5 s of air before the concept card, and a beat between "She blinked." and "What shirt?". The whole cut (scenes, captions, SFX, music) was then **re-timed to the measured audio** (`timeline.json` holds each line's real start/end).
- **Mix:** music is sidechain-ducked under the voice; the voice is high-passed at 80 Hz.

**Script as performed:**
```
One drop of coffee... and Zunu's whole day fell apart.
White shirt. Big meeting. A brown stain, dead center.
On the train, he was sure everyone was staring.
So he hid it. Behind his folder. Then his hand. Then... his whole arm.
In the meeting, he didn't say a word. His best idea stayed trapped in his head.
That night, he finally asked a coworker, "Did you see my shirt?"
She blinked.  [Mira:] "What shirt?"
Psychologists call it the spotlight effect. We feel watched far more than we really are.
But look closer. She's hiding a stain too. So is he. So is everyone.
We're all too busy hiding our own stain... to ever notice yours.
```

**Optional upgrade:** a human-quality expressive read, for example ElevenLabs "Jesse – Warm, Grounded Storyteller" (`h2xIjZ55vV0VPubOhQSe`, model `eleven_v4`) once credits are topped up. Use these emotion tags: `[curious]` on the hook, `[tense]` on the train line, `[nervous]` on "Did you see my shirt?", `[confused]` on "What shirt?", `[thoughtful]` on the definition, `[softly]` on the last line. To swap the voice in: record each line, update the line starts in `timeline.json`, run `python3 render.py video build/silent.mp4`, then `python3 mix.py build/silent.mp4 OUT.mp4 --vo new_voice.wav`.

**Disclosure note:** the narration is synthetic. For a clearly animated story, YouTube's altered/synthetic-content label is generally aimed at realistic depictions; check the current Creator Studio prompt at upload time.

---

## PHASE 6 — Scene-by-scene animation direction

**Character bible (locked):**
- **Zunu:** round white head, **signature spiral curl** on top, **orange scarf**, white shirt-torso, navy tie, ink-black limbs.
- **Mira:** dark top-bun, **teal scarf**.
- **Extras:** pastel shirts, no scarves.

**Look:** warm paper `#FBF7EF` with a faint grid by day, navy `#1C243C` city at night, spotlight yellow `#FFD666`, brand orange `#FF7A1A`.

| Scene | Time | Narration | Picture & acting | Camera | Props / FX | Transition | SFX | Music |
|---|---|---|---|---|---|---|---|---|
| S1 Hook | 0.0–3.4 | "One drop… fell apart." | Zunu (huge, chest-centred) holds the Z-cup; it tips; one drop falls (0.15→1.05 s) and **SPLATS**; face goes neutral→shock; arms fly out; sweat drop | Slow push 1.0→1.25 plus impact shake at the splat | Splash droplets; **spotlight slams on** with vignette | Hard cut + swish | drip 0.15, splat 1.05, light switch 1.15 | "Investigations" starts |
| S2 Setup | 3.4–7.0 | "White shirt… dead center." | Worried Zunu, fidgeting arms | Gentle push-in | Tags pop: **WHITE SHIRT** (3.3), clock **MEETING 9:00** (4.2); red marker circles the stain, then "dead center" scribble (5.5–6.1) | Swish | pops 3.35/4.2, marker 5.55 | — |
| S3 Train | 7.0–9.55 | "…everyone was staring." | Zunu holds the strap; 4 passengers; at 8.1 **all heads snap** to him, eyes go wide | Train sway + push | Spotlight on Zunu; **giant eyes open on the windows and walls** (8.6); scene darkens | Cut | train rumble bed, impacts 8.1/8.6 | — |
| S4 Hide it | 9.55–13.8 | "Folder… hand… whole arm." | Three escalating covers: blue REPORT folder (9.95), hand (11.2), arm wrapped around the torso (12.75); mouth goes wobbly | Push 1.15→1.35 | Counter tags FOLDER / HAND / **ARM?!** (active one in orange) | Swish | cloth ×2, squeak | — |
| S5 Meeting | 13.8–18.8 | "…didn't say a word… trapped in his head." | Boss points at an "IDEAS?" board; Zunu hunched, arm still over the stain | Slow push toward the thought | Thought bubble → **lightbulb idea inside a sealed jar**; it lights (17.4), knocks on the glass, goes dark (19.0) | Swish | bulb pop, switch-off | — |
| S6 Night | 18.8–22.35 | "…'Did you see my shirt?'" | Zunu walks into a streetlamp pool to Mira; nervous | Slight push | Speech bubble | Cut | — | — |
| S7 Twist 1 | 22.35–24.75 | "She blinked. 'What shirt?'" | Mira blinks twice (on "blinked"); bubble "What shirt?" at 24.7; Zunu's jaw drops; orange "?" pops | Push in 1.3→1.45 | — | Card-pop | **record scratch 24.75** | "Investigations" fades out |
| S8 Name it | 24.75–30.4 | "Spotlight effect… far more than we really are." | Split card: **HOW IT FEELS** (spotlight + 8 orbiting eyes) vs **REALITY** (one small eye, blinking away) | Static plus slight push | Title type in two weights | Jingle hit | pizzicato 26.0 | "Morning" fades in (warm turn) |
| S9 Twist 2 | 30.4–35.0 | "Look closer… So is everyone." | Close on Mira: teal scarf **slips → ketchup stain** (32.4); pan to a passerby hiding a green stain ("!"); at "everyone", pull back to a **crowd, each person under their own spotlight, each covering a stain** | Zoom 1.35→1.7, pan right, then fast pull back to 0.95 | Personal spotlights | Swish | cloth 32.4, pop 33.9, impact 35.35 | — |
| S10 Payoff | 35.0–41.5 | "We're all too busy… yours." | Spotlights fade one by one; the crowd relaxes and smiles; the sky warms night→sunrise; **Zunu lowers his arm, shows the stain, smiles** | Slow drift | End card "ZunuTales / tiny stories, big truths" at 41.0 | End card → loops to the cup | — | "Morning" resolves, fades |

**Final timings follow the recorded voice.** The per-event cue times inside each row are from the planned cut; exact cue times are in `timeline.json → sfx`. **Pacing check:** no unchanged picture holds longer than ~2.5 s. Every scene starts on a new location, state or prop.

---

## PHASE 7 — Music & sound design

| Element | Choice | Why | License |
|---|---|---|---|
| Music A (0–25.1 s) | *Investigations* — Kevin MacLeod | Sneaky, comic-mystery tension that fits paranoid escalation without darkness | CC BY 4.0 (attribution required) |
| Music B (24.5–41.5 s) | *Morning* — Kevin MacLeod | Warm, hopeful relief for the reveal and the moral; crossfades in on the concept card | CC BY 4.0 (attribution required) |
| SFX | Drip, splat, light switch, swishes, pops, cloth, squeak, train rumble, impacts, pizzicato hit | Each one is tied to an on-screen action (full cue list with reasons in `timeline.json → sfx`) | CC0, except the record scratch: **CC BY 3.0 (attribution required)** |

**Mix spec (in `mix.py`):** music at −14 dB relative under SFX, sidechain-ducked under the voice, VO high-pass at 80 Hz, master `loudnorm` to −14 LUFS / −1.5 dBTP. Final master measured with EBU R128: **−14.7 LUFS integrated, −1.9 dBTP true peak** (two-pass loudnorm + limiter).

Full rights evidence is in `audio/audio-selection.json`, `audio/evidence/` and `audio/licenses/`.

**Required credits (paste into the description):**
```
Music: "Investigations" & "Morning" — Kevin MacLeod (incompetech.com)
Licensed under Creative Commons: By Attribution 4.0 License
http://creativecommons.org/licenses/by/4.0/
Edited/trimmed and synchronized to video.
SFX: "Scratch Speed" — Racche (formerly Raccoonanimator), opengameart.org/content/scratch-speed, CC BY 3.0 (creativecommons.org/licenses/by/3.0/)
Other sound effects: CC0 (Kenney, rubberduck, artisticdude).
Narration voice: Kokoro-82M TTS (Apache-2.0).
```

---

## PHASE 8 — YouTube optimisation

**5 title options (5 different angles):**
1. Everyone Saw His Coffee Stain… Or Did They? *(curiosity question)*
2. Why You Feel Watched (When You're Not) *(the real reason)*
3. Stop Hiding Your "Stain" — Nobody's Looking *(don't-do-this)*
4. The Coffee Stain That Ruined His Whole Day *(story)*
5. The Spotlight Effect, Explained in 40 Seconds *(search-friendly)*

**Recommended:** **"Everyone Saw His Coffee Stain… Or Did They?"** It mirrors the hook, opens a question only the video answers, and is honest, because the twist really is "they didn't".

**Description:**
```
One coffee stain. One terrible day. But did anyone actually notice?

Zunu spends his whole day hiding a stain — and pays for it. This is the spotlight effect: a real, well-studied bias (Gilovich, Medvec & Savitsky, 2000) where we feel far more noticed than we really are.

What's YOUR stain? Tell me below 👇

ZunuTales — tiny stories, big truths. New Zunu tale every week.

#shorts #psychology #spotlighteffect #overthinking #stickman

[music/SFX credits block from Phase 7]
```

**Hashtags:** `#shorts #psychology #spotlighteffect #overthinking #stickman #animation #socialanxiety #mindset`

**Tags:** spotlight effect, spotlight effect psychology, overthinking, social anxiety tips, why do i feel watched, psychology facts, stickman animation, stick figure story, cognitive bias, self confidence, embarrassing moments, psychology shorts, zunutales

**Pinned comment:** *"Be honest: what's the 'stain' you're SURE everyone notices? (Mine: my laugh.) 👇"* This invites genuine self-disclosure replies.

**Thumbnail / cover concept:** `ZunuTales_StainNobodySaw_cover_1080x1920.png`. Zunu sits in a train under a spotlight, with giant eyes on the windows, passengers staring, and the stain as the focal point. **Thumbnail text (3 words): "EVERYONE SAW IT?"**

**Suggested audience:** 16–35, students and young professionals, overthinkers, people interested in psychology and self-improvement. Global English.

**Publishing strategy:**
- Upload as a Short with this cover selected. Publish when your audience is most active (check YouTube Analytics → *When your viewers are on YouTube*); test two time slots over the first 4 episodes.
- Run a **weekly "Zunu's Brain Bugs" series**: the top-5 list above is the next month's slate (#4, #8, #14, #5). Add each to a playlist and link the series in the end card.
- After 48–72 h, check **engaged views vs views** and the retention curve. If many viewers drop before 3 s, strengthen the first frame. If they drop around 14–19 s (the meeting scene), tighten that scene.
- Cross-post the same file to TikTok and Reels. Reply to early comments to seed discussion.
- Keep every episode genuinely new (story, set, twist) and keep the brand look consistent. That is the safeguard against YouTube's "inauthentic/repetitive content" policy.

**No guarantee:** none of this ensures virality. Treat the first 5–10 episodes as experiments and let your retention data decide the next format choices.

---

## PHASE 9 — Quality control (performed on the actual encoded MP4)

| Check | Result | Fixes made |
|---|---|---|
| Opening stops the scroll? | ✅ Physical event in frame 1 (cup tipping), splat at 1.05 s, spotlight slam at 1.15 s | — |
| Curiosity maintained? | ✅ Question at 0 s → escalation every ~1.5 s → answer at 24.7 s → second twist at 34–35 s | Crowd reveal **retimed** to land exactly on "So is EVERYONE" (it appeared one line early) |
| Narration natural? | ✅ Recorded line by line with designed pauses; second voice for Mira | Spoke at 1.1× so the hook fits ~3.3 s |
| Scenes synced to narration? | ✅ Re-timed to the measured VO. Gag beats moved onto their words: FOLDER/HAND/ARM, the bulb lighting on "best idea", blinks on "blinked", the scarf slip on "hiding a stain", the crowd on "everyone", the "How it feels"/"Reality" labels. Captions are timed to the spoken part of each line (they lagged in long lines before this fix) | **"What shirt?" bubble was showing during "She blinked"**: moved to 24.7 s, with the record scratch moved to match |
| Unnecessary scenes? | ✅ None; every scene maps to one narration beat | — |
| Ending satisfying? | ✅ Spoken moral + visual resolution (arm lowers, smile) + end card that loops to the cup | — |
| Visual consistency? | ✅ One rig for all characters; Zunu's curl, scarf and tie locked | — |
| Captions readable / safe zone? | ✅ Captions sit at y≈1450–1550 with a heavy outline; punch words in orange | **Captions moved down** from y≈1330: they had covered the stain, the story's key object |
| Staging errors? | ✅ | Cup **floated over Zunu's head** → now held in his hand; "whole arm" gag read as a black blob → redrawn as a palm plus wrapped arm; missing train strap added; S7 reframed so both characters stay in shot; earlier characters hidden in the crowd shot |
| Technical | ✅ H.264 1080×1920 30 fps, AAC 48 kHz, 41.5 s; stray chapter/data tracks stripped | — |
| Loudness | ✅ −14.7 LUFS / −1.9 dBTP | The first mix peaked at +0.1 dBFS, so I added two-pass loudnorm and a limiter |
| Pending before public release | ⏳ One human watch-through on a phone with sound. I can check frames and measure audio, but I can't hear the mix, so voice tone and music balance need your ears. | — |
