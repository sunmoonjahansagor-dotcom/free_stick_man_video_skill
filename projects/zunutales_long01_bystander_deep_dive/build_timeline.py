#!/usr/bin/env python3
"""Lay out the deep-dive narration: build/vo_kokoro.wav + timeline.json (16:9 long-form)."""
import json, os, re, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "build", "tts")
S = json.load(open(os.path.join(HERE, "script.json")))
CHAPTERS = {"open": "Intro", "legend": "The legend of the 38 witnesses", "lab": "The experiments", "why": "Why crowds freeze",
            "twist": "The plot twist", "fix": "How to break the freeze", "end": "The takeaway"}
GAP, CH_GAP, END_SCREEN = 0.5, 2.6, 15.0
sr = 24000

def chunks(text):
    parts = [p.strip() for p in re.split(r"(?<=[.,?!])\s+", text) if p.strip()]
    out = []
    for p in parts:
        w = p.split()
        while len(w) > 7:
            k = 5 if len(w) != 8 else 4
            out.append(" ".join(w[:k])); w = w[k:]
        out.append(" ".join(w))
    return out

t = 0.4; lines = []; chapters = []; place = []; prev_ch = None
for ln in S:
    lid = ln["id"]
    if lid in ("O3b", "O3c"): continue
    if ln["ch"] != prev_ch:
        if prev_ch is not None: t += CH_GAP
        chapters.append(dict(id=ln["ch"], title=CHAPTERS[ln["ch"]], start=round(max(0, t - (CH_GAP if prev_ch else 0.4)), 2)))
        prev_ch = ln["ch"]
    a, r = sf.read(os.path.join(T, f"{lid}_t.wav"), dtype="float32")
    st = t; d = len(a) / sr
    place.append((lid, st, 1.0))
    if lid == "O3":
        place += [("O3b", st + 0.22, 0.5), ("O3c", st + 0.4, 0.45)]
        d = max(d, 0.4 + 1.33)
        place[-3] = ("O3", st, 0.55)
    lines.append(dict(id=lid, ch=ln["ch"], text=ln["text"], chunks=chunks(ln["text"]), start=round(st, 2), vo_end=round(st + d, 2)))
    t = st + d + GAP
DUR = round(t - GAP + 1.2 + END_SCREEN, 2)
for i, l in enumerate(lines):
    nxt = lines[i + 1]["start"] if i + 1 < len(lines) else DUR
    l["end"] = round(min(nxt, l["vo_end"] + 0.45), 2)
    words = [len(c.split()) for c in l["chunks"]]; tot = sum(words); acc = l["start"]; span = l["vo_end"] - l["start"]
    l["chunk_t"] = []
    for w in words: l["chunk_t"].append(round(acc, 2)); acc += span * w / tot
vo = np.zeros(int(DUR * sr), dtype=np.float32)
for lid, st, g in place:
    a, _ = sf.read(os.path.join(T, f"{lid}_t.wav"), dtype="float32"); i = int(st * sr); vo[i:i + len(a)] += a * g
