# Cómo se produce y publica cada Reel de MedLogicos

Desde el 1-dic-2026 **MedLogicos** vuelve: anatomía y medicina en animación 3D hiperrealista, en español.
Este documento es la fuente de verdad del proceso de MedLogicos y manda sobre cualquier nota antigua que diga que la marca está cerrada.
(LogiDatos queda en pausa; su proceso está en `PIPELINE.md` y no se mezcla con este.)

## Resumen
- **Frecuencia:** 1 video al día, **de lunes a viernes**, publicado a las **19:00 (America/Santo_Domingo)**. Sábado y domingo no se publica.
- **Vigencia:** hasta el 31-dic-2026.
- **Redes:** Facebook (Reel), Instagram (Reel) y TikTok. **Nunca YouTube.**
- **Video:** generado COMPLETO en ElevenLabs (generador de video), modelo **Gemini Omni Flash 1.2** (`gemini-omni-1.2-flash`), **9:16, 720p, 15 s**, voz en off incluida en el propio video (la genera el modelo). Nada de edición en código, ni música aparte, ni subtítulos añadidos.
- **Créditos:** cada video cuesta ~6 300 créditos de ElevenLabs. El plan Creator trae 122 610 créditos al mes (se recargan alrededor del día 1). Alcanza para ~19 videos al mes.
- **Registro de temas:** `medlogicos_temas.md` (no repetir nunca un tema).

## 1. Tema
- Un fenómeno del cuerpo humano o una enfermedad común contado como "lo que pasa DENTRO de tu cuerpo": asma, infarto, ACV, cálculos renales, migraña, reflujo, alergia, fiebre, caries, hipo, calambre, cortarse, quemadura solar, hígado graso, diabetes, insolación, resaca, etc.
- Debe poder mostrarse en UN plano continuo dentro del cuerpo (macro/endoscópico), con un cambio dramático y visual (se cierra, se inflama, se rompe, se llena, se bloquea, se defiende).
- No repetir un tema de `medlogicos_temas.md` (ni el mismo fenómeno con otra cámara).
- Alternar sistemas del cuerpo: no usar el mismo sistema (respiratorio, cardiovascular, digestivo, nervioso, musculoesquelético, piel, inmune, urinario, endocrino) dos días seguidos.
- Verificar los datos con búsqueda web en fuentes médicas confiables (MedlinePlus, Mayo Clinic, Cleveland Clinic, NHS, OMS, CDC, revistas). Nada alarmista ni falso, nada que reemplace consejo médico, nada de dosis ni tratamientos.

## 2. Prompt de video (formato fijo, en inglés, voz en español)
Usa exactamente esta estructura (ejemplo real: asma):

```
Vertical 9:16 format, 1080x1920 resolution, hyperrealistic 3D medical documentary animation, 15 seconds continuous single-shot duration. Extreme macro shot inside a solid, living human bronchus airway tunnel against a dark clinical background, showing wet pink inner mucosa surrounded by rings of smooth muscle.

[0-7s] Suddenly, the outer smooth muscle bands violently spasm and constrict inward (bronchospasm), aggressively strangling and narrowing the once-open airway tunnel while the inner lining rapidly swells and turns an angry, throbbing crimson red. Realistic Spanish male documentary voiceover says clearly: "¿Sabías que en un ataque de asma tus propios pulmones te cierran el paso del aire? Los músculos alrededor de tus bronquios se contraen violentamente, estrangulando el conducto mientras sus paredes se inflaman."

[7-15s] As the constricted airway collapses into a tiny, tight slit, thick, sticky, opaque yellowish-white mucus rapidly oozes and floods from the inflamed walls, clogging the remaining gap. Pressurized air bubbles struggle violently to squeeze through the blocked, spasming tunnel. The Spanish male documentary voiceover continues: "Al mismo tiempo, un moco espeso inunda el diminuto espacio que queda, atrapando el aire y dejándote literalmente ahogado por dentro."

High-contrast cinematic rim lighting, wet specular highlights, solid non-transparent 3D anatomy, subtle sound design of tense muscular tightening, faint wheezing airflow, and wet bubbling, no text, no subtitles, no labels, no watermarks.
```

