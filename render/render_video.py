"""Renders one LogiDatos video.

Usage: python3 render/render_video.py VIDEO_ID [--test] [--samples N]
Reads videos/VIDEO_ID/{spec.json,vo.mp3,words.json}; writes out/VIDEO_ID.mp4
"""
import sys, os, json, re, math, subprocess, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bpy
from lib import render_setup, FPS
from shots import build_shot

TAIL_PAD = 1.4  # seconds kept after the voice ends


def segment_times(spec, words, vo_dur):
    ws = [w for w in words if not w["text"].startswith("[") and w["text"].strip()]
    counts = [len(s["text"].split()) for s in spec["segments"]]
    starts = []
    if sum(counts) == len(ws):
        i = 0
        for c in counts:
            starts.append(ws[i]["start"]); i += c
    else:  # fall back to character proportions
        chars = [len(s["text"]) for s in spec["segments"]]
        tot = sum(chars); acc = 0
        for c in chars:
            starts.append(vo_dur * acc / tot); acc += c
    starts[0] = 0.0
    total = vo_dur + TAIL_PAD
    bounds = [max(0.0, s - 0.06) if i else 0.0 for i, s in enumerate(starts)] + [total]
    # snap to whole frames
    fr = [round(b * FPS) for b in bounds]
    return [(fr[i] / FPS, fr[i + 1] / FPS) for i in range(len(fr) - 1)], ws, total


def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


ASS_HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Archivo Black,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,2,0,1,9,4,2,40,40,560,1
Style: Pill,Fira Sans Black,46,&H00FFFFFF,&H00FFFFFF,&H40101010,&H00000000,0,0,0,0,100,100,1,0,3,16,0,8,60,60,250,1
Style: DataLbl,Fira Sans Black,34,&H00FFFFFF,&H00FFFFFF,&H30101010,&H00000000,0,0,0,0,100,100,3,0,3,12,0,5,60,60,0,1
Style: DataVal,Archivo Black,88,&H006BE33B,&H006BE33B,&H30101010,&H00000000,0,0,0,0,100,100,1,0,3,18,0,5,60,60,0,1
Style: Red,Fira Sans Black,48,&H00FFFFFF,&H00FFFFFF,&H003C28E6,&H00000000,0,0,0,0,100,100,2,0,3,18,0,2,60,60,230,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def make_ass(spec, segs, ws, total, path):
    ev = []
    for i, w in enumerate(ws):
        s, e = w["start"], w["end"]
        nxt = ws[i + 1]["start"] if i + 1 < len(ws) else e + 0.6
        end = min(nxt, e + 0.45) if nxt - e > 0.45 else nxt
        txt = re.sub(r"[¿?¡!.,:;«»\"]", "", w["text"]).upper()
        if txt:
            ev.append(f"Dialogue: 2,{ts(s)},{ts(end)},Cap,,0,0,0,,{{\\fscx78\\fscy78\\t(0,90,\\fscx100\\fscy100)}}{txt}")
    for (a, b), seg in zip(segs, spec["segments"]):
        lab = seg.get("label")
        if not lab:
            continue
        a0, b0 = a + 0.12, b - 0.05
        if "pill" in lab:
            ev.append(f"Dialogue: 1,{ts(a0)},{ts(b0)},Pill,,0,0,0,,{{\\fad(150,150)\\fscx85\\fscy85\\t(0,120,\\fscx100\\fscy100)}}{lab['pill']}")
        if "data" in lab:
            l, v = lab["data"]
            anim = "{\\fad(150,150)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)"
            ev.append(f"Dialogue: 1,{ts(a0)},{ts(b0)},DataLbl,,0,0,0,,{anim}\\pos(540,396)}}{l}")
            ev.append(f"Dialogue: 1,{ts(a0)},{ts(b0)},DataVal,,0,0,0,,{anim}\\pos(540,480)}}{v}")
    # call to action on the last segment
    a, b = segs[-1]
    follow = next((w["start"] for w in ws if w["text"].lower().startswith("síguenos")), a + 1.0)
    ev.append(f"Dialogue: 1,{ts(follow)},{ts(total)},Red,,0,0,0,,{{\\fad(150,0)\\fscx70\\fscy70\\t(0,150,\\fscx100\\fscy100)}}SÍGUENOS")
    open(path, "w", encoding="utf-8").write(ASS_HEAD + "\n".join(ev) + "\n")


