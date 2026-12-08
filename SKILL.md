---
name: edicion-vlog
description: >-
  Edita vlogs a partir de horas de bruto del iPhone/Osmo: inventaría y transcribe, propone escaleta y
  gancho, monta la EDL con zooms, gráficos animados sincronizados a la voz
  (texto detrás del sujeto, listas, cifras, subtítulos) del estilo Santi
  Fernández + Yisas Villegas + Nil Ojeda, y entrega una línea de tiempo para
  DaVinci Resolve (timeline.xml) y un borrador MP4. Aprende de cada corrección.
  Usar con «edita los brutos», «monta el vlog», «filtra los clips», «prepárame la
  timeline para DaVinci», «qué grabo para…», «aprende de lo que he cambiado» o
  cuando el editor corrige algo de una edición. También para crear o revisar las tres
  miniaturas de YouTube del canal personal de Álvaro, aunque no se pida editar vídeo,
  manteniendo las referencias profesionales y el rostro real del autor.
---

# Edición de vlog · estilo Santi + Villegas + Nil

Objetivo: quitar al editor (quien está usando la skill; su nombre en
`~/.local/share/video-tools/config.json › autor`) el trabajo de ver todo el bruto,
elegir y estructurar, y acercarse cada vídeo a «un prompt → vídeo editado».
El editor pule en DaVinci y esas correcciones vuelven a la skill (§ Aprender). Formato: 16:9, 30 fps, 15–25 min (y verticales recortados
después si los pide). No es una skill de reels con guion: aquí hay
horas de material y la decisión cara es **qué historia contar**.

Entorno (Mac Apple Silicon): `./setup.sh [CARPETA_DE_TRABAJO]` instala todo
(herramientas, `~/.local/share/video-tools/.venv`, máscara Apple Vision, biblioteca
de audio, enlace en `~/.claude/skills`). `PY scripts/doctor.py` comprueba; si falla,
decir al editor qué ejecutar. `PY` = `~/.local/share/video-tools/.venv/bin/python`.
Carpeta de trabajo del editor: `~/.local/share/video-tools/config.json › home`
(proyectos en `home/proyectos/<slug>/{brutos,proyecto}`).
ffmpeg de Homebrew no trae `drawtext`: todo texto sale de `graficos.py`.

## Cuando solo se piden miniaturas

Usar esta skill en cada petición de miniatura del canal de Álvaro. Leer
[aprendizajes](references/aprendizajes.md), [miniaturas](references/miniaturas.md) y el
[índice profesional](references/miniaturas-profesionales/indice.md). Elegir el estudio
pertinente (Adrián, Plex, Nil o Fufi), abrir 2–3 originales y registrar qué se toma de ellos.
Reutilizar el archivo local; no repetir toda la investigación por defecto.
Para esta modalidad no hace falta ingesta, transcripción, doctor ni render de vídeo.
Entregar tres hipótesis distintas cuando se pidan finales; fotos de sesión originales,
identidad intacta y entorno adaptado a la foto. Si faltan fotos aprobadas, preparar
conceptos y sesión, sin sustituirlas silenciosamente por fotogramas o personas generadas.
Guardar el aprendizaje y las correcciones en las referencias correspondientes.

## Flujo

0. **Leer [aprendizajes](references/aprendizajes.md) entero** (correcciones previas:
   mandan sobre el resto), pasar `doctor.py`, `git pull` del repo que contiene la skill
   y revisar **[TAREAS.md](TAREAS.md)**: si hay una tarea abierta para este editor,
   proponerla antes de editar.
1. Leer [estilo](references/estilo.md), [montaje](references/montaje.md) y
   **[gráficos, zooms y sonido](references/graficos.md)** (estilos medidos y cuándo usarlos)
   y **[recursos](references/recursos.md)** (catálogo de recursos visuales de las referencias).
2. **Ingesta:** `PY scripts/ingesta.py BRUTOS --proyecto PROY`. Reanudable.
   Transcribe todo (~10× tiempo real en M-series) y genera hojas por clip.
3. **Escaleta:** leer transcripciones en orden cronológico + hojas. Escribir
   `PROY/escaleta.md` (qué pasó, historia, actos, selección, huecos, gancho).
   **Enseñarla al editor y esperar su visto bueno** antes de montar: es la
   decisión editorial. Si él pidió autonomía total, seguir y avisar.
