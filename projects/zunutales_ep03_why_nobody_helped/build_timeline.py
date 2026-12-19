#!/usr/bin/env python3
"""Lay out the Ep.3 narration clips, write build/vo_kokoro.wav and timeline.json."""
import json, os, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "build", "tts")
# (clip id, start, caption line id, gain)
PLACE = [("L1", 0.05, "L1", 1), ("L2", 3.5, "L2", 1),
         ("L3", 6.8, "L3", 0.55), ("L3b", 7.02, "L3", 0.5), ("L3c", 7.2, "L3", 0.45),
         ("L4", 9.0, "L4", 1), ("L5", 17.85, "L5", 1), ("L6", 21.8, "L6", 1), ("L7", 28.4, "L7", 1),
         ("L8", 36.1, "L8", 1), ("L9a", 39.8, "L9a", 1), ("L9b", 41.15, "L9b", 1.1),
         ("L10", 43.65, "L10", 1), ("L11", 47.35, "L11", 1)]
DUR = 56.0
TEXT = {l["id"]: l["text"] for l in json.load(open(os.path.join(HERE, "script.json")))}
CHUNKS = {
 "L1": ["A man COLLAPSES", "on a busy street.", "TWENTY people", "see it."],
 "L2": ["And every single one", "thinks the EXACT same thing..."],
 "L3": ["\"Someone ELSE will call.\""],
 "L4": ["Psychologists call it", "the BYSTANDER EFFECT.", "In classic experiments,", "people who were ALONE", "helped far more often", "than people in a GROUP."],
 "L5": ["The more EYES there are,", "the less each one", "feels it's THEIR job."],
 "L6": ["Zunu feels it too.", "His hand reaches", "for his PHONE...", "then STOPS.", "\"Surely someone", "already called.\""],
 "L7": ["But here's the HOPEFUL part.", "When researchers studied", "real street cameras,", "someone stepped in", "about 9 OUT OF 10 times."],
 "L8": ["So the trick is", "breaking the FREEZE.", "Don't shout", "\"Somebody call!\""],
 "L9a": ["Point at ONE person."],
 "L9b": ["\"YOU... in the red hat.", "Call an AMBULANCE, now.\""],
 "L10": ["Red Hat DIALS.", "Two more RUN over.", "Someone KNEELS down."],
 "L11": ["One pointed finger", "turned 20 strangers", "into a TEAM.", "Next time,", "be the one who POINTS."]}
sr = 24000; vo = np.zeros(int(DUR * sr) + sr, dtype=np.float32); spans = {}
for cid, st, lid, g in PLACE:
    a, r = sf.read(os.path.join(T, f"{cid}_t.wav"), dtype="float32"); assert r == sr
    i = int(st * sr); vo[i:i + len(a)] += a * g
    s0, s1 = spans.get(lid, (st, 0)); spans[lid] = (min(s0, st), max(s1, st + len(a) / sr))
vo = vo[:int(DUR * sr)]; vo /= max(1.0, np.abs(vo).max() / 0.95)
sf.write(os.path.join(HERE, "build", "vo_kokoro.wav"), vo, sr)
ids = [p[2] for p in PLACE]; ids = sorted(set(ids), key=ids.index)
lines = []
for k, lid in enumerate(ids):
    st, ve = spans[lid]; nxt = spans[ids[k + 1]][0] if k + 1 < len(ids) else DUR
    txt = TEXT["L3"] if lid == "L3" else TEXT[lid]
    lines.append(dict(id=lid, text=txt, chunks=CHUNKS[lid], start=round(st, 2), vo_end=round(ve, 2), end=round(min(nxt, ve + 0.6) if lid != "L11" else ve + 0.3, 2)))
