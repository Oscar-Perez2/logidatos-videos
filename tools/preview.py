"""Quick look at every model: one frame of the 'walk' and 'side' shots per video. Usage: python3 tools/preview.py [ids...]"""
import sys, os, json, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "render"))
import bpy
from lib import render_setup
from shots import build_shot
ids = sys.argv[1:] or sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "videos/*/spec.json")))
out = os.path.join(ROOT, "out", "preview"); os.makedirs(out, exist_ok=True)
for vid in ids:
    spec = json.load(open(os.path.join(ROOT, "videos", vid, "spec.json"), encoding="utf-8"))
    for shot in ("walk", "side"):
        try:
            N = build_shot(spec, shot, 2.0, seed=1)
            render_setup(1)
            sc = bpy.context.scene
            sc.render.resolution_x, sc.render.resolution_y = 270, 480
            sc.frame_set(N // 2)
            sc.render.filepath = os.path.join(out, f"{vid}_{shot}.jpg")
            bpy.ops.render.render(write_still=True)
        except Exception as e:
            print("FAIL", vid, shot, repr(e), flush=True)
    print("done", vid, flush=True)