4. **EDL:** `PROY/edl.json` con v1 (planos + `zoom` por plano), a2 (música),
   a3 (SFX), `graficos` y marcadores por acto. Cortes en límite de palabra
   usando `transcripciones/*.json` (palabras con `s`/`e`), 0,08–0,15 s de aire.
   **Todos los tiempos de gráficos, SFX y marcadores anclados a la palabra del
   bruto**: `[plano, s_del_bruto]`, `{"ini": plano}`, `{"fin": plano}`.
5. **Dirección por frase** (ver graficos.md): para cada frase decidir texto
   (estilo), zoom y sonido como un único evento. Ejemplo probado:
   `assets/ejemplos/demo-estilo.edl.json` (estructura de referencia).
   `rotulos.py` (PNG estáticos) queda solo para imágenes fijas; nunca nombres
   que acaben en número (Resolve los toma como secuencia).
6. **Exportar:** `PY scripts/exportar.py PROY/edl.json` → renderiza los gráficos
   (`rotulos/<id>-<hash>.mov`, con caché) y genera **`salida/timeline.xml`**
   (el que se importa en Resolve) + `timeline-fcpx.fcpxml` + `timeline.otio`
   + `salida/borrador.mp4`. `--solo-validar` para comprobar sin renderizar.
7. **Revisar** el borrador: hoja de fotogramas en cada entrada de texto (frame
   del onset y el anterior), cortes de acto, texto detrás del sujeto; escuchar
   cortes, SFX y nivel de música. Corregir y reexportar.
   **`exportar.py` importa la timeline en Resolve él solo al terminar** (`scripts/resolve_importar.py`:
   abre Resolve, crea el proyecto si no hay, File › Import › Timeline). Álvaro lo pidió así: entregar
   siempre dentro de la app. Requiere una vez el permiso de Accesibilidad; si falta, el script lo dice.
   `--sin-resolve` para no tocarlo. Después comprobar zoom en el Inspector.
8. Entregar: borrador, FCPXML, escaleta y cómo importarlo ([davinci](references/davinci.md)).
9. Antes de diseñar miniaturas, leer el [estudio profesional archivado](references/miniaturas-profesionales/indice.md)
   y revisar las referencias del enfoque elegido (MigueZ y/o Adrián Sáenz); no repetir la
   investigación por defecto. Para Álvaro, [fotos de sesión](references/miniaturas-sesion-fotos.md)
   por defecto: las caras de fotogramas usadas en Open2Agents no le convencen.
   **Miniaturas: 3 variantes** para «Probar y comparar» de YouTube ([miniaturas](references/miniaturas.md)).
   En Álvaro, preservar el rostro original al 100 %: usar la foto o el fotograma real
   en la composición, nunca regenerar, sustituir ni retocar sus rasgos con IA.

Para preparar un rodaje: [captura](references/captura.md).
Para estudiar un creador nuevo: `scripts/analizar_referencia.py VIDEO OUTDIR`
(cortes, música/voz con Demucs, golpes en cortes, hoja del primer minuto).

## Reglas

- La historia manda: pregunta central, tensión y reloj visible (hora, cuenta
  atrás, contador). Cada acto abre con rótulo de tiempo.
- Gancho en ≤ 25 s, montado al final con el mejor momento real. Nunca inventar
  un momento que no ocurrió ni sugerir un resultado falso.
- Música desde el frame 0, continua por acto; voz +6/+9 dB sobre la cama en
  vlog, +17 dB en reflexión. Golpe/whoosh en ~1 de cada 3 cortes, no en todos.
- Texto = evento: entra en el frame del onset o con el corte, sale con un
  corte, 1–3 palabras. Estilos y medidas solo de `assets/preset.json`
  (Helvetica Neue Bold/Bold Italic con tracking negativo, SF Pro Rounded para
  cifras). Nada de cajas detrás del texto ni fuentes improvisadas.
- Zoom con intención (graficos.md): `corte` alternado en saltos de la misma
  toma, `golpe` en énfasis, `salida` antes de cambiar de escena.
- Vídeo y audio del mismo clip y rango; nunca voz de una toma sobre labios de
  otra. No regenerar ni sintetizar la voz de nadie.
- **Marcas = logo, nunca la palabra escrita** (ChatGPT, Claude, Grok, Shopify…): estilo `firma_logos`
  con los PNG de `assets/logos/`; si falta uno, añadirlo (ver su LEEME). En subtítulos, cortar la
  frase para no escribir el nombre encima del logo.