sc = [("S1", 0), ("S2", "L2"), ("S3", "L3"), ("S4", "L4"), ("S5", "L5"), ("S6", "L6"), ("S7", "L7"), ("S8", "L8"), ("S9", "L9a"), ("S10", "L10"), ("S11", "L11")]
starts = [0 if s == 0 else round(spans[s][0] - 0.1, 2) for _, s in sc]
scenes = [dict(id=n, start=starts[i], end=starts[i + 1] if i + 1 < len(sc) else DUR) for i, (n, _) in enumerate(sc)]
S = {s["id"]: s["start"] for s in scenes}
def at(scene, t, f, vol, why, **kw): return dict(t=round(S[scene] + t, 2), file=f, vol=vol, why=why, **kw)
sfx = [
 at("S1", 0.0, "starninjas-crowd/crowd_shouting_0.ogg", 0.05, "street ambience bed", dur=3.4),
 at("S1", 0.55, "kenney-impact/impactPlank_medium_000.ogg", 0.8, "man hits the ground"),
 at("S1", 1.95, "artisticdude-swishes/swish-7.wav", 0.35, "crowd turns"),
 at("S2", 0.6, "rubberduck-water-40/bubble_01.ogg", 0.45, "thought bubble"),
 at("S2", 1.1, "rubberduck-water-40/bubble_02.ogg", 0.45, "thought bubble"),
 at("S2", 1.55, "rubberduck-water-40/bubble_03.ogg", 0.45, "thought bubble"),
 at("S2", 1.95, "rubberduck-water-40/bubble_01.ogg", 0.45, "thought bubble"),
 at("S4", 0.1, "artisticdude-swishes/swish-3.wav", 0.4, "title card"),
 at("S4", 3.4, "kenney-interface/select_002.ogg", 0.5, "ALONE panel"),
 at("S4", 5.1, "kenney-interface/confirmation_003.ogg", 0.45, "lone helper runs in"),
 at("S4", 6.9, "kenney-interface/question_001.ogg", 0.5, "GROUP panel freezes"),
 at("S5", 0.2, "kenney-interface/tick_001.ogg", 0.5, "eyes multiply", ),
 at("S5", 1.6, "kenney-impact/impactGeneric_light_002.ogg", 0.5, "job circle shatters"),
 at("S6", 1.6, "owlish-home-202/Phone/Phone1.wav", 0.5, "hand to phone"),
 at("S6", 3.3, "kenney-interface/error_004.ogg", 0.4, "hand stops"),
 at("S7", 0.1, "artisticdude-swishes/swish-3.wav", 0.4, "to CCTV wall"),
 *[at("S7", 4.7 + i * 0.22, "kenney-interface/select_002.ogg", 0.4, f"screen {i+1} helped") for i in range(9)],
 at("S7", 6.8, "kenney-interface/confirmation_003.ogg", 0.5, "9 of 10"),
 at("S8", 1.9, "starninjas-crowd/crowd_shouting_0.ogg", 0.12, "SOMEBODY CALL!", dur=1.6),
 at("S8", 3.0, "kenney-interface/error_004.ogg", 0.5, "big X"),
 at("S9", 0.35, "artisticdude-swishes/swish-7.wav", 0.4, "finger points"),
 at("S9", 1.4, "kenney-impact/impactBell_heavy_000.ogg", 0.35, "spotlight on red hat"),
 at("S10", 0.1, "owlish-home-202/Phone/Phone2.wav", 0.55, "red hat dials"),
 at("S10", 1.15, "kenney-impact/footstep_concrete_000.ogg", 0.6, "running"),
 at("S10", 1.35, "kenney-impact/footstep_concrete_001.ogg", 0.6, "running"),
 at("S10", 1.55, "kenney-impact/footstep_concrete_000.ogg", 0.6, "running"),
 at("S10", 2.35, "kenney-jingles/jingles_PIZZI03.ogg", 0.4, "kneels"),
 at("S11", 6.0, "kenney-jingles/jingles_PIZZI07.ogg", 0.45, "end card"),
]
split = S["S7"]
music = [dict(file="music/bgm-decisions.mp3", **{"from": 0.0}, to=round(split + 0.4, 2), src_offset=0.0, vol=0.16, fade_out=1.0),
         dict(file="music/bgm-carefree.mp3", **{"from": round(split - 0.2, 2)}, to=DUR, src_offset=0.0, vol=0.17, fade_in=1.2, fade_out=2.0)]
TL = dict(title="ZunuTales Ep.3 - Why Nobody Helped", format=dict(width=1080, height=1920, fps=30, duration=DUR),
          timing_note="Generated by build_timeline.py from the recorded Kokoro clips.", lines=lines, scenes=scenes, sfx=sfx, music=music)
json.dump(TL, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
for l in lines: print(l["id"], l["start"], l["vo_end"], l["end"])
print(scenes)
