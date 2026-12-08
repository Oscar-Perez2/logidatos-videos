"""Renderiza un video de LogiDatos en 2D (cairo).

Uso: python3 render2d/engine.py VIDEO_ID [--still] [--fps 60]
Lee videos/VIDEO_ID/{spec.json,vo.mp3,words.json,scene2d.py}; escribe out/VIDEO_ID-2d.mp4
scene2d.py define SCENES: lista (una función por segmento) o dict {shot: función}.
Cada función recibe (ctx, t, u, T): t = segundos desde el inicio del video,
u = progreso 0..1 dentro del segmento, T = duración del segmento.
"""
import sys, os, json, re, subprocess, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import cairo  # noqa: E402
from lib2d import W, H  # noqa: E402

TAIL_PAD = 1.4


def segment_times(spec, words, vo_dur, fps):
    ws = [w for w in words if not w["text"].startswith("[") and w["text"].strip()]
    counts = [len(s["text"].split()) for s in spec["segments"]]
    starts = []
    if sum(counts) == len(ws):
        i = 0
        for c in counts:
            starts.append(ws[i]["start"]); i += c
    else:
        chars = [len(s["text"]) for s in spec["segments"]]
        tot = sum(chars); acc = 0
        for c in chars:
            starts.append(vo_dur * acc / tot); acc += c
    starts[0] = 0.0
    total = vo_dur + TAIL_PAD
    bounds = [max(0.0, s - 0.06) if i else 0.0 for i, s in enumerate(starts)] + [total]
    fr = [round(b * fps) for b in bounds]
    return [(fr[i] / fps, fr[i + 1] / fps) for i in range(len(fr) - 1)], ws, total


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
    a, b = segs[-1]
    follow = next((w["start"] for w in ws if w["text"].lower().startswith("síguenos")), a + 1.0)
    ev.append(f"Dialogue: 1,{ts(follow)},{ts(total)},Red,,0,0,0,,{{\\fad(150,0)\\fscx70\\fscy70\\t(0,150,\\fscx100\\fscy100)}}SÍGUENOS")
    open(path, "w", encoding="utf-8").write(ASS_HEAD + "\n".join(ev) + "\n")


def load_scenes(vid):
    p = os.path.join(ROOT, "videos", vid, "scene2d.py")
    spec_ = importlib.util.spec_from_file_location(f"scene2d_{vid.replace('-', '_')}", p)
    mod = importlib.util.module_from_spec(spec_)
    spec_.loader.exec_module(mod)
    return mod.SCENES


def main():
    vid = sys.argv[1]
    fps = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 60
    vdir = os.path.join(ROOT, "videos", vid)
    spec = json.load(open(os.path.join(vdir, "spec.json"), encoding="utf-8"))
    words = json.load(open(os.path.join(vdir, "words.json"), encoding="utf-8"))
    vo = os.path.join(vdir, "vo.mp3")
    vo_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vo]))
    segs, ws, total = segment_times(spec, words, vo_dur, fps)
    work = os.path.join(ROOT, "out", vid + "-2d")
    os.makedirs(work, exist_ok=True)
    ass = os.path.join(work, "captions.ass")
    make_ass(spec, segs, ws, total, ass)
    SC = load_scenes(vid)
    funcs = [SC[i] if isinstance(SC, (list, tuple)) else SC[seg["shot"]] for i, seg in enumerate(spec["segments"])]
    assert len(funcs) == len(segs)

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)

    def draw(t):
        idx = len(segs) - 1
        for i, (a, b) in enumerate(segs):
            if a <= t < b:
                idx = i; break
        a, b = segs[idx]
        ctx.save()
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        funcs[idx](ctx, t, min(1.0, (t - a) / (b - a)), b - a)
        ctx.restore()

    if "--check" in sys.argv:
        n = int(round(total * fps))
        for f in range(n):
            draw(f / fps)
        print(f"[{vid}] ok {n} frames")
        return

    if "--still" in sys.argv:
        for i, (a, b) in enumerate(segs):
            for frac in (0.25, 0.75):
                draw(a + (b - a) * frac)
                surf.write_to_png(os.path.join(work, f"still_{i}_{int(frac * 100)}.png"))
        print(work)
        return

    music = os.path.join(ROOT, "assets", "music.mp3")
    fonts = os.path.join(ROOT, "assets", "fonts")
    out = os.path.join(ROOT, "out", f"{vid}-2d.mp4")
    tmp = out + ".tmp.mp4"
    fc = (f"[0:v]format=yuv420p,ass={ass}:fontsdir={fonts},format=yuv420p[v];"
          f"[1:a]apad,atrim=0:{total:.3f}[vo];"
          f"[2:a]atrim=0:{total:.3f},volume=0.16,afade=t=out:st={total - 1.7:.3f}:d=1.7[mu];"
          f"[vo][mu]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
           "-i", vo, "-stream_loop", "-1", "-i", music, "-filter_complex", fc, "-map", "[v]", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", str(fps), "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-t", f"{total:.3f}", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(total * fps))
    for f in range(n):
        draw(f / fps)
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
        if f % 600 == 0:
            print(f"[{vid}] frame {f}/{n}", flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, out)
    print(f"[{vid}] wrote {out}", flush=True)


if __name__ == "__main__":
    main()
