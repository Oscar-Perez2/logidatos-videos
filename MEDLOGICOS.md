# Cómo se produce y publica cada Reel de MedLogicos

Versión del 14-dic-2026 (nuevo estilo visual obligatorio en la sección 2). Este documento es la fuente de verdad del proceso de MedLogicos y reemplaza cualquier versión o nota anterior.
(LogiDatos tiene su propio proceso en `PIPELINE.md` y no se mezcla con este.)

## Resumen
- **Frecuencia:** 2 videos al día, **de lunes a viernes**: uno a las **14:00** y otro a las **20:00** (America/Santo_Domingo). Sábado y domingo no se publica.
- **Redes (Metricool, marca MedLogicos, blogId 8288543):** Facebook (Reel), Instagram (Reel), TikTok y YouTube (Short, canal @MedLogicos, UCesEFKWAp_bhHf0ioJGakXA).
- **Video:** generado COMPLETO en ElevenLabs con **Gemini Omni Flash 1.2** (`gemini-omni-1.2-flash`), **9:16, 360p, 15 s**, voz en off integrada (la genera el propio modelo). Después se **escala a 720×1280** con ffmpeg antes de publicar. Nada de música aparte, subtítulos ni edición en código.
- **Prompt:** el video SIEMPRE sigue `medlogicos/PROMPT_VIRAL.md` (el prompt del usuario: anatomía hiperrealista 100 % opaca, cambio de plano cada 1,5–2,5 s, estructura gancho/contexto/mecanismo/revelación, voz de 30–38 palabras, precisión científica).
- **Créditos:** cada video de 15 s en 360p cuesta ~2 150 créditos de ElevenLabs (~1 076 mientras dure el 50 % de descuento del conector). Los créditos se recargan alrededor del día 1 de cada mes.
- **Registro de temas:** `medlogicos_temas.md` (no repetir nunca un tema).

## 1. Temas (dos por día)
- Un fenómeno del cuerpo humano, enfermedad o lesión común contado como "lo que pasa DENTRO de tu cuerpo", con un cambio visual dramático (se rompe, se inflama, se tapa, se sale, se llena, se deforma).
- No repetir nada de `medlogicos_temas.md` (ni el mismo fenómeno con otra cámara). Hay una lista de ideas pendientes al final de ese archivo: úsalas primero, en el orden que convenga.
- Los dos videos del día deben ser de **sistemas del cuerpo distintos**, y el primero distinto al último video publicado.
- Verificar los datos con búsqueda web en fuentes médicas confiables (MedlinePlus, Mayo Clinic, Cleveland Clinic, NHS, OMS, CDC, revistas). Nada inventado, alarmista o falso; nada de dosis ni tratamientos.

## 2. Prompt de video

### Estilo visual obligatorio (pedido del usuario el 14-dic-2026, para TODOS los videos)
Referencia: `medlogicos/referencia/estilo_anatomia_referencia.mp4` (antebrazo y mano: huesos, músculos y tendones), **con el mismo fondo azul claro** del ejemplo. Este estilo manda sobre cualquier otra descripción visual (incluida la de PROMPT_VIRAL.md donde choquen):
- Anatomía **aislada**, como un modelo anatómico 3D premium que flota solo en el encuadre: sin cuerpo alrededor, sin piel encima (salvo que el tema sea la piel), sin objetos ni decorado.
- 100 % sólida y opaca: hueso marfil mate con textura porosa fina, músculo rojo profundo con fibras estriadas finas y visibles, tendones y ligamentos blanco perlado satinado, órganos con su color anatómico natural y **brillo satinado suave** (no chorreando, no plástico, no caricatura).
- **Fondo azul claro** liso, en degradado suave (azul cielo pálido, un poco más claro detrás del sujeto), sin nada más; luz de estudio suave, difusa y limpia, de bajo contraste, con un contraluz leve que separa la anatomía del fondo; poca profundidad de campo con desenfoque suave y cambios de foco.
- Cámara: órbitas fluidas continuas y acercamientos suaves alrededor de la estructura, con un cambio de ángulo o escala cada 1,5–2,5 s (por órbita o corte limpio); nada estático.
- Cuando el tema necesite ver por dentro (un poro, un vaso, una articulación), mostrar la estructura aislada y cortada limpiamente, con el mismo acabado.