vo /= max(1.0, np.abs(vo).max() / 0.95)
sf.write(os.path.join(HERE, "build", "vo_kokoro.wav"), vo, sr)
L = {l["id"]: l for l in lines}; C = {c["id"]: c["start"] for c in chapters}
def cs(ch): return C[ch]
music = [
 dict(file="music/bgm-decisions.mp3", **{"from": 0.0}, to=cs("legend") + 0.8, src_offset=0.0, vol=0.10, fade_out=2.0),
 dict(file="music/bgm-heartbreaking.mp3", **{"from": cs("legend")}, to=cs("lab") + 0.8, src_offset=0.0, vol=0.09, fade_in=2.0, fade_out=2.0),
 dict(file="music/bgm-investigations.mp3", **{"from": cs("lab")}, to=cs("lab") + 92.0, src_offset=0.0, vol=0.09, fade_in=1.5, fade_out=2.5),
 dict(file="music/bgm-investigations.mp3", **{"from": cs("lab") + 90.0}, to=cs("twist") + 0.8, src_offset=0.0, vol=0.09, fade_in=2.5, fade_out=2.0),
 dict(file="music/bgm-carefree.mp3", **{"from": cs("twist")}, to=DUR, src_offset=0.0, vol=0.10, fade_in=2.0, fade_out=3.0),
]
assert all(m["to"] - m["from"] <= 205 for m in music)
sfx = [dict(t=round(c["start"] + 0.15, 2), file="artisticdude-swishes/swish-3.wav", vol=0.4, why="chapter card") for c in chapters[1:]]
def at(lid, k, f, vol, why, dt=0.0): return dict(t=round(L[lid]["chunk_t"][k] + dt, 2), file=f, vol=vol, why=why)
sfx += [
 dict(t=0.9, file="kenney-impact/impactPlank_medium_000.ogg", vol=0.7, why="man falls"),
 at("O4", 0, "kenney-interface/select_002.ogg", 0.45, "title"),
 at("A2", 2, "kenney-impact/impactBell_heavy_000.ogg", 0.25, "38 headline"),
 at("A4", 0, "kenney-interface/error_004.ogg", 0.35, "exaggerated"),
 at("A5", 1, "kenney-impact/impactGeneric_light_002.ogg", 0.5, "FLAWED stamp", 0.3),
 at("B2", 0, "kenney-interface/question_001.ogg", 0.4, "seizure voice"),
 at("B3", 2, "kenney-interface/confirmation_003.ogg", 0.4, "85% bar"),
 at("B4", 2, "kenney-interface/error_004.ogg", 0.35, "31% bar"),
 at("B6", 2, "kenney-interface/confirmation_003.ogg", 0.4, "3 in 4"),
 at("B7", 3, "kenney-interface/error_004.ogg", 0.35, "1 in 10"),
 at("C2", 1, "rubberduck-water-40/bubble_01.ogg", 0.45, "force 1"),
 at("C3", 1, "rubberduck-water-40/bubble_02.ogg", 0.45, "force 2"),
 at("C5", 1, "rubberduck-water-40/bubble_03.ogg", 0.45, "force 3"),
 *[at("C6", k, "kenney-interface/tick_001.ogg", 0.5, f"step {k}") for k in range(1, 6)],
 at("C7", 0, "kenney-interface/error_004.ogg", 0.35, "trip"),
 at("D2", 2, "kenney-interface/select_002.ogg", 0.4, "meta-analysis"),
 *[dict(t=round(L["D4"]["start"] + 0.2 + i * 0.18, 2), file="kenney-interface/select_002.ogg", vol=0.35, why="cctv green") for i in range(9)],
 at("D4", 1, "kenney-interface/confirmation_003.ogg", 0.45, "9 in 10"),
 at("D5", 4, "kenney-jingles/jingles_PIZZI03.ogg", 0.35, "only takes one"),
 at("D6", 2, "kenney-impact/impactGeneric_light_002.ogg", 0.5, "ice cracks"),
 *[at(l, 0, "kenney-interface/tick_001.ogg", 0.5, "checklist") for l in ("E2", "E3", "E4", "E5")],
 at("E3", 2, "owlish-home-202/Phone/Phone2.wav", 0.4, "calling"),
 at("E4", 4, "artisticdude-swishes/swish-7.wav", 0.35, "point"),
 at("F2", 0, "kenney-impact/impactBell_heavy_000.ogg", 0.3, "be the one"),
 dict(t=round(L["F3"]["vo_end"] + 0.6, 2), file="kenney-jingles/jingles_PIZZI07.ogg", vol=0.4, why="end screen"),
]
TL = dict(title="ZunuTales Brain Bugs — The Bystander Effect (deep dive)", format=dict(width=1920, height=1080, fps=30, duration=DUR),
          lines=lines, chapters=chapters, end_screen=round(DUR - END_SCREEN, 2), sfx=sfx, music=music)
json.dump(TL, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
print("DUR", DUR, "end screen at", TL["end_screen"])
for c in chapters: print(f"{int(c['start']//60)}:{int(c['start']%60):02d}", c["title"])
