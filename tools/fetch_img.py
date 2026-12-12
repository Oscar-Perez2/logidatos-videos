"""Descarga una imagen generada y la guarda en videos/ID/ml/NOMBRE.

Uso: python3 tools/fetch_img.py ID NOMBRE URL [--cut]
--cut: recorta el fondo (blanco liso) y guarda NOMBRE.png con transparencia.
"""
import sys, os, subprocess, io
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cut_white(im):
    """Fondo blanco liso -> alfa. Inunda desde los bordes para no comerse blancos internos."""
    import cv2
    rgb = np.array(im.convert("RGB"))
    h, w = rgb.shape[:2]
    try:
        from rembg import remove, new_session
        m = np.array(remove(im.convert("RGB"), session=new_session("isnet-anime"), only_mask=True))
    except Exception:
        m = None
    near = (rgb.min(axis=2) > 236).astype(np.uint8)
    ff = np.zeros((h + 2, w + 2), np.uint8)
    bgm = near.copy()
    seeds = [(x, 0) for x in range(0, w, 8)] + [(x, h - 1) for x in range(0, w, 8)] + [(0, y) for y in range(0, h, 8)] + [(w - 1, y) for y in range(0, h, 8)]
    reach = np.zeros((h, w), np.uint8)
    for (x, y) in seeds:
        if near[y, x] and not reach[y, x]:
            ff[:] = 0
            tmp = near.copy()
            cv2.floodFill(tmp, ff, (x, y), 2)
            reach |= (tmp == 2).astype(np.uint8)
    alpha = (1 - reach) * 255
    alpha = cv2.GaussianBlur(alpha.astype(np.uint8), (0, 0), 0.8)
    if m is not None:
        # quitar halos: donde rembg dice fondo con certeza y es casi blanco
        alpha = np.where((m < 30) & (rgb.min(axis=2) > 200), 0, alpha).astype(np.uint8)
    out = np.dstack([rgb, alpha])
    return Image.fromarray(out)


def main():
    vid, name, url = sys.argv[1:4]
    d = os.path.join(ROOT, "videos", vid, "ml") if vid != "_shared" else os.path.join(ROOT, "assets", "ml")
    os.makedirs(d, exist_ok=True)
    data = subprocess.check_output(["curl", "-sSfL", url])
    im = Image.open(io.BytesIO(data))
    if "--cut" in sys.argv:
        out = cut_white(im)
        out.save(os.path.join(d, name + ".png"))
    else:
        im.convert("RGB").save(os.path.join(d, name + ".jpg"), quality=93)
    print("ok", vid, name, im.size)


if __name__ == "__main__":
    main()
