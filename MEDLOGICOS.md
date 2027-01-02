# Cómo se produce y publica cada Reel de MedLogicos

Versión del 1-ene-2027, tarde (pedido del usuario tras ver el video del cuello: "quiero movimiento, que lo que el espectador observe vaya acorde con lo que se está explicando, que se entretenga, que haya diferentes escenas y situaciones"). Formato: 15 s, VARIAS ESCENAS con mucho movimiento, cada una sincronizada con la frase que dice la voz; el video sale SIN voz y la narración se genera ANTES y APARTE con la voz de Fernando Martínez en ElevenLabs y se mezcla con ffmpeg. Se descarta el "plano único". Este documento es la fuente de verdad del proceso de MedLogicos y reemplaza cualquier versión o nota anterior.
(LogiDatos tiene su propio proceso en `PIPELINE.md` y no se mezcla con este.)

## Resumen
- **Frecuencia:** **1 video al día, de lunes a viernes, a las 20:00** (America/Santo_Domingo). Sábado y domingo no se publica.
- **Redes (Metricool, marca MedLogicos, blogId 8288543):** Facebook (Reel), Instagram (Reel), TikTok y YouTube (Short, canal @MedLogicos, UCesEFKWAp_bhHf0ioJGakXA).
- **Narración:** se genera PRIMERO en ElevenLabs con texto a voz (`eleven_v4`, voz **"Fernando Martínez - Rapid, Persuasive"**, `voice_id = dlGxemPxFMTY7iXagmOj`, la misma del video de referencia de la uña encarnada; NUNCA la voz clonada "Em"). Con `medlogicos/tiempos_voz.py` se sacan los segundos exactos de cada frase.
- **Video:** generado en ElevenLabs con **Gemini Omni Flash 1.2** (`gemini-omni-1.2-flash`), **9:16, 720p REAL, 15 s** (el usuario lo pidió el 1-ene-2027 porque el 360p agrandado se veía borroso), **sin voz** (solo diseño sonoro), con **una escena distinta por cada frase de la narración**, en esos mismos segundos. Después se mezcla la voz con el video y se **escala a 720×1280** con ffmpeg (sección 4). Nada de música aparte ni subtítulos.
- **Prompt:** SIEMPRE con la plantilla de la sección 2. `medlogicos/PROMPT_VIRAL.md` sigue valiendo para la temática, la anatomía sólida y la precisión científica; donde choque con este documento, manda este documento.
- **Créditos:** cada Reel cuesta ~6 530 créditos de ElevenLabs (video de 15 s en 720p ~6 327 + narración ~200). La recarga mensual (~121 000, alrededor del día 1) alcanza para ~18 Reels: el usuario eligió el 1-ene-2027 "720p, 1 al día de 15 s" sabiendo que los últimos días hábiles de cada mes quedan sin video.
- **Registro de temas:** `medlogicos_temas.md` (no repetir nunca un tema).

## 1. Temas (uno por día)
- Un fenómeno del cuerpo humano, enfermedad o lesión común contado como "lo que pasa DENTRO de tu cuerpo", que se pueda contar con situaciones cotidianas y un cambio visual dramático (se rompe, se inflama, se tapa, se sale, se llena, se contrae, se deforma).
- No repetir nada de `medlogicos_temas.md` (ni el mismo fenómeno con otra cámara). Hay una lista de ideas pendientes al final de ese archivo: úsalas primero, en el orden que convenga.
- Cada video debe ser de un **sistema del cuerpo distinto** al del último video publicado.
- Verificar los datos con búsqueda web en fuentes médicas confiables (MedlinePlus, Mayo Clinic, Cleveland Clinic, NHS, OMS, CDC, revistas). Nada inventado, alarmista o falso; nada de dosis ni tratamientos.

## 2. Narración y prompt de video