El primer párrafo del prompt SIEMPRE es este bloque de estilo (cambia solo la paleta del tema):

```
Premium hyperrealistic 3D medical animation in the style of a high-end anatomical model: clean, isolated anatomy floating alone in frame against a smooth, soft light-blue studio gradient background (pale sky blue, slightly lighter behind the subject), clean and empty; no surrounding body, no skin over it, no props, no clutter. 100% solid opaque anatomy with real mass: NO transparency, no hologram, no glass, no translucent plastic, no glowing x-ray, no wireframe, no neon silhouettes, no cartoon look. Ultra-detailed realistic materials: matte ivory bone with fine porous texture, deep red muscle with fine visible striated fibers, pearly white satin tendons and ligaments, organs in their natural anatomical colors with a soft satin sheen (not dripping wet, not plastic). Soft, bright, diffuse studio lighting with low contrast and a gentle rim light separating the anatomy from the light-blue background, shallow depth of field with smooth focus pulls. Dynamic camera: smooth continuous orbits and push-ins around the isolated anatomy, a new angle or scale every 1.5-2.5 seconds through a fluid orbit or a clean cut; no static shots.
```

Después vienen los tramos de tiempo, la voz en off y el sonido. Lee `medlogicos/PROMPT_VIRAL.md` completo y cumple el resto de sus reglas. Escribe el prompt para Omni en inglés, con la voz en off en español entre comillas, con esta estructura (ejemplo de cálculos en la vesícula, ya con el estilo nuevo):

```
Premium hyperrealistic 3D medical animation in the style of a high-end anatomical model: clean, isolated anatomy floating alone in frame against a smooth, soft light-blue studio gradient background (pale sky blue, slightly lighter behind the subject), clean and empty; no surrounding body, no skin over it, no props, no clutter. 100% solid opaque anatomy with real mass: NO transparency, no hologram, no glass, no translucent plastic, no glowing x-ray, no wireframe, no neon silhouettes, no cartoon look. Ultra-detailed realistic materials: deep red-brown liver with a soft satin sheen, olive-green gallbladder and bile ducts, rough yellowish faceted stones (not dripping wet, not plastic). Soft, bright, diffuse studio lighting with low contrast and a gentle rim light separating the anatomy from the light-blue background, shallow depth of field with smooth focus pulls. Dynamic camera: smooth continuous orbits and push-ins around the isolated anatomy, a new angle or scale every 1.5-2.5 seconds through a fluid orbit or a clean cut; no static shots.
0-2s HOOK: extreme macro of a rough, faceted yellow gallstone rotating, wet and glistening.
2-6s CONTEXT: fast orbit around a solid pear-shaped gallbladder tucked under the glossy liver, filled with green bile; cut inside to several stones resting in the bile.
6-12s MECHANISM: one stone is pushed into the narrow cystic duct and wedges in, blocking it; the gallbladder wall squeezes and contracts hard against the blockage, the wall tenses and swells; quick cuts between the whole organ and a macro of the stuck stone.
12-15s REVEAL: pull back in an orbit to the gallbladder at rest with silent stones inside.
Integrated voice-over, warm authoritative male narrator in neutral Latin American Spanish, perfectly synced to the images: "Esta piedra puede paralizarte de dolor. Tu vesícula guarda la bilis para digerir grasas. Si se forman cálculos y uno tapa el conducto cístico, la vesícula se contrae contra el bloqueo… ¿Sabías que puedes tenerlos años sin síntomas?" Subtle organic sound design: wet tissue textures, slow fluid flow, a tense pressure rumble during the blockage. No music with lyrics. No subtitles, no on-screen text, no logos, no watermarks, no intro or outro.
```