- Personas de fuera del equipo (jurado, mentores, público): marcar en la
  escaleta los planos donde se les ve u oye claramente para que el editor
  confirme permiso antes de publicar.
- Loudness final −14 LUFS, pico ≤ −1 dBTP (el borrador aplica loudnorm de una
  pasada: comprobar y repetir si se desvía > 1 LU).
- No publicar ni subir nada. Música y SFX solo de la biblioteca con licencia:
  `~/.local/share/video-tools/biblioteca/` (`musica/<estilo>/`, `sfx/<tipo>/`,
  cada archivo registrado en `licencias.json`: Mixkit Free License, uso en
  vídeos de YouTube monetizados, sin atribución). Si el editor baja temas de la
  Biblioteca de audio de YouTube, van en `musica/youtube/`; los que piden
  atribución se anotan en `licencias.json` y su crédito va a la descripción.
  Nunca usar audio de otras fuentes. Guardar en `PROY/creditos.md` qué
  temas y efectos se usaron. Para ampliar: `PY scripts/biblioteca.py --añadir CAT TIPO N`
  (actualiza `assets/biblioteca.json`, que viaja por git a los demás Macs).
  Audio con licencia abierta: `PY scripts/openverse.py buscar …` (solo CC0, PDM y CC BY).
- Música: elegir tema por acto según energía (llegada/tensión → cinematic o
  electronic, trabajo → lo-fi/chill, victoria → upbeat/happy, reflexión →
  acoustic/piano). Escuchar el arranque de cada tema antes de fijarlo.

## Modo un prompt

Si el editor pide «edita esto» sin más: seguir todo el flujo sin pararse salvo en la
escaleta (salvo que diga «sin preguntar»), tomar todas las decisiones con `estilo.md`,
`graficos.md` y `aprendizajes.md`, entregar timeline + borrador + escaleta + lista de
decisiones dudosas (para que corrija rápido). Cada corrección acerca la skill a no
necesitar ninguna.

## Aprender (obligatorio)

La skill mejora con cada vídeo. Hay dos fuentes:

1. **Corrección en la conversación** («los textos son muy pequeños», «corta antes»,
   «no pongas zoom aquí»): arreglar el vídeo actual Y generalizar:
   - ¿Es de este vídeo o un patrón? Si dudas, preguntar una vez.
   - Escribir la regla medible en el archivo que la ejecuta (`assets/preset.json` para
     medidas, `references/*.md` para criterios, `scripts/` si es mecánica).
   - Añadir entrada en `references/aprendizajes.md` (fecha, quién, corrección, regla,
     archivos, evidencia).
2. **Correcciones hechas en DaVinci**: pedir al editor que exporte la timeline pulida
   (File › Export › Timeline… › FCP 7 XML V5) y ejecutar
   `PY scripts/comparar.py PROY/salida/timeline.xml PULIDA.xml --out PROY/aprendizaje/AAAA-MM-DD-diff.md`.
   Leer el informe, separar ajustes puntuales de patrones (p. ej. recorta 4–6 frames de
   cabeza en todos los planos → subir el aire de entrada; borra todas las `nota` →
   usarlas menos) y aplicar como en 1. Repetido en 2+ vídeos = regla firme.

### Guardar lo aprendido (sin pedir permiso)

La skill vive en un repo de git propio (`git -C <carpeta de la skill> remote -v`). Al terminar
de aprender, **guárdalo tú mismo**, sin esperar a que el editor lo pida:

```bash
cd <carpeta de la skill>
git pull --rebase --autostash      # por si otro editor ha subido algo
git add -A && git commit -m "aprende: <regla en pocas palabras>"
git push
```

Luego dile al editor en una línea qué regla nueva ha quedado y que puede deshacerla con
`git revert`. Si el push falla (sin permisos de escritura o sin red), deja el commit hecho
en local y avísale. Si el editor no tiene permiso de escritura en el repo, en vez de
hacer push abre una pull request (`gh pr create`) y avísale.
Nunca subas brutos, transcripciones, proyectos ni nada de la carpeta de trabajo: solo
archivos de la skill. Antes del commit, `git status` debe mostrar solo `SKILL.md`,
`references/`, `assets/` o `scripts/`.

Nunca borrar una regla anterior sin decir por qué; si dos editores quieren cosas
distintas, guardar ambas como preferencia por autor (`autor` en config.json).
