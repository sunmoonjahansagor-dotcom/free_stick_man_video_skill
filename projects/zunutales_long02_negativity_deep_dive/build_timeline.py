#!/usr/bin/env python3
"""Lay out deep dive #2 (negativity bias): build/vo_kokoro.wav + timeline.json (16:9 long-form)."""
import json, os, re, numpy as np, soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "build", "tts")
S = json.load(open(os.path.join(HERE, "script.json")))
CHAPTERS = {"open": "Intro", "bad": "Bad is stronger than good", "brain": "Inside your head", "world": "How the internet feeds it",
            "twist": "The plot twist", "fix": "How to drop the rock", "end": "The takeaway"}
GAP, CH_GAP, END_SCREEN = 0.5, 2.6, 15.0
sr = 24000
TRACK = {"bgm-decisions.mp3": 88.5, "bgm-heartbreaking.mp3": 96.0, "bgm-investigations.mp3": 93.5, "bgm-carefree.mp3": 205.1}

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

t = 0.4; lines = []; chapters = []; prev_ch = None
for ln in S:
    lid = ln["id"]
    if ln["ch"] != prev_ch:
        if prev_ch is not None: t += CH_GAP
        chapters.append(dict(id=ln["ch"], title=CHAPTERS[ln["ch"]], start=round(max(0, t - (CH_GAP if prev_ch else 0.4)), 2)))
        prev_ch = ln["ch"]
    d = sf.info(os.path.join(T, f"{lid}_t.wav")).duration
    lines.append(dict(id=lid, ch=ln["ch"], text=ln["text"], chunks=chunks(ln["text"]), start=round(t, 2), vo_end=round(t + d, 2)))
    t += d + GAP
DUR = round(t - GAP + 1.2 + END_SCREEN, 2)
for i, l in enumerate(lines):
    nxt = lines[i + 1]["start"] if i + 1 < len(lines) else DUR
    l["end"] = round(min(nxt, l["vo_end"] + 0.45), 2)
    words = [len(c.split()) for c in l["chunks"]]; tot = sum(words); acc = l["start"]; span = l["vo_end"] - l["start"]
    l["chunk_t"] = []
    for w in words: l["chunk_t"].append(round(acc, 2)); acc += span * w / tot
vo = np.zeros(int(DUR * sr), dtype=np.float32)
for l in lines:
    a, _ = sf.read(os.path.join(T, f"{l['id']}_t.wav"), dtype="float32"); i = int(l["start"] * sr); vo[i:i + len(a)] += a
vo /= max(1.0, np.abs(vo).max() / 0.95)
sf.write(os.path.join(HERE, "build", "vo_kokoro.wav"), vo, sr)
L = {l["id"]: l for l in lines}; C = {c["id"]: c["start"] for c in chapters}

def bed(name, a, b, vol):
    """music bed from a to b, looped in pieces shorter than the track, 3 s crossfades"""
    out = []; seg = TRACK[name] - 6; s = a
    while s < b - 0.5:
        e = min(b, s + seg)
        out.append(dict(file=f"music/{name}", **{"from": round(s, 2)}, to=round(e + (0.8 if e >= b else 3.0), 2), src_offset=0.0, vol=vol,
                        fade_in=2.0 if s > 0 else 0.0, fade_out=2.5))
        s = e
    return out
music = (bed("bgm-decisions.mp3", 0.0, C["bad"], 0.10) + bed("bgm-heartbreaking.mp3", C["bad"], C["brain"], 0.09)
         + bed("bgm-investigations.mp3", C["brain"], C["twist"], 0.09) + bed("bgm-decisions.mp3", C["twist"], C["fix"], 0.09)
         + bed("bgm-carefree.mp3", C["fix"], DUR, 0.10))
sfx = [dict(t=round(c["start"] + 0.15, 2), file="artisticdude-swishes/swish-3.wav", vol=0.4, why="chapter card") for c in chapters[1:]]
def at(lid, k, f, vol, why, dt=0.0):
    ct = L[lid]["chunk_t"]; k = k if k >= 0 else len(ct) + k
    return dict(t=round(ct[min(k, len(ct) - 1)] + dt, 2), file=f, vol=vol, why=why)
TICK, POP, ERR, OK, Q = ("kenney-interface/tick_001.ogg", "kenney-interface/select_002.ogg", "kenney-interface/error_004.ogg",
                         "kenney-interface/confirmation_003.ogg", "kenney-interface/question_001.ogg")
THUD, BELL, SNAP = "kenney-impact/impactPlank_medium_000.ogg", "kenney-impact/impactBell_heavy_000.ogg", "kenney-impact/impactGeneric_light_002.ogg"
sfx += [
 *[dict(t=round(0.5 + i * 0.3, 2), file="rubberduck-water-40/bubble_0%d.ogg" % (i % 3 + 1), vol=0.25, why="hearts") for i in range(8)],
 at("O1", 2, THUD, 0.7, "rock drops", 0.35),
 at("O4", 2, POP, 0.45, "title"),
 at("A2", 1, BELL, 0.3, "paper title"),
 at("A3", 1, THUD, 0.45, "scale tips"),
 at("A6", 1, ERR, 0.35, "cockroach"),
 at("A8", 2, SNAP, 0.4, "coin"),
 at("A9", 1, TICK, 0.45, "direction"),
 at("B3", 0, OK, 0.35, "spike"),
 at("B7", 2, ERR, 0.3, "snake"),
 at("C1", 1, "kenney-interface/switch_001.ogg", 0.5, "plug in"),
 at("C3", 1, OK, 0.4, "neg bar"),
 at("C5b", 0, POP, 0.4, "comment box"),
 at("D1", 0, "kenney-jingles/jingles_PIZZI03.ogg", 0.35, "plot twist"),
 at("D3", -1, BELL, 0.3, "2.9013"),
 at("D5", 2, SNAP, 0.5, "UNFOUNDED stamp", 0.2),
 at("D5", -1, SNAP, 0.5, "WITHDRAWN stamp", 0.2),
 at("D9", -1, OK, 0.35, "positivity effect"),
 *[at(l, 0, TICK, 0.5, "checklist") for l in ("E2", "E3", "E4", "E5", "E6", "E7")],
 at("F3", 1, BELL, 0.25, "count them"),
 dict(t=round(L["F4"]["vo_end"] + 0.6, 2), file="kenney-jingles/jingles_PIZZI07.ogg", vol=0.4, why="end screen"),
]
TL = dict(title="ZunuTales Brain Bugs — Negativity Bias (deep dive)", format=dict(width=1920, height=1080, fps=30, duration=DUR),
          lines=lines, chapters=chapters, end_screen=round(DUR - END_SCREEN, 2), sfx=sorted(sfx, key=lambda s: s["t"]), music=music)
json.dump(TL, open(os.path.join(HERE, "timeline.json"), "w"), indent=1)
print("DUR", DUR, "end screen at", TL["end_screen"])
for c in chapters: print(f"{int(c['start']//60)}:{int(c['start']%60):02d}", c["title"])
