# Aprendizajes · lo que la skill ha aprendido de Álvaro y Ángel

Leer ENTERO antes de editar. Cada entrada es una corrección real convertida en regla.
Si una regla de aquí choca con otro archivo, manda la más reciente; si dos editores
piden lo contrario, preguntar y anotar la decisión (o separar por autor/formato).

Formato de cada entrada:
```
## AAAA-MM-DD · quién · tema
- Corrección: lo que dijo o cambió (cita breve o cifra del diff).
- Regla: qué hacer a partir de ahora, medible.
- Cambiado en: archivo(s) donde ya se aplica.
- Evidencia: proyecto / informe de comparar.py.
```

## 2026-11-03 · Álvaro · los textos no pueden ser básicos
- Corrección: «poner dos textos básicos lo puede hacer cualquiera», no se parecían a Santi/Villegas/Nil.
- Regla: solo estilos medidos de `preset.json` (Helvetica Neue Bold/BoldItalic con tracking
  negativo, SF Rounded en cifras), tamaños grandes (lista 108 px, golpe 230 px a 1080p),
  entrada en el frame del onset, texto detrás del sujeto cuando cruza a la persona.
- Cambiado en: `assets/preset.json`, `scripts/graficos.py`, `references/graficos.md`.
- Evidencia: `proyectos/demo-estilo` (aprobado: «me mola la prueba»).

## 2026-11-03 · Álvaro · el audio no se oía en DaVinci
- Corrección: el diálogo no sonaba tras importar.
- Regla: timeline FCP7 escrito por `exportar.py` (clipitems de audio con `sourcetrack` y
  `link`); comprobar en Resolve que A1 muestra forma de onda antes de entregar.
- Cambiado en: `scripts/exportar.py › xmeml`, `references/davinci.md`.

## 2026-11-03 · Álvaro · máscaras desplazadas
- Corrección: el hueco del texto detrás no coincidía con la cabeza.
- Regla: máscara por instante real del bruto (fps del bruto), filtro guiado en bordes;
  revisar siempre sobre el borrador con zoom aplicado.
- Cambiado en: `scripts/graficos.py › mascaras`, `references/graficos.md`.

## 2026-11-03 · técnico · cosas de Resolve que rompen la importación
- Regla: sin proyecto abierto, Import › Timeline está desactivado (todo sale gris);
  imágenes con nombre acabado en número = secuencia offline; la versión App Store solo
  lee carpetas en Media Storage; Resolve no exporta marcadores en FCP7 XML.
- Cambiado en: `references/davinci.md`, `scripts/rotulos.py`, `scripts/comparar.py`.

## 2026-11-09 · Álvaro · vlog StartCamp (v1 → v2)
- Corrección: «si pones primero la presentación no tienes el storytelling desde que me levanto»; quiere el orden de grabación, como los canales de referencia, y arrancar con el despertar (habitación a oscuras, se enciende la luz, corte a «buenos días») con la hora gigante.
- Regla: el esqueleto es la hora de grabación (ya lo decía `montaje.md`); no reordenar por tema salvo el avance (≤ 20 s). Recursos (calle, comida, metro) **intercalados encima de lo hablado** (V2), nunca en ristra. Muchos más cortes: quitar silencios > 0,4 s y muletillas; no cortar la frase de otra persona.
- Regla: textos que no tapen al sujeto («organizo» al lado, no detrás) y cifras clave grandes (48 h a 430 px). Subtítulos en todo lo hablado, también en conversaciones de fondo.
- Regla: nada de sonidos de Apple (alarma del iPhone): derechos. Usar la biblioteca (marimba de Mixkit).
- Técnico: Blackmagic Cam (iPhone) escribe rotación −90 aunque se grabe en horizontal; detectar la orientación real por caras (Vision) y normalizar sin la marca (`-display_rotation 0` o 180).
- Pendiente de llevar a scripts: cortes automáticos, estabilización (OpenCV), recursos en V2, contador «PITCH EN», estilos de Rubén Holg (flecha, dato, laterales). Hoy viven en `proyectos/startcamp-2026/proyecto/`.
- Evidencia: `proyectos/startcamp-2026/proyecto/` (timelines v1 y v2 en Resolve).

