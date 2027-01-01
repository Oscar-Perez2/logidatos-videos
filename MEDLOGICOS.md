# Cómo se produce y publica cada Reel de MedLogicos

Versión del 1-ene-2027 (NUEVO FORMATO pedido por el usuario: 15 s, plano único continuo, fondo oscuro de estudio clínico; el video sale SIN voz y la narración se genera APARTE con una voz de ElevenLabs y se mezcla con ffmpeg; ver secciones 2–4). Este documento es la fuente de verdad del proceso de MedLogicos y reemplaza cualquier versión o nota anterior, incluido el estilo de fondo azul claro del 14-dic-2026.
(LogiDatos tiene su propio proceso en `PIPELINE.md` y no se mezcla con este.)

## Resumen
- **Frecuencia:** 2 videos al día, **de lunes a viernes**: uno a las **14:00** y otro a las **20:00** (America/Santo_Domingo). Sábado y domingo no se publica.
- **Redes (Metricool, marca MedLogicos, blogId 8288543):** Facebook (Reel), Instagram (Reel), TikTok y YouTube (Short, canal @MedLogicos, UCesEFKWAp_bhHf0ioJGakXA).
- **Video:** imagen generada en ElevenLabs con **Gemini Omni Flash 1.2** (`gemini-omni-1.2-flash`), **9:16, 360p, 15 s**, un solo plano continuo, **sin voz** (solo diseño sonoro ambiental del propio modelo). **Narración aparte** en ElevenLabs con texto a voz (`eleven_v4`, voz **"Fernando Martínez - Rapid, Persuasive"**, `voice_id = dlGxemPxFMTY7iXagmOj`, la misma del video de referencia de la uña encarnada; NUNCA la voz clonada "Em"), siempre la misma voz. Después se mezcla la voz con el video y se **escala a 720×1280** con ffmpeg (sección 4). Nada de música aparte ni subtítulos.
- **Prompt:** SIEMPRE con la plantilla de la sección 2 (basada en los dos prompts de ejemplo que dio el usuario el 1-ene-2027). `medlogicos/PROMPT_VIRAL.md` sigue valiendo para la temática y la precisión científica, pero donde choque con este documento (duración, cortes de plano, narración, fondo) manda este documento.
- **Créditos:** cada Reel cuesta ~2 350 créditos de ElevenLabs (video de 15 s en 360p ~2 151 + narración ~200). 2 videos diarios ≈ 103 000 al mes; el usuario eligió 15 s y 2 al día el 1-ene-2027. Los créditos (~121 000) se recargan alrededor del día 1 de cada mes.
- **Registro de temas:** `medlogicos_temas.md` (no repetir nunca un tema).

## 1. Temas (dos por día)
- Un fenómeno del cuerpo humano, enfermedad o lesión común contado como "lo que pasa DENTRO de tu cuerpo", con un cambio visual dramático y progresivo que se vea en un solo plano (se desgasta, se rompe, se inflama, se tapa, se sale, se llena, se contrae, se deforma).
- No repetir nada de `medlogicos_temas.md` (ni el mismo fenómeno con otra cámara). Hay una lista de ideas pendientes al final de ese archivo: úsalas primero, en el orden que convenga.
- Los dos videos del día deben ser de **sistemas del cuerpo distintos**, y el primero distinto al último video publicado.
- Verificar los datos con búsqueda web en fuentes médicas confiables (MedlinePlus, Mayo Clinic, Cleveland Clinic, NHS, OMS, CDC, revistas). Nada inventado, alarmista o falso; nada de dosis ni tratamientos.

## 2. Prompt de video (formato nuevo, 1-ene-2027)

### Estilo obligatorio
- **15 segundos, UN SOLO PLANO CONTINUO** (single shot): nada de cortes; la cámara puede moverse suave (seguir un flujo, inclinarse, acercarse) pero sin cortar.
- **Macro extremo en corte frontal (cross-section)** de un modelo 3D del cuerpo humano **sólido y vivo**, sobre **fondo oscuro de estudio clínico**.
- La primera parte muestra la estructura sana y clara (nombrando cada estructura y su material: hueso, cartílago, músculo, órgano…); luego ocurre UNA acción principal, progresiva y muy visible, que termina en el estado final del fenómeno al cierre del plano.
- Luz de estudio de alto contraste con contraluz (rim light), brillos especulares húmedos, render científico limpio, anatomía sólida NO transparente.
- **Sin voz en el video:** el prompt de video termina igual que los ejemplos del usuario ("…subtle ambient sound design of …, no voiceover, no speech, no text, no subtitles, no labels, no watermarks."). La narración se genera APARTE (sección 3) con la voz de Fernando Martínez y se mezcla encima (sección 4). Estilo de la narración: como el video de referencia de la uña encarnada (pedido del usuario el 1-ene-2027): enérgica y expresiva, español latinoamericano neutro, tono de explicador viral, hablando de TÚ.
- Sin texto, subtítulos, etiquetas ni marcas de agua.