Reglas:
- Describe con claridad la acción principal en cada tramo (lo que se sale, se rompe o se tapa debe VERSE). La imagen nunca se queda quieta.
- Voz en off: entre 30 y 38 palabras en total (cuéntalas), gancho en la primera frase, cierre con dato sorprendente o pregunta corta.
- Párrafo final siempre con diseño sonoro del fenómeno y "No subtitles, no on-screen text, no logos, no watermarks, no intro or outro".

## 3. Generación en ElevenLabs (conector), un video a la vez
1. `account_get_usage`: créditos disponibles = character_limit − character_count. Si quedan menos de ~2 200, NO generes ese video (ver sección 5).
2. `creative_generate_video` con `model_id = gemini-omni-1.2-flash`, el prompt y `estimate_only = true` (crea el flow y el nodo sin cobrar).
3. `creative_update_node` en ese flow/nodo con `model_parameters = {"aspect_ratio": "9:16", "resolution": "360p", "duration_secs": 15}` y `label = "MedLogicos – <tema> – <fecha>"`.
4. `creative_run_flow_nodes` con `estimate_only = true` → debe dar ~2 150 créditos. Si da mucho más (p. ej. > 3 000), revisa los parámetros antes de seguir.
5. `creative_run_flow_nodes` (sin estimate) UNA sola vez. Nunca repitas la llamada para "reintentar": cobra otra vez.
6. Espera ~2–3 minutos (sleep) y pide el resultado con `creative_get_generations` (flow_id + generation_id); si aún no está "completed", espera otro minuto y vuelve a pedirlo. Si falla, no publiques ese video y avisa.
7. Descarga el mp4 (`full_res_url`) con curl y verifica con `ffprobe`: 360×640, 14–16 s, con pista de audio.

## 4. Escalado a 720p y revisión
```
ffmpeg -y -i entrada_360p.mp4 -vf "scale=720:1280:flags=lanczos" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart MedLogicos_AAAA-MM-DD_HHMM_tema.mp4
```
- Verifica con ffprobe que salga 720×1280 y con audio.
- Extrae 6–8 cuadros repartidos por el video y míralos: estilo de la referencia (anatomía aislada tipo modelo anatómico sobre fondo azul claro), anatomía opaca (no transparente), que se vea la acción del tema, sin texto, logos ni marcas de agua, nada anatómicamente absurdo durante varios segundos. Si sale mal, no publiques ese video y avisa (no regeneres sin permiso del usuario).

## 5. Publicación
- Rama `videos`: copia el mp4 de 720p a `medlogicos/videos/`, agrega una línea en la sección "Publicados por la tarea automática" de `medlogicos_temas.md` (fecha · hora · sistema · tema · archivo) y quítalo de la lista de ideas si estaba ahí; commit y push.
- Enlace público: `https://raw.githubusercontent.com/Oscar-Perez2/logidatos-videos/videos/medlogicos/videos/<archivo>.mp4`
- Metricool `createScheduledPost`, UNA llamada por video: `blogId 8288543`, `autoPublish true`, `media` = enlace anterior, fecha = hoy a las 14:00 (primer video) o a las 20:00 (segundo video), America/Santo_Domingo. Antes, `getScheduledPosts` del día: si ya hay algo programado a esa hora, usa la siguiente hora libre.
  - `providers` = facebook, instagram, tiktok, youtube.
  - `facebookData` = {type "REEL", title = gancho corto con 1–2 emojis}
  - `instagramData` = {type "REEL", showReelOnFeed true, isAiGenerated true}
  - `tiktokData` = {privacyOption "PUBLIC_TO_EVERYONE", title = el mismo título, isAigc true}
  - `youtubeData` = {title = el mismo título (máx. 100 caracteres, sin hashtags), type "short", privacy "public", madeForKids false, category "EDUCATION", tags = 4–6 palabras clave del tema, isAiGeneratedContent true}
  - `text` = caption con este estilo (ejemplo real):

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