## Pendiente de confirmar con el editor
- Los cortes del demo «se podrían ajustar»: medir con `comparar.py` en el primer vídeo real.

## 2026-11-09 · Álvaro · «se ve peor» tras los primeros clips (StartCamp)
- Evidencia (exiftool, claves `Blackmagic-design*` de 60 clips en ~/Downloads/A001_*):
  primeros clips 1/60 · ISO 200 · 5600 K / tinte −4 (aprobados); viernes-sábado ISO fijo en
  34 con obturación automática 1/160–1/4000 (look de móvil); domingo ISO 40, balance auto
  3620–3820 K y tinte +10/+15.
- Regla: obturación fija 1/60 (180°) siempre; ISO manual 200 en interior (o auto con
  obturación fija si se mueve), nunca bloqueado al mínimo; balance manual, tinte 0.
- Al ingerir: leer `exiftool -Blackmagic-designShutterSpeed -Blackmagic-designCameraIso
  -Blackmagic-designCameraWhiteBalanceKelvin -Blackmagic-designCameraWhiteBalanceTint` de
  cada clip y avisar de obturación > 1/125 o balance distinto entre clips del mismo sitio;
  igualar color en edición y no usar esos planos en movimientos rápidos.

## 2026-12-08 · Álvaro · motion graphics «muy genéricos» → firma propia
- Corrección: tras el vlog de StartCamp, los gráficos «no me convencían porque eran muy genéricos»; hay que ir a un estilo nuestro.
- Regla: en los vídeos de Álvaro, estilos `firma_*` por defecto: Archivo (marca del canal), barra cobalto #2439FF bajo golpe y cifra, palabra clave en eléctrico #8593FF, pantallas sobre navy #0E1A3B con halo cobalto y grano. Se conservan la maquetación y los tiempos medidos en Santi, Villegas y Nil.
- Regla: las grabaciones de pantalla nunca van a pantalla completa. Van con `pantalla` (tarjeta + foco en lo que se dice, una por frase), encima del plano que habla.
- Cambiado en: `assets/preset.json` (fuentes, `firma_*`, `pantalla`, `firma`), `assets/fonts/archivo/`, `scripts/graficos.py` (`tipo`, `barra`, rutas relativas), `scripts/pantalla.py`, `references/graficos.md`, `references/estilo.md › Vídeo de lanzamiento`.
- Evidencia: `proyectos/o2a-lanzamiento` (primer vídeo con la firma; pendiente de su visto bueno).

## 2026-12-08 · técnico · cortes con Whisper antes de una pausa
- Hallazgo: mlx-whisper alarga el `e` de la última palabra antes de una pausa hasta la palabra siguiente («las» duraba 2,4 s). Cortar en `e + aire` deja silencios o mete el principio de la palabra siguiente.
- Regla: el final de un corte es el primer silencio de 120 ms tras la palabra, medido con la energía del audio (RMS de 10 ms, umbral = 2,2 × percentil 30), con tope en el inicio de la palabra siguiente. El inicio puede retroceder hasta 0,25 s si ya hay voz.
- Cambiado en: `proyectos/o2a-lanzamiento/proyecto/fuente/construir_edl.py` (funciones `fin_real` e `ini_real`). Pendiente de pasarlo a `scripts/` como utilidad común.

## 2026-12-08 · técnico · Blackmagic Cam otra vez −90 y obturación mala
- Clip `A001_12082041_C012`: horizontal con rotación −90; se normaliza con `ffmpeg -display_rotation 0 -i … -c copy` dentro de `brutos/`, sin recodificar. Así además vive en la carpeta de trabajo (sandbox de Resolve).
- Exif: 1/25 a 25 fps (debería ser 1/50), ISO 2339, 3160 K. Avisar en la escaleta y proponer reducción de ruido.