### Lo que quiere el usuario (manda sobre todo lo demás)
- **Movimiento todo el tiempo** y **entretenimiento**: nada de tomas quietas ni de un solo plano lento.
- **Lo que se ve va acorde con lo que se está explicando**: cada frase de la voz tiene su propia escena que muestra exactamente eso, en esos segundos.
- **Diferentes escenas y situaciones**: se mezclan situaciones cotidianas (la acción que causa el problema: mirar el celular, comer, correr, cortarse las uñas…), zooms dramáticos que entran al cuerpo, el mecanismo en anatomía 3D y el resultado o la consecuencia.
- **NUNCA personas reales ni ambientes reales** (pedido del usuario el 1-ene-2027 tras ver el video del cuello): quien hace la acción es un **modelo anatómico 3D** (un esqueleto marfil o una figura de sistema muscular rojo con fibras visibles) que se mueve y actúa como una persona. Se valen objetos sueltos de la situación (un sofá, un celular, un plato, unos tenis), pero SIEMPRE sobre el mismo **fondo azul de estudio** (degradado liso azul claro o azul oscuro, pedido del usuario el 1-ene-2027; NUNCA negro), sin habitaciones, calles ni paisajes.

### Narración (estilo del video de referencia)
Transcripción del video de referencia (uña encarnada, ~20 s):
> "¡Esta pequeña esquina de tu uña puede convertirse en una pesadilla! Cuando cortas demasiado los bordes, la uña puede crecer y clavarse en tu propia piel. Tu cuerpo reacciona con inflamación, enrojecimiento y dolor. Y si las bacterias entran en la herida, puede aparecer una infección. ¿Alguna vez te ha pasado?"

Reglas:
- Entre **30 y 38 palabras** (cuéntalas), en **4 a 6 frases cortas**: cada frase será una escena. La voz de Fernando habla ~2,7 palabras por segundo (~11–14 s); debe caber en 14,5 s.
- Estructura: **gancho exclamativo** ("¡Este… puede convertirse en…!") → **causa** con una situación cotidiana ("Cuando…") → **lo que pasa dentro / lo que hace tu cuerpo** (si cabe, una enumeración de tres) → **pregunta personal corta** de cierre ("¿Alguna vez te ha pasado?").
- Segunda persona (tu uña, tu cuerpo), palabras cotidianas, datos exactos. Solo texto plano: sin etiquetas entre corchetes.

### Tiempos de cada escena
Después de generar la voz (sección 3, pasos 2–3):
```
python3 -I medlogicos/tiempos_voz.py voz.mp3 "frase 1" "frase 2" "frase 3" ...
```
Imprime un tramo por frase (p. ej. `0.0-3.2s`, `3.2-5.4s`…), ya con el desfase de 0,3 s de la mezcla y con la última escena hasta los 15 s. Usa esos tramos tal cual en el prompt. Si una frase dura más de ~4 s, pártela en dos escenas dentro de su tramo.

### Estilo visual
- Animación 3D **hiperrealista y cinematográfica**, muy dinámica: la cámara SIEMPRE se mueve (órbitas rápidas, travellings, push-ins, zooms que atraviesan la piel y entran al cuerpo, seguimiento de lo que fluye o se mueve). Cortes limpios o transiciones rápidas entre escenas.
- Escenas de **situación cotidiana**: un esqueleto 3D o una figura de sistema muscular actuando como persona (sentado, mirando el celular, comiendo…), con los objetos mínimos de la situación, sobre fondo azul de estudio (azul claro o azul oscuro); la acción que causa el problema se ve clarísima. Sin personas reales, caras humanas, piel ni ambientes reales.
- Escenas de **anatomía**: órganos, huesos, músculos y tejidos 100 % sólidos y opacos (nada de transparencias, hologramas, rayos X ni wireframe), brillos húmedos, luz de alto contraste con contraluz, fondo azul de estudio o el interior del cuerpo. Todo el video comparte el mismo fondo azul (claro u oscuro, elige uno por video), nunca negro.
- Se valen **metáforas visuales** claras y entretenidas cuando ayudan a entender (p. ej. pesas de hierro apilándose sobre la cabeza para mostrar el peso extra), sin números ni letras.
- Sin voz ni habla en el video, sin texto, subtítulos, etiquetas, logos ni marcas de agua.

