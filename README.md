# logidatos-videos

Videos cortos de LogiDatos (curiosidades de animales) animados en 3D con Blender y renderizados en GitHub Actions a 1080x1920, 60 fps.

- `videos/<id>/spec.json`: guion por segmentos, plano de cámara, etiquetas y parámetros del animal.
- `videos/<id>/vo.mp3` y `words.json`: voz y tiempos por palabra.
- `videos/queue.json`: lista de videos a renderizar. Al hacer push, el workflow renderiza los que no estén todavía en el release `videos`.
- `render/`: generador del animal (`creature.py`), escenarios (`envs.py`), planos (`shots.py`) y montaje (`render_video.py`).

Render local de prueba (un cuadro por segmento): `python3 render/render_video.py <id> --test`