## 2026-12-08 · Álvaro · DaVinci no encontraba el bruto al importar
- Corrección: «no ha encontrado el clip del vídeo donde hablo yo». Los gráficos sí entraban.
- Causa: el clip de Blackmagic Cam lleva timecode de cámara (20:41:38:00 a 25 fps), y `timeline.xml` declaraba todos los archivos a 30 fps con TC 00:00:00:00. Resolve empareja por timecode y no lo encontraba.
- Regla: al meter un bruto en `brutos/`, quitarle el timecode (`-write_tmcd 0 -map_metadata -1`, sin recodificar). `exportar.py` escribe en cada `<file>` los fps reales del archivo.
- Cambiado en: `scripts/exportar.py › xmeml.rate/file_el`. Pendiente: que `ingesta.py` avise del timecode y lo quite él.

## 2026-12-08 · Álvaro · «el color no es el del móvil» y «las pantallas de Grok tienen ruido»
- Causa 1: el borrador salía en yuv444p10le sin etiquetas de color (por el overlay de ProRes 4444), y los gráficos y las pantallas pasaban de RGB a YUV con la matriz por defecto (601), también sin etiquetas. Cada reproductor pintaba un color distinto.
- Regla: todo sale en Rec.709 etiquetado: `scale=out_color_matrix=bt709:out_range=tv,setparams=…bt709` en gráficos y pantallas, y `format=yuv420p,setparams=…` en los tramos y en la salida del borrador. Comprobar con ffprobe que `color_primaries=bt709` antes de entregar.
- Causa 2: el grano de la firma caía también sobre la captura y parecía ruido de cámara. Regla: grano solo en el fondo navy (0,02), nunca sobre la captura.
- Toma oscura y cálida (3160 K, ISO 2339): corrección suave horneada en la copia de `brutos/` (`colorchannelmixer rr .95 bb 1.03, eq gamma 1.16 contraste 1.07 saturación 1.12`), además de un .cube igual para Resolve. Al bajar a 1080p la reducción de ruido no aportaba nada.
- Cambiado en: `scripts/exportar.py`, `scripts/graficos.py`, `scripts/pantalla.py`, `assets/preset.json › pantalla.grano`.

## 2026-12-08 · Álvaro · siempre dentro de DaVinci, marcas con logo, más gráficos y subtítulos
- Corrección 1: «que use el CLI de DaVinci o lo que sea para importar automáticamente la timeline». Resolve gratis 21.2.1 sigue sin scripting (`scriptapp` → None). Regla: `exportar.py` llama al final a `resolve_importar.py` (AppleScript: abre Resolve, crea proyecto si no hay, File › Import › Timeline, ⌘⇧G con la ruta). Necesita el permiso de Accesibilidad una vez.
- Corrección 2: «cuando menciona ChatGPT, Claude, Grok, en vez de las palabras, sus logos; siempre con logo». Regla: marca nombrada = `firma_logos` (PNG en `assets/logos/`, de Lobe Icons, MIT) en el onset de cada nombre, con un pop. Los subtítulos no repiten el nombre debajo.
- Corrección 3: «entre 0:00 y 0:29 salgo leyendo, literal». Regla: en el gancho y el problema, como mucho 3–4 s seguidos de plano a cámara sin gráfico. Rotar cifra → cinética → logos → lista → golpe → subtítulo.
- Corrección 4: «metemos pocos subtítulos». Regla: en vídeo de lanzamiento, `firma_sub` en todo lo hablado a cámara (pista V4), en frases de 2–5 palabras cortadas por puntuación o delante de un conector (de, que, y, por, en…), con la palabra clave en eléctrico.
- Corrección 5: en el panel se veía seleccionada la fila «La persona dijo que no» justo cuando el texto dice que confirmó. Regla: revisar las grabaciones de pantalla en busca de selecciones o clics que contradigan la frase, y usar solo los tramos limpios (`in` + `velocidad` baja), enfocando la fila que prueba lo que se dice.
- Corrección 6: una frase quitada por exactitud («es un plugin que se instala…») la quiere en el vídeo. Regla: lo que diga el editor manda; recuperarla y dejar el aviso en la escaleta.
- Cambiado en: `scripts/resolve_importar.py`, `scripts/exportar.py` (`--sin-resolve`, `logos` en resolver_tiempos), `scripts/graficos.py` (estilo `logos`), `assets/preset.json › firma_logos`, `assets/logos/`, `SKILL.md`.