### Plantilla (en inglés; una línea por escena con los tramos de `tiempos_voz.py`)
```
Vertical 9:16 format, 1080x1920 resolution, dynamic cinematic hyperrealistic 3D medical animation, 15 seconds, a fast-paced sequence of <N> distinct scenes joined by clean hard cuts and swift camera transitions; the camera is always moving (fast orbits, tracking shots, push-ins, dramatic zooms diving through the skin into the body). Every scene takes place against the same smooth <light sky-blue / deep navy-blue> studio gradient background (never black): no real people, no human faces or skin, no real rooms or outdoor settings. Everyday situations are acted out by a lifelike 3D anatomical figure (<a matte ivory human skeleton / a full-body muscular-system figure with deep red striated muscles>) moving like a person, with only the minimal props needed; anatomy scenes show 100% solid, opaque, non-transparent anatomy with wet specular highlights and high-contrast rim lighting. Each scene must clearly show exactly the action described, in exactly its time range:
<0.0-a>s: <escena 1: el gancho, lo más llamativo>
<a-b>s: <escena 2>
<b-c>s: <escena 3>
…
<x-15.0>s: <última escena: el resultado / la persona con la consecuencia>
Subtle ambient sound design of <sonidos de cada escena>, no voiceover, no speech, no music with lyrics, no text, no subtitles, no labels, no logos, no watermarks.
```

### Ejemplo completo (cuello y celular; versión corregida: figura muscular en vez de persona real, todo sobre fondo azul oscuro)
Narración: "¡Así castigas tu cuello cada día! Tu cabeza pesa unos cinco kilos, pero al agacharla para mirar el celular, tu columna siente hasta veintisiete. Los discos se comprimen y los músculos se tensan. ¿Te duele el cuello?"
Tramos de `tiempos_voz.py`: 0.0-3.2 · 3.2-5.4 · 5.4-9.9 · 9.9-13.0 · 13.0-15.0
```
Vertical 9:16 format, 1080x1920 resolution, dynamic cinematic hyperrealistic 3D medical animation, 15 seconds, a fast-paced sequence of 6 distinct scenes joined by clean hard cuts and swift camera transitions; the camera is always moving (fast orbits, tracking shots, push-ins, dramatic zooms diving through the skin into the body). Every scene takes place against the same smooth deep navy-blue studio gradient background (never black): no real people, no human faces or skin, no real rooms or outdoor settings. Everyday situations are acted out by a lifelike 3D anatomical figure (<a matte ivory human skeleton / a full-body muscular-system figure with deep red striated muscles>) moving like a person, with only the minimal props needed; anatomy scenes show 100% solid, opaque, non-transparent anatomy with wet specular highlights and high-contrast rim lighting. Each scene must clearly show exactly the action described, in exactly its time range:
0.0-3.2s: a full-body muscular-system figure sits hunched on a simple grey sofa floating in the blue studio, staring down at a glowing smartphone in its hands, the camera swoops fast around it from the front to the side, revealing its head bent sharply forward.
3.2-5.4s: hard cut to a solid ivory 3D skull balanced upright on top of the cervical spine, the camera orbits quickly around it as it sits perfectly stacked and light.
5.4-7.5s: the skull slowly tilts forward and down as if looking at a phone, the neck curve straightening, camera tracking from the side.
7.5-9.9s: heavy black iron weight plates drop one after another onto the tilted skull with a thud, pressing it down, the cervical spine bowing under the load as the camera pushes in.
9.9-13.0s: extreme macro inside the neck: a glossy white intervertebral disc squeezed flat between two ivory vertebrae and bulging outward, then a fast pan to deep red striated neck muscles stretching taut and quivering.
13.0-15.0s: quick pull back to the muscular figure on the sofa, the back of its neck glowing deep red with strain as it rubs it with one hand, the phone still in the other.
Subtle ambient sound design of a low studio hum, heavy metallic thuds, creaking joints and tightening muscle fibers, no voiceover, no speech, no music with lyrics, no text, no subtitles, no labels, no logos, no watermarks.
```

