#!/usr/bin/env python3
"""Mix music + SFX (+ optional voiceover) from timeline.json and mux with the picture.

  python3 mix.py build/silent.mp4 out.mp4                 # music + SFX only (draft, no VO)
  python3 mix.py build/silent.mp4 out.mp4 --vo vo.wav     # full mix: VO ducks music, -14 LUFS master
"""
import json, os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
AUD = os.path.join(HERE, "audio", "audio")
DUR = TL["format"]["duration"]

def main():
    video, out = sys.argv[1], sys.argv[2]
    vo = sys.argv[sys.argv.index("--vo") + 1] if "--vo" in sys.argv else None
    inputs, chains, labels = ["-i", video], [], []
    idx = 1
    for m in TL["music"]:
        inputs += ["-i", os.path.join(AUD, m["file"])]
        length = m["to"] - m["from"]
        f = f"[{idx}:a]atrim={m['src_offset']}:{m['src_offset'] + length},asetpts=PTS-STARTPTS,volume={m['vol']}"
        if m.get("fade_in"): f += f",afade=t=in:d={m['fade_in']}"
        if m.get("fade_out"): f += f",afade=t=out:st={length - m['fade_out']}:d={m['fade_out']}"
        f += f",adelay={int(m['from'] * 1000)}:all=1[m{idx}]"
        chains.append(f); labels.append(f"[m{idx}]"); idx += 1
    music_labels = list(labels); labels = []
    for k, x in enumerate(TL["sfx"]):
        inputs += ["-i", os.path.join(AUD, x["file"])]
        f = f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo"
        if x.get("dur"): f += f",aloop=loop=-1:size=2e9,atrim=0:{x['dur']},afade=t=out:st={x['dur'] - 0.8}:d=0.8"
        f += f",volume={x['vol']},adelay={int(x['t'] * 1000)}:all=1[s{k}]"
        chains.append(f); labels.append(f"[s{k}]"); idx += 1
    sfx_labels = labels
    chains.append("".join(music_labels) + f"amix=inputs={len(music_labels)}:normalize=0,aformat=sample_rates=48000:channel_layouts=stereo[music]")
    chains.append("".join(sfx_labels) + f"amix=inputs={len(sfx_labels)}:normalize=0[sfx]")
    if vo:
        inputs += ["-i", vo]
        chains.append(f"[{idx}:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,asplit=2[vo][vokey]")
        chains.append("[music][vokey]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[mduck]")
        chains.append("[vo][mduck][sfx]amix=inputs=3:normalize=0[pre]")
    else:
        chains.append("[music][sfx]amix=inputs=2:normalize=0[pre]")
    # pass 1: measure loudness of the pre-master mix
    meas_chain = chains + [f"[pre]apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[aout]"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *inputs, "-filter_complex", ";".join(meas_chain),
                        "-map", "[aout]", "-f", "null", "-"], capture_output=True, text=True, check=True)
    m = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    # pass 2: linear normalisation with measured values + brickwall limiter at -1.5 dBTP
    chains.append(f"[pre]apad,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
                  f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
                  f"aresample=48000,alimiter=limit=0.75:level=false[aout]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chains),
           "-map", "0:v", "-map", "[aout]", "-dn", "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", out]
    subprocess.run(cmd, check=True)
    print("wrote", out)

if __name__ == "__main__":
    main()