### 2026-12-08 · Álvaro · comprobar lo que dice el producto en el código de main, no en un doc de diseño
- Error: quité «es un plugin que se instala como cualquiera» porque `docs/diseno-producto.md` decía «plugin de WooCommerce: después». El plugin existía en main (`plugins/woocommerce`, v0.2.0) y en open2agents.com/descargas.
- Regla: antes de quitar o marcar como falsa una frase sobre el producto, mirar `git ls-tree origin/main`, la web pública y sus instrucciones (`/instalar.md`). Un doc de diseño puede estar viejo.


## 2026-12-08 · Álvaro · rostro intacto y continuidad en miniaturas
- Corrección: «todo tiene que ser yo al cien por cien», «no se puede modificar» ningún
  rostro; usar las imágenes y referencias anteriores y seguir el mismo estilo.
- Regla: tres variantes por vídeo con hipótesis distintas, rostro original protegido en
  composición, sin generación ni retoque facial; fondos generados por separado cuando
  se usen. Verificar contra el original y registrar fuente, referencia e hipótesis.
- Cambiado en: `SKILL.md`, `references/miniaturas.md`.
- Evidencia: petición directa de Álvaro en Codex; refuerza la regla previa de cara real.


## 2026-12-08 · Álvaro · referencias profesionales y rechazo de las tres de Open2Agents
- Corrección: las tres preparadas para Open2Agents no le gustan; «referencias anteriores»
  significa los profesionales estudiados, no esas tres. Pide guardar el análisis completo
  en la skill para mejorar calidad y rapidez.
- Regla: dirección fotográfica integrada de MigueZ, sin aspecto de cartel. La firma de
  motion graphics no obliga a poner bandas cobalto en miniaturas. Leer estudio e imágenes
  archivados antes de diseñar y registrar nuevas correcciones y resultados reales.
- Cambiado en: `references/miniaturas.md`, `references/miniaturas-profesionales/`,
  `assets/referencias/miniaturas-miguez/`, `SKILL.md`.
- Evidencia: aclaración directa de Álvaro; investigación de StartCamp recuperada íntegra,
  con inventarios históricos, seis tutoriales y cuatro referencias visuales.


## 2026-12-08 · técnico · capas faciales sin regeneración en Open2Agents
- Hallazgo: una extracción con Core Image puede cambiar los RGB por gestión de color.
- Regla: usar solo el alfa calculado y recuperar los RGB del original; comprobar igualdad
  en la región facial antes del escalado, sin confundir identidad con igualdad tras JPG.
- Evidencia: `proyectos/o2a-lanzamiento/proyecto/miniaturas/codex-v2/produccion.md`;
  tres recortes con diferencia máxima RGB 0 en la región interior de cara comprobada.
  Los finales se revisaron a 420 y 168 px. Son propuestas pendientes de Álvaro, sin test.
- Cambiado en: `references/miniaturas.md`.


## 2026-12-08 · Álvaro · fotos de sesión y estudio de Adrián Sáenz
- Corrección: «las fotos mías que has puesto no me convencen», hará varias fotos y quiere
  gestos concretos; no quiere que salgan del vídeo. Pide estudiar a Adrián Sáenz con el
  navegador y archivar todas las miniaturas, incluyendo detalle de sombras y acabado.
- Regla: fotos específicas por defecto; primero revisar neutral frontal y ambos giros,
  luego gestos naturales, presentación y escenas con portátil/tarjetas. Persona intacta.
- Archivo: 975 vídeos + 109 Shorts, 1.084 descargas únicas válidas, cero errores; 37 paneles
  recorridos y 13 casos ampliados. Computer Use para canal y contraste visual; extracción
  masiva con yt-dlp y HTTP. No equivale a disponer de PSD, CTR ni todas las versiones A/B.