### Narración (estilo de la referencia)
Transcripción del video de referencia (uña encarnada, ~20 s):
> "¡Esta pequeña esquina de tu uña puede convertirse en una pesadilla! Cuando cortas demasiado los bordes, la uña puede crecer y clavarse en tu propia piel. Tu cuerpo reacciona con inflamación, enrojecimiento y dolor. Y si las bacterias entran en la herida, puede aparecer una infección. ¿Alguna vez te ha pasado?"

Reglas de la narración (videos de 15 s):
- Entre **30 y 38 palabras** en total (cuéntalas). La voz de Fernando habla ~2,7 palabras por segundo, así que eso dura ~11–14 s; la voz debe caber en 14,5 s (sección 3).
- Estructura: **gancho exclamativo** que señala algo pequeño o cotidiano y promete algo dramático ("¡Este… puede convertirse en…!") → **causa** en palabras simples ("Cuando…") → **lo que pasa o lo que hace tu cuerpo** (si cabe, una enumeración de tres: "inflamación, enrojecimiento y dolor") → **pregunta personal corta** de cierre ("¿Alguna vez te ha pasado?", "¿Te ha pasado?", "¿A ti te pasa?").
- Siempre en segunda persona (tu uña, tu cuerpo, tu rodilla), palabras cotidianas, datos exactos. Escribe la narración en el MISMO orden en que pasan las cosas en el plano (primero lo sano, luego la acción, al final el resultado), para que la voz vaya con la imagen. Solo texto plano: sin etiquetas entre corchetes ni indicaciones de tono.

Ejemplo con el formato nuevo (rodilla; 35 palabras):
> "¡Tu rodilla tiene un cojín que se puede gastar! Con los años y el peso, el cartílago se agrieta y se desprende en pedacitos, hasta que queda hueso contra hueso. ¿Alguna vez te ha pasado?"

### Plantilla (en inglés; cambia solo lo que está entre < >)
```
Vertical 9:16 format, 1080x1920 resolution, clean educational 3D anatomical simulation, 15 seconds continuous single-shot duration. Extreme macro front cross-section of a solid, living 3D human <estructura> against a dark clinical studio background, clearly showing <estructuras sanas con su color y material>. <Acción principal, progresiva, con verbos visuales, hasta el estado final al cierre del plano; movimiento suave de cámara si ayuda>. High-contrast studio rim lighting, wet specular highlights, clean scientific 3D rendering, solid non-transparent anatomy, subtle ambient sound design of <sonidos del fenómeno>, no voiceover, no speech, no text, no subtitles, no labels, no watermarks.
```