## 3. Generación en ElevenLabs (conector), un Reel a la vez
1. `account_get_usage`: créditos disponibles = character_limit − character_count. Si quedan menos de ~6 600, NO generes el Reel (ver sección 6).
2. **Narración primero:** `creative_generate_speech` con `model_id = eleven_v4`, `voice_id = dlGxemPxFMTY7iXagmOj` (voz "Fernando Martínez", nunca "Em"), `generations_count = 1` y `prompt` = la narración en texto plano. Cuesta ~180–220 créditos y no necesita estimate. UNA sola vez (no repetir para reintentar).
3. Espera ~15 s y pide el resultado con `creative_get_generations` (flow_id + la clave de `credit_costs`); descarga el mp3 (`full_res_url`). Debe durar ≤ 14,5 s (si dura entre 14,5 y 16 s, acelérala en la mezcla con `atempo` = duración/14,5, máximo 1,10, y divide los tiempos entre ese factor; si dura más, no sigas con ese Reel y avisa). Saca los tramos con `tiempos_voz.py` (sección 2).
4. Escribe el prompt de video con la plantilla y esos tramos. `creative_generate_video` con `model_id = gemini-omni-1.2-flash`, el prompt y `estimate_only = true` (crea el flow y el nodo sin cobrar).
5. `creative_update_node` en ese flow/nodo con `model_parameters = {"aspect_ratio": "9:16", "resolution": "720p", "duration_secs": 15}` y `label = "MedLogicos – <tema> – <fecha>"`.
6. `creative_run_flow_nodes` con `estimate_only = true` → debe dar ~6 327 créditos. Si da mucho más (p. ej. > 7 000), revisa los parámetros antes de seguir.
7. `creative_run_flow_nodes` (sin estimate) UNA sola vez. Nunca repitas la llamada para "reintentar": cobra otra vez.
8. Espera ~2–3 minutos (sleep) y pide el resultado con `creative_get_generations` (flow_id + la clave de `credit_costs`); si aún no está "completed", espera otro minuto y vuelve a pedirlo. Si falla, no publiques ese Reel y avisa.
9. Descarga el mp4 (`full_res_url`) con curl y verifica con `ffprobe`: 720×1280, 14–16 s, con pista de audio (sonido ambiental).

## 4. Mezcla de la voz y revisión
Un solo comando (el video ya viene en 720×1280; el `scale` solo lo asegura): baja el sonido ambiental al 20 %, pone la voz desde 0,3 s y normaliza el volumen para redes (si hace falta acelerar la voz, agrega `atempo=X,` justo antes de `adelay`):
```
ffmpeg -y -i video_720p.mp4 -i voz.mp3 -filter_complex "[0:v]scale=720:1280:flags=lanczos[v];[0:a]volume=0.2[amb];[1:a]adelay=300:all=1,apad[vo];[amb][vo]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" -map "[v]" -map "[a]" -shortest -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart MedLogicos_AAAA-MM-DD_HHMM_tema.mp4
```
- Verifica con ffprobe que salga 720×1280, ~15 s y con audio.
- Revisa un cuadro por escena (en el centro de cada tramo) y algunos más: que haya varias escenas distintas y movimiento, que NO aparezcan personas reales (caras, piel) ni ambientes reales (solo figura anatómica + objetos sobre fondo azul), que el fondo sea azul y no negro, que cada escena muestre lo que dice la voz en ese momento, anatomía sólida (no transparente), sin texto, etiquetas, logos ni marcas de agua, y nada anatómicamente absurdo durante varios segundos. Si el video generado trae voz o habla aunque se pidió sin voz, no lo publiques. Si sale mal, no publiques ese Reel y avisa (no regeneres sin permiso del usuario).

