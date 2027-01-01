#!/usr/bin/env python3
"""Tramos de tiempo de la narración de MedLogicos.

Uso:  python3 -I medlogicos/tiempos_voz.py voz.mp3 ["frase 1" "frase 2" ...]

Detecta las pausas de la voz con ffmpeg (silencedetect) y devuelve los tramos
hablados, ya desplazados 0,3 s (la voz entra a los 0,3 s en la mezcla).
Si se pasan las frases de la narración, intenta emparejar cada tramo con su frase
(juntando tramos cuando hay más pausas que frases). Sirve para escribir el prompt
de video con una escena por frase y los segundos exactos.
"""
import re
import subprocess
import sys

OFFSET = 0.3
FIN_VIDEO = 15.0


def tramos(path, noise="-35dB", dur="0.15"):
    total = float(subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip())
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=noise={noise}:d={dur}", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", out)]
    segs, cur = [], 0.0
    for s, e in zip(starts, ends):
        if s - cur > 0.25:
            segs.append([cur, s])
        cur = e
    if total - cur > 0.25:
        segs.append([cur, total])
    return total, segs


def emparejar(segs, frases):
    # Junta los tramos vecinos más cortos hasta que haya tantos como frases.
    segs = [list(s) for s in segs]
    while len(segs) > len(frases) and len(segs) > 1:
        gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        i = gaps.index(min(gaps))
        segs[i] = [segs[i][0], segs[i + 1][1]]
        del segs[i + 1]
    return segs


def main():
    path, frases = sys.argv[1], sys.argv[2:]
    total, segs = tramos(path)
    print(f"Duración de la voz: {total:.2f} s (termina en el video a los {total + OFFSET:.2f} s)")
    if frases:
        segs = emparejar(segs, frases)
    # Tramos de escena continuos: cada escena empieza donde empieza su frase y dura hasta la siguiente.
    inicios = [0.0] + [round(s[0] + OFFSET, 1) for s in segs[1:]]
    finales = inicios[1:] + [FIN_VIDEO]
    for n, (a, b) in enumerate(zip(inicios, finales)):
        txt = frases[n] if n < len(frases) else ""
        print(f"{a:.1f}-{b:.1f}s: {txt}")


if __name__ == "__main__":
    main()