### Ejemplos del usuario (1-ene-2027) — así deben quedar (solo cambia "10 seconds" por "15 seconds"; la narración NO va en el prompt de video)
```
Vertical 9:16 format, 1080x1920 resolution, clean educational 3D anatomical simulation, 10 seconds continuous single-shot duration. Extreme macro front cross-section of a solid, living 3D human knee joint model against a dark clinical studio background, clearly showing the upper femur bone and lower tibia bone smoothly coated with thick, glossy, pearly-white protective cartilage cushions gliding effortlessly over each other as the knee bends gently. As the joint flexes repeatedly under load, the smooth protective cartilage layer gradually thins out, loses its shine, develops fine surface cracks, and steadily flakes away in tiny drifting fragments, eroding until rough, porous bare bone surfaces are exposed directly facing each other by the end of the shot. High-contrast studio rim lighting, wet specular highlights, clean scientific 3D rendering, solid non-transparent anatomy, subtle ambient sound design of smooth gliding shifting to soft dry crackling and delicate surface erosion, no voiceover, no speech, no text, no subtitles, no labels, no watermarks.
```
```
Vertical 9:16 format, 1080x1920 resolution, clean educational 3D anatomical simulation, 10 seconds continuous single-shot duration. Extreme macro front cross-section of a solid, living 3D human chest cavity against a dark clinical studio background, clearly showing the spongy pink lungs, the central windpipe (trachea), and the wide, dome-shaped red diaphragm muscle curved right beneath the lungs. Suddenly, bright electric-blue nerve signals flash down onto the diaphragm, triggering a sharp, involuntary downward spasm. The dome-shaped muscle snaps abruptly flat downward like a pulled piston, instantly creating strong suction that draws a fast, visible stream of swirling light-blue air rushing rapidly down through the upper trachea toward the lungs as the camera tilts smoothly upward following the rushing airflow toward the throat at the end of the shot. High-contrast studio rim lighting, wet specular highlights, clean scientific 3D rendering, solid non-transparent anatomy, subtle ambient sound design of a quick elastic muscle twitch and a sudden sharp intake of rushing air, no voiceover, no speech, no text, no subtitles, no labels, no watermarks.
```
(Estos dos temas —artrosis de rodilla e hipo— ya se usaron: son solo ejemplos de estilo.)

Reglas:
- Describe con claridad la acción principal (lo que se desgasta, se sale, se rompe o se tapa debe VERSE) y que todo pase DENTRO de la estructura, con lógica anatómica (nada saliendo por donde no corresponde).
- Un solo fenómeno por video, un solo plano.
- Termina SIEMPRE con la línea de luz/render/diseño sonoro y "no voiceover, no speech, no text, no subtitles, no labels, no watermarks."

## 3. Generación en ElevenLabs (conector), un video a la vez
1. `account_get_usage`: créditos disponibles = character_limit − character_count. Si quedan menos de ~2 400, NO generes ese Reel (ver sección 6).
2. `creative_generate_video` con `model_id = gemini-omni-1.2-flash`, el prompt y `estimate_only = true` (crea el flow y el nodo sin cobrar).
3. `creative_update_node` en ese flow/nodo con `model_parameters = {"aspect_ratio": "9:16", "resolution": "360p", "duration_secs": 15}` y `label = "MedLogicos – <tema> – <fecha>"`.
4. `creative_run_flow_nodes` con `estimate_only = true` → debe dar ~2 151 créditos. Si da mucho más (p. ej. > 3 000), revisa los parámetros antes de seguir.
5. `creative_run_flow_nodes` (sin estimate) UNA sola vez. Nunca repitas la llamada para "reintentar": cobra otra vez.
6. Espera ~2–3 minutos (sleep) y pide el resultado con `creative_get_generations` (flow_id + generation_id, que es la clave de `credit_costs` en la respuesta); si aún no está "completed", espera otro minuto y vuelve a pedirlo. Si falla, no publiques ese video y avisa.
7. Descarga el mp4 (`full_res_url`) con curl y verifica con `ffprobe`: 360×640, 14–16 s, con pista de audio (sonido ambiental).
8. **Narración aparte:** `creative_generate_speech` con `model_id = eleven_v4`, `voice_id = dlGxemPxFMTY7iXagmOj` (voz "Fernando Martínez", nunca "Em"), `generations_count = 1` y `prompt` = la narración en texto plano. Cuesta ~180–220 créditos y no necesita estimate. UNA sola vez (no repetir para reintentar).
9. Espera ~15 s y pide el resultado con `creative_get_generations` (flow_id + la clave de `credit_costs`); descarga el mp3 (`full_res_url`) y mide su duración con ffprobe. Debe durar ≤ 14,5 s. Si dura entre 14,5 y 16 s, acelérala en la mezcla con `atempo` (= duración/14,5, máximo 1,10). Si dura más, no publiques ese Reel y avisa.