## 5. Publicación
- Rama `videos`: copia el mp4 de 720p a `medlogicos/videos/`, agrega una línea en la sección "Publicados por la tarea automática" de `medlogicos_temas.md` (fecha · hora · sistema · tema · archivo) y quítalo de la lista de ideas si estaba ahí; commit y push. Como en el repo hay una rama y una etiqueta llamadas `videos`, sube con `git -c push.negotiate=true push origin refs/heads/videos:refs/heads/videos`.
- Enlace público: `https://raw.githubusercontent.com/Oscar-Perez2/logidatos-videos/videos/medlogicos/videos/<archivo>.mp4`
- Metricool `createScheduledPost`, UNA llamada por video: `blogId 8288543`, `autoPublish true`, `media` = enlace anterior, fecha = hoy a las 20:00, America/Santo_Domingo. Antes, `getScheduledPosts` del día: si ya hay algo programado a esa hora, usa la siguiente hora libre.
  - `providers` = facebook, instagram, tiktok, youtube.
  - `facebookData` = {type "REEL", title = gancho corto con 1–2 emojis}
  - `instagramData` = {type "REEL", showReelOnFeed true, isAiGenerated true}
  - `tiktokData` = {privacyOption "PUBLIC_TO_EVERYONE", title = el mismo título, isAigc true}
  - `youtubeData` = {title = el mismo título (máx. 100 caracteres, sin hashtags), type "short", privacy "public", madeForKids false, category "EDUCATION", tags = 4–6 palabras clave del tema, isAiGeneratedContent true}
  - `text` = caption con este estilo (ejemplo real). El caption amplía lo que cuenta la narración:

```
Respirar parece algo automático... hasta que tus propias vías aéreas se cierran por completo. 🫁⚠️ Durante una crisis asmática, los bronquios se contraen, se inflaman y se llenan de moco espeso al mismo tiempo, convirtiendo cada respiro en una lucha desesperada por oxígeno. ¿Sufres de asma o conoces a alguien que siempre deba llevar su inhalador a mano?

#asma #respirar #fyp #parati #datoscuriosos
```
  Estructura: frase gancho que contradice lo cotidiano + 2 emojis · explicación de lo que pasa dentro (1–2 frases) · pregunta personal para comentarios · línea en blanco · 5 hashtags **virales, no genéricos** (pedido del usuario el 1-ene-2027): 2 del tema que la gente busca de verdad (p. ej. #dolordecuello, #asma, #acne, #insomnio; cortos y populares, no técnicos) + 3 de alcance viral, rotando entre días: #fyp #parati #viral #foryou #viralvideo #datoscuriosos #sabiasque #curiosidades #salud #tiktokmedico. Nada de #anatomiahumana, #cuerpohumano ni #medicina (demasiado genéricos).
- El contenido es animación generada con IA: se declara como tal en Instagram, TikTok y YouTube (isAiGenerated / isAigc / isAiGeneratedContent = true).

## 6. Sin créditos suficientes
- Si al empezar no alcanza para el Reel (~6 600 créditos), no generes nada. Mira el archivo `medlogicos/sin_creditos.txt`: si ya contiene el mes actual (AAAA-MM), termina en silencio; si no, escribe en él el mes actual (commit y push) y envía un aviso corto: "Se acabaron los créditos de ElevenLabs de este mes; los videos de MedLogicos se reanudan cuando se recarguen".
- (Ya no aplica: ahora se hace un solo Reel al día, a las 20:00.)

## 7. Aviso al usuario
Al terminar, un mensaje en español con, por cada video: tema, sistema del cuerpo, título, hora de publicación, redes, el `plannerUrl` de Metricool, **el caption de Facebook completo listo para copiar (el `text` del post, con sus hashtags, y el título de Facebook)** y **el enlace directo al mp4** (`https://raw.githubusercontent.com/Oscar-Perez2/logidatos-videos/videos/medlogicos/videos/<archivo>.mp4`); al final, los créditos de ElevenLabs que quedan.
- Además, **envía cada mp4 final con `SendUserFile`** (status "proactive", display "render"), con un caption corto con el tema y la hora. Pedido del usuario el 1-ene-2027: "al publicarlo me puedes mandar el caption para Facebook y el video (así con todos)". Si algo falla (créditos, ElevenLabs, GitHub, Metricool o una red), no publiques nada a medias y explica qué falló y qué debe hacer el usuario.