def main():
    vid = sys.argv[1]
    test = "--test" in sys.argv
    samples = int(sys.argv[sys.argv.index("--samples") + 1]) if "--samples" in sys.argv else 3
    vdir = os.path.join(ROOT, "videos", vid)
    spec = json.load(open(os.path.join(vdir, "spec.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(vdir, "words.json"), encoding="utf-8"))
    vo = os.path.join(vdir, "vo.mp3")
    vo_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vo]))
    segs, ws, total = segment_times(spec, words, vo_dur)
    work = os.path.join(ROOT, "out", vid)
    os.makedirs(work, exist_ok=True)
    ass = os.path.join(work, "captions.ass")
    make_ass(spec, segs, ws, total, ass)
    t_all = time.time()
    for i, ((a, b), seg) in enumerate(zip(segs, spec["segments"])):
        T = b - a
        fdir = os.path.join(work, f"s{i:02d}")
        if os.path.exists(os.path.join(fdir, "DONE")) and not test:
            continue
        N = build_shot(spec, seg["shot"], T, seed=hash(vid) % 1000 + i)
        render_setup(samples)
        sc = bpy.context.scene
        os.makedirs(fdir, exist_ok=True)
        if test:
            f = max(1, N // 2)
            sc.frame_set(f)
            sc.render.filepath = os.path.join(work, f"test_{i:02d}_{seg['shot']}.jpg")
            bpy.ops.render.render(write_still=True)
            continue
        sc.render.filepath = os.path.join(fdir, "f_")
        sc.render.use_overwrite = False
        t0 = time.time()
        bpy.ops.render.render(animation=True)
        open(os.path.join(fdir, "DONE"), "w").write(str(N))
        print(f"[{vid}] segment {i} ({seg['shot']}, {N} frames) {time.time() - t0:.0f}s", flush=True)
    if test:
        return
    print(f"[{vid}] all segments rendered in {time.time() - t_all:.0f}s", flush=True)
    assemble(vid, work, len(segs), total, vo, ass)


def assemble(vid, work, n, total, vo, ass):
    inputs, chains = [], ""
    for i in range(n):
        inputs += ["-framerate", str(FPS), "-start_number", "1", "-i", os.path.join(work, f"s{i:02d}", "f_%04d.jpg")]
        chains += f"[{i}:v]"
    music = os.path.join(ROOT, "assets", "music.mp3")
    fonts = os.path.join(ROOT, "assets", "fonts")
    out = os.path.join(ROOT, "out", f"{vid}.mp4")
    tmp = out + ".tmp.mp4"
    fc = (f"{chains}concat=n={n}:v=1:a=0,eq=saturation=1.35:contrast=1.04,scale=1080:1920:flags=lanczos,setsar=1,"
          f"trim=0:{total:.3f},setpts=PTS-STARTPTS,ass={ass}:fontsdir={fonts},format=yuv420p[v];"
          f"[{n}:a]apad,atrim=0:{total:.3f}[vo];"
          f"[{n + 1}:a]atrim=0:{total:.3f},volume=0.16,afade=t=out:st={total - 1.7:.3f}:d=1.7[mu];"
          f"[vo][mu]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-i", vo, "-stream_loop", "-1", "-i", music, "-filter_complex", fc,
           "-map", "[v]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(FPS),
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", tmp]
    subprocess.check_call(cmd)
    os.replace(tmp, out)
    print(f"[{vid}] wrote {out}", flush=True)


if __name__ == "__main__":
    main()