## 4. Mezcla de la voz, escalado a 720p y revisión
Un solo comando: escala el video a 720×1280, baja el sonido ambiental al 20 %, pone la voz desde 0,3 s y normaliza el volumen para redes (si hace falta acelerar la voz, agrega `atempo=X,` justo antes de `adelay`):
```
ffmpeg -y -i video_360p.mp4 -i voz.mp3 -filter_complex "[0:v]scale=720:1280:flags=lanczos[v];[0:a]volume=0.2[amb];[1:a]adelay=300:all=1,apad[vo];[amb][vo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map "[v]" -map "[a]" -shortest -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart MedLogicos_AAAA-MM-DD_HHMM_tema.mp4
```
- Verifica con ffprobe que salga 720×1280, ~15 s y con audio.
- Extrae 6–8 cuadros repartidos por el video y míralos: corte frontal macro sobre fondo oscuro de estudio, anatomía sólida (no transparente), un solo plano continuo, que se vea la acción del tema de principio a fin, sin texto, etiquetas, logos ni marcas de agua, nada anatómicamente absurdo durante varios segundos. Si el video generado trae voz o habla aunque se pidió sin voz, no lo publiques (se mezclaría con la narración). Si sale mal, no publiques ese video y avisa (no regeneres sin permiso del usuario).

## 5. Publicación
- Rama `videos`: copia el mp4 de 720p a `medlogicos/videos/`, agrega una línea en la sección "Publicados por la tarea automática" de `medlogicos_temas.md` (fecha · hora · sistema · tema · archivo) y quítalo de la lista de ideas si estaba ahí; commit y push. Como en el repo hay una rama y una etiqueta llamadas `videos`, sube con `git -c push.negotiate=true push origin refs/heads/videos:refs/heads/videos`.
- Enlace público: `https://raw.githubusercontent.com/Oscar-Perez2/logidatos-videos/videos/medlogicos/videos/<archivo>.mp4`
- Metricool `createScheduledPost`, UNA llamada por video: `blogId 8288543`, `autoPublish true`, `media` = enlace anterior, fecha = hoy a las 14:00 (primer video) o a las 20:00 (segundo video), America/Santo_Domingo. Antes, `getScheduledPosts` del día: si ya hay algo programado a esa hora, usa la siguiente hora libre.
  - `providers` = facebook, instagram, tiktok, youtube.
  - `facebookData` = {type "REEL", title = gancho corto con 1–2 emojis}
  - `instagramData` = {type "REEL", showReelOnFeed true, isAiGenerated true}
  - `tiktokData` = {privacyOption "PUBLIC_TO_EVERYONE", title = el mismo título, isAigc true}
  - `youtubeData` = {title = el mismo título (máx. 100 caracteres, sin hashtags), type "short", privacy "public", madeForKids false, category "EDUCATION", tags = 4–6 palabras clave del tema, isAiGeneratedContent true}
  - `text` = caption con este estilo (ejemplo real). El caption amplía lo que cuenta la narración:

```
Respirar parece algo automático... hasta que tus propias vías aéreas se cierran por completo. 🫁⚠️ Durante una crisis asmática, los bronquios se contraen, se inflaman y se llenan de moco espeso al mismo tiempo, convirtiendo cada respiro en una lucha desesperada por oxígeno. ¿Sufres de asma o conoces a alguien que siempre deba llevar su inhalador a mano?

#anatomiahumana #asma #saludrespiratoria #cuerpohumano #medicina
```
  Estructura: frase gancho que contradice lo cotidiano + 2 emojis · explicación de lo que pasa dentro (1–2 frases) · pregunta personal para comentarios · línea en blanco · 5 hashtags (#anatomiahumana + 2–3 del tema + #cuerpohumano o #medicina).
- El contenido es animación generada con IA: se declara como tal en Instagram, TikTok y YouTube (isAiGenerated / isAigc / isAiGeneratedContent = true).

## 6. Sin créditos suficientes
- Si al empezar no alcanza para ningún video, no generes nada. Mira el archivo `medlogicos/sin_creditos.txt`: si ya contiene el mes actual (AAAA-MM), termina en silencio; si no, escribe en él el mes actual (commit y push) y envía un aviso corto: "Se acabaron los créditos de ElevenLabs de este mes; los videos de MedLogicos se reanudan cuando se recarguen".
- Si alcanza para uno solo, haz y programa solo el de las 20:00 y dilo en el aviso.

## 7. Aviso al usuario
Al terminar, un mensaje corto en español con, por cada video: tema, sistema del cuerpo, título, hora de publicación, redes y el `plannerUrl` de Metricool; al final, los créditos de ElevenLabs que quedan. Si algo falla (créditos, ElevenLabs, GitHub, Metricool o una red), no publiques nada a medias y explica qué falló y qué debe hacer el usuario.
