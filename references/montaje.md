# Montaje · de horas de bruto a una historia

El trabajo caro de un vlog no es el efecto: es ver todo el bruto, decidir qué
historia cuenta y quedarse con el 5–10 %. Eso es lo que hace esta skill.

## 1. Ingesta (`scripts/ingesta.py`)

`ingesta.py CARPETA_BRUTOS --proyecto DIR` hace, por clip:
- ffprobe (duración, fps, resolución, rotación, HDR, audio).
- Fecha y hora real de grabación (metadato QuickTime del iPhone; si falta,
  fecha del archivo). **El orden cronológico es el esqueleto del vlog.**
- Transcripción con palabras y tiempos (mlx-whisper large-v3-turbo, español).
- Medidas: % de voz, volumen, clipping, si el clip es recurso (sin voz).
- Hoja de 12 fotogramas por clip para verlo sin abrirlo.

Salida: `inventario.json`, `transcripciones/<clip>.json`, `hojas/<clip>.jpg`.
No convierte ni copia los originales.

## 2. Escaleta (lo hace Claude leyendo, no un script)

Leer todas las transcripciones en orden cronológico y las hojas. Escribir
`escaleta.md`:
1. **Qué pasó**: línea de tiempo real con hora, clip y una frase por momento.
2. **Historia**: pregunta central (¿ganamos?, ¿llegamos a tiempo?) y tensión.
   Elegir el gancho (ver `estilo.md`: lista, cold open o superlativo).
3. **Actos** con su rótulo de tiempo: llegada → arranque → bloque → crisis →
   giro → pitch → veredicto → cierre.
4. **Selección por momento**: clip, rango, por qué. Marcar tomas repetidas y
   quedarse con la mejor (frase completa > energía > técnica > variedad).
5. **Huecos**: lo que la historia necesita y no está grabado → frase para el
   storytime/voz en off, o pedir el plano al editor.

**El gancho se monta al final**, con el mejor momento ya conocido (el veredicto,
la crisis). Ej.: abrir con el jurado deliberando o la cara al oír el resultado,
cortar a "48 horas antes" y arrancar.

Mostrar la escaleta al editor antes de montar: es la decisión editorial cara.

## 3. EDL (`edl.json`)

Una lista ordenada de piezas con reloj explícito a 30 fps:

```json
{"fps": 30, "resolucion": [3840, 2160], "titulo": "startcamp-48h",
 "pistas": {
  "v1": [{"clip": "IMG_0412.MOV", "in": 12.40, "out": 19.85, "nota": "llegada"}],
  "v2": [{"grafico": "rotulos/hora-sab-manana.png", "at": 0.0, "dur": 2.5}],
  "a2": [{"musica": "musica/tema1.mp3", "at": 0.0, "dur": 140.0, "gain_db": -9}],
  "a3": [{"sfx": "sfx/whoosh.wav", "at": 7.45}]
 },
 "marcadores": [{"at": 0.0, "nombre": "GANCHO", "color": "red"}]}
```

`in/out` en segundos del clip original. `at` es tiempo en la línea de tiempo
final. Las piezas de v1 se colocan seguidas; v2/a2/a3 se posicionan con `at`.

Reglas de corte:
- **Medido en 28 vídeos (scripts/analizar_sync.py, 03-11-2026): cuando alguien habla,
  NINGUNO corta al ritmo** (cortes en beat ≈ azar, lift 0,95–1,1). Se corta por la voz:
  fin de frase, pausa, gesto. La música es una cama continua.
- **Montajes sin voz (recursos, backstory en off, transiciones de día) sí van al
  ritmo**: Hurtaldo ep. 2 lift 2,0, Santi y Sergi en sus secuencias de recursos 1,4–1,7.
  Para esos tramos: `PY scripts/ritmo.py MUSICA --cada 2` da los puntos de corte; cada
  recurso dura 2 o 4 beats y el primer corte cae en un tiempo fuerte.
- Los cambios de tema musical casi nunca coinciden con un corte de plano (≤ 7 %): el
  tema cambia por acto o bajo un rótulo/fundido, no en mitad de una frase.
- Golpe/whoosh en ~10–20 % de los cortes (Sergi/Hurtaldo los que más), siempre en
  entrada de rótulo, cambio de sitio o remate.
- Quitar arranques ("vale, grabando"), repeticiones y esperas. Mantener
  respiraciones y remates. Cortar en límite de palabra con 0,08–0,15 s de aire.
- J-cut: la voz del siguiente plano entra 0,2–0,5 s antes de su imagen cuando
  cambia de escena.
- Recursos de 1,5–4 s; storytime en tramos de 6–15 s con insertos encima.
- Primer minuto más denso; no perseguir un número de cortes.

## 4. Gráficos (`scripts/rotulos.py`)

Genera PNG transparentes 4K del estilo de `estilo.md`: rótulo grande, cursiva de
tiempo/estado, hora, lista apilada (un PNG por estado), cifra con brillo, tarjeta
blanca con texto, subtítulo pequeño. Van en v2 de la EDL. Resolve los importa
como imágenes; el editor puede sustituirlos por Text+ si quiere animarlos.

## 5. Salidas (`scripts/exportar.py`)

- `timeline.xml` (XML de FCP7, **el que se importa en Resolve**): cortes, V2 con
  gráficos, A1 diálogo, A2 música, A3 SFX, niveles de audio y marcadores.
  También `timeline-fcpx.fcpxml` y `timeline.otio` como alternativas.
- `borrador.mp4`: render rápido 1080p con ffmpeg para revisar sin Resolve.
- `escaleta.md` y `edl.json` como fuente de verdad.

## 6. Revisión antes de entregar

Ver el borrador entero. Comprobar: gancho entendible sin contexto en 20 s, cada
acto con rótulo de tiempo, sin palabras cortadas, música sin cortes raros, voz
siempre por encima de la música, último plano limpio. Medir loudness:
objetivo −14 LUFS integrado, pico ≤ −1 dBTP.