- Regla: reutilizar estudio archivado. Distinguir observación, medición y receta propuesta;
  sombras de contacto, profundidad y recorte son funciones distintas. No atribuir al autor
  parámetros de Photoshop que no conocemos. Bandas de énfasis pueden existir sin convertir
  todo en el cartel genérico rechazado.
- Cambiado en: `SKILL.md`, `references/miniaturas.md`, `references/miniaturas-sesion-fotos.md`,
  `references/miniaturas-profesionales/indice.md`, `adrian-saenz.md`, manifiestos de casos y
  cobertura. Archivo visual local en `assets/referencias/adrian-saenz/2026-12-08/`.
- Evidencia: petición y captura de Álvaro; catálogo público archivado y revisión visual.


## 2026-12-09 · Álvaro · biblioteca de canales y uso de la skill
- Petición: archivar los canales abiertos, sumar YoSoyPlex y Nil Ojeda, aprender de cada
  referencia y usar esta skill en cada miniatura. Tercera pestaña: Fufi. Excluye TheGrefg.
- Evidencia: navegador Brave mediante Computer Use; catálogos públicos y originales
  descargados. Plex 699, Nil 986, Fufi 1.004: 2.689 válidas, cero errores.
- Alcance revisado: cuatro paneles por canal y tres originales ampliados por canal.
  Archivo completo obtenido no equivale a análisis individual de cada miniatura.
- Regla: seleccionar referencias según historia, abrir originales, documentar IDs,
  sombras/contactos/luz/bordes y reutilizar el estudio. Identidad y fotos de sesión intactas.
- Cambiado en: SKILL.md (modalidad solo miniaturas), índice profesional, estudio comparado,
  manifiesto y script reutilizable. Galerías locales; imágenes de terceros fuera de git.

### 2026-12-09 · Claude (revisando la prueba de Zara) · `velocidad` de `pantalla` iba al revés
- Error: `pantalla.py` decodificaba a `fps=FPS*vel`, así que `velocidad: 0.5` aceleraba al doble y `2` iba a cámara lenta. Los valores pequeños del panel de LOMA (0,13–0,3), que tenían que estirar tramos limpios, recorrían en realidad 10–30 s de grabación.
- Regla: decodificar a `FPS/vel` (arreglado; caché `pantalla-v3-vel`). `velocidad` < 1 = más lento, como dice la cabecera.
- Comprobación: medir el brillo del gráfico renderizado contra el bruto en un cambio de página conocido (un fundido a blanco) y ver que el segundo coincide.

### 2026-12-09 · Claude · grabaciones de pantalla del Mac (⌘⇧5): pasarlas antes a 30 fps constantes
- Las grabaciones de ⌘⇧5 son de 120 fps variables. Para que `in`/`velocidad` de `pantalla` caigan donde toca: `ffmpeg -i grab.mov -vf fps=30,format=yuv420p -c:v hevc_videotoolbox -b:v 40M -tag:v hvc1 -an grab-30.mov` (la copia queda unos 0,2 s retrasada: medir en un corte).
- Antes de montar, revisar la grabación entera: puede haber llamadas, chats o pestañas privadas (en esta salía una llamada de Discord en los primeros 12 s). Nunca usar esos tramos.

### 2026-12-09 · Álvaro · voz en off grabada aparte sobre una grabación de pantalla
- Patrón que ha funcionado: el editor narra varias veces mirando el clip ya cortado, con el móvil en el mismo sitio de la toma a cámara. Se eligen las mejores frases de todas las tomas (no tiene por qué ser una toma entera), se cortan por energía (RMS) y la imagen se ajusta a la voz con `velocidad`, no al revés.
- La voz va en V1 como un clip de vídeo negro con el audio (sin timecode) y la `pantalla` encima. Diferencia de volumen con la toma a cámara: medir con loudnorm y compensar con `gain_db` en el plano (aquí −0,7 dB).
