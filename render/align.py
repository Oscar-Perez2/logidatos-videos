"""Approximate word timings for a known script: speech/silence detection + syllable-weighted spread.

Usage: python3 render/align.py VIDEO_ID   (reads spec.json + vo.mp3, writes words.json)
"""
import sys, os, json, re, subprocess
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 16000
HOP = 0.01


def load(path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"])
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def speech_mask(x):
    n = int(SR * HOP)
    frames = len(x) // n
    rms = np.sqrt(np.mean(x[: frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    thr = np.percentile(db, 95) - 32
    sp = db > thr
    # close tiny gaps (<80 ms) and drop tiny blips (<50 ms)
    out = sp.copy()
    i = 0
    while i < frames:
        if not out[i]:
            j = i
            while j < frames and not out[j]:
                j += 1
            if i > 0 and j < frames and (j - i) * HOP < 0.08:
                out[i:j] = True
            i = j
        else:
            i += 1
    return out


def syllables(w):
    w = w.lower()
    g = re.findall(r"[aeiouáéíóúü]+", w)
    n = 0
    for grp in g:
        # strong vowel pairs split into two syllables (hiatus), weak+strong stay one
        strong = sum(1 for c in grp if c in "aeoáéíóú")
        n += max(1, strong)
    return max(1, n) + (0.6 if re.search(r"[,.;:?!]$", w) else 0)


def silences(mask, min_len=0.09):
    out, i, n = [], 0, len(mask)
    while i < n:
        if not mask[i]:
            j = i
            while j < n and not mask[j]:
                j += 1
            if i > 0 and j < n and (j - i) * HOP >= min_len:
                out.append((i * HOP, j * HOP))
            i = j
        else:
            i += 1
    return out


def align(text_words, x):
    mask = speech_mask(x)
    idx = np.nonzero(mask)[0]
    if len(idx) == 0:
        raise SystemExit("no speech found")
    t0, t1 = idx[0] * HOP, (idx[-1] + 1) * HOP
    sil = silences(mask)
    w = np.array([syllables(v) for v in text_words], float)
    cw = np.concatenate([[0], np.cumsum(w)])
    breaks = [i + 1 for i, v in enumerate(text_words[:-1]) if re.search(r"[,.;:?!]$", v)]
    speech_total = (t1 - t0) - sum(b - a for a, b in sil)
    # expected time of each break if speech were uniform (ignoring pauses)
    def expected(k):
        return t0 + speech_total * cw[k] / cw[-1]
    # match silences (longest first) to the nearest unmatched punctuation break
    anchors = {}
    for a, b in sorted(sil, key=lambda s: -(s[1] - s[0])):
        best, bd = None, 1e9
        for k in breaks:
            if k in anchors:
                continue
            # keep order: candidate must fit between already matched anchors
            ok = all((k < kk) == (a < aa) for kk, (aa, bb) in anchors.items())
            # pauses push later words later; compare against expected time shifted by earlier pauses
            shift = sum(bb2 - aa2 for aa2, bb2 in sil if bb2 <= a)
            dist = abs(expected(k) + shift - a)
            if ok and dist < bd:
                best, bd = k, dist
        if best is not None and bd < 2.5:
            anchors[best] = (a, b)
    pts = [(0, t0)] + sorted((k, (a, b)) for k, (a, b) in anchors.items()) + [(len(text_words), t1)]
    out = [None] * len(text_words)
    # walk pieces between anchors
    prev_k, prev_t = 0, t0
    for item in pts[1:]:
        k, val = item
        if isinstance(val, tuple):
            end_t, next_t = val
        else:
            end_t, next_t = val, val
        span = max(end_t - prev_t, 0.05)
        tot = cw[k] - cw[prev_k]
        for i in range(prev_k, k):
            a = prev_t + span * (cw[i] - cw[prev_k]) / tot
            b = prev_t + span * (cw[i + 1] - cw[prev_k]) / tot
            out[i] = {"text": text_words[i], "start": round(a, 3), "end": round(b, 3)}
        prev_k, prev_t = k, next_t
    return out


def main(vid):
    vdir = os.path.join(ROOT, "videos", vid)
    spec = json.load(open(os.path.join(vdir, "spec.json"), encoding="utf-8"))
    words = " ".join(s["text"] for s in spec["segments"]).split()
    x = load(os.path.join(vdir, "vo.mp3"))
    res = align(words, x)
    json.dump(res, open(os.path.join(vdir, "words.json"), "w"), ensure_ascii=False)
    return res


if __name__ == "__main__":
    main(sys.argv[1])