Reglas del prompt:
- Párrafo 1: formato + escena inicial (dónde está la cámara, qué tejido se ve, fondo oscuro clínico).
- `[0-7s]`: el primer cambio dramático + voz en off 1 (empieza con gancho: "¿Sabías que…?" o un dato directo).
- `[7-15s]`: la consecuencia más fuerte + voz en off 2 (remate impactante).
- Párrafo final: iluminación, anatomía sólida no transparente, diseño sonoro del fenómeno, y SIEMPRE "no text, no subtitles, no labels, no watermarks".
- Voz: "Realistic Spanish male documentary voiceover", español latino neutro. Total de voz en off: 40–55 palabras (debe caber en 15 s).
- Aunque el prompt diga 1080x1920, el nodo se configura en 720p (ver paso 3) para ahorrar créditos.

## 3. Generación en ElevenLabs (conector)
1. `account_get_usage`: créditos disponibles = character_limit − character_count. Si quedan menos de ~6 500, NO generes: avisa al usuario (PushNotification) que faltan créditos y termina.
2. `creative_generate_video` con `model_id = gemini-omni-1.2-flash`, el prompt y `estimate_only = true` (crea el flow y el nodo sin cobrar).
3. `creative_update_node` en ese flow/nodo con `model_parameters = {"aspect_ratio": "9:16", "resolution": "720p", "duration_secs": 15}` y `label = "MedLogicos – <tema> – <fecha>"`.
4. `creative_run_flow_nodes` con `estimate_only = true` → debe dar ~6 300 créditos. Si da mucho más (p. ej. > 8 000), revisa los parámetros antes de seguir.
5. `creative_run_flow_nodes` (sin estimate) UNA sola vez. Nunca repitas la llamada para "reintentar": cobra otra vez.
6. Espera con `creative_get_flow_run_status` (cada `poll_after_seconds`) hasta `all_completed` o `has_failures`. Si falla, no publiques y avisa al usuario.
7. Descarga el mp4 (`content_url`) y verifica con `ffprobe`: vertical (alto > ancho), 14–16 s, con pista de audio. Extrae 3–4 cuadros y míralos: que no haya texto, marcas de agua ni anatomía absurda. Si sale mal, no publiques y avisa (no regeneres sin permiso).

## 4. Publicación
- Rama `videos`: copia el mp4 a `medlogicos/videos/MedLogicos_AAAA-MM-DD_tema.mp4`, agrega la línea al final de `medlogicos_temas.md` (fecha · sistema · tema · archivo), commit y push.
- Enlace público: `https://raw.githubusercontent.com/Oscar-Perez2/logidatos-videos/videos/medlogicos/videos/<archivo>.mp4`
- Metricool `createScheduledPost` en UNA sola llamada: `blogId 8288543`, `autoPublish true`, `media` = enlace anterior, fecha de hoy 19:00 America/Santo_Domingo (si getScheduledPosts muestra algo a esa hora, usa la siguiente hora libre).
  - `providers` = facebook, instagram, tiktok (NUNCA youtube).
  - `facebookData` = {type "REEL", title = gancho corto con 1–2 emojis}
  - `instagramData` = {type "REEL", showReelOnFeed true, isAiGenerated true}
  - `tiktokData` = {privacyOption "PUBLIC_TO_EVERYONE", title = el mismo título, isAigc true}
  - `text` = caption con este estilo (ejemplo real):

```
Respirar parece algo automático... hasta que tus propias vías aéreas se cierran por completo. 🫁⚠️ Durante una crisis asmática, los bronquios se contraen, se inflaman y se llenan de moco espeso al mismo tiempo, convirtiendo cada respiro en una lucha desesperada por oxígeno. ¿Sufres de asma o conoces a alguien que siempre deba llevar su inhalador a mano?

#anatomiahumana #asma #saludrespiratoria #cuerpohumano #medicina
```
  Estructura: frase gancho que contradice lo cotidiano + 2 emojis · explicación de lo que pasa dentro (1–2 frases) · pregunta personal para comentarios · línea en blanco · 5 hashtags (#anatomiahumana + 2–3 del tema + #cuerpohumano o #medicina).
- El contenido es animación generada con IA: se declara como tal en Instagram y TikTok (isAiGenerated / isAigc = true).

## 5. Aviso al usuario
Al terminar, PushNotification con: tema, sistema del cuerpo, hora de publicación, redes y el `plannerUrl` de Metricool, más los créditos de ElevenLabs que quedan. Si algo falla (créditos, ElevenLabs, GitHub, Metricool o una red), no publiques nada a medias y explica qué falló y qué debe hacer el usuario.
