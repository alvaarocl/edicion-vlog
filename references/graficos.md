# Gráficos, zooms y sonido · cómo se dirige cada frase

Medido fotograma a fotograma el 03-11-2026 sobre 1080p (ver
`assets/preset.json`). Esto es lo que separa la edición de "poner dos textos".

## Regla de oro: el texto es un evento, no un adorno

1. **Entra en el frame exacto del onset** de la palabra que representa (Santi y
   Villegas: 0 frames de animación, aparece completo) o **con el corte** de plano
   ("SIN HOTEL" entra en el mismo frame que el plano nuevo). Nunca antes de oírse.
2. **Sale con un corte** (fin del plano o del gráfico siguiente), no con fundido.
3. **Cada texto dice lo que se oye o lo que no se ve** (cifra, lugar, hora, lista),
   en 1–3 palabras. Si el texto repite literalmente una frase larga, es subtítulo.
4. **Sonido unido al evento**: pop seco en cada línea de lista, whoosh en cambio de
   escena, impacto grave en el golpe gigante. ~1 de cada 3 cortes, no todos.
5. **Anclar tiempos a la palabra del bruto**: en la EDL usar `[plano, s_del_bruto]`
   (tomado de `transcripciones/*.json › palabras[].s`), `{"ini": plano}` o
   `{"fin": plano}`. Nunca escribir segundos absolutos a mano: cada corte se
   redondea a frame y el texto se desplaza 1–2 frames.

## Estilos (`"graficos"` en la EDL → clips ProRes 4444 en V2)

| estilo | Quién | Medidas a 1080p | Cuándo usarlo | Colocación |
|---|---|---|---|---|
| `lista` | Santi | Helvetica Neue Bold 108 px, tracking −3 %, interlínea 1,22, líneas centradas, sombra suave | Enumerar lo que está en juego o lo que pasó ("2 exámenes / preparar charla / grabar 3 vídeos") | Bloque arriba a la derecha (centro x 76 %, y 8 %), en el aire libre del encuadre; cada línea en su onset |
| `estado` | Santi | HN Bold Italic 150 px, −4,5 % | Reloj/cuenta atrás o estado ("7 días restantes", "quedan 31 h") | Centro del plano recurso, entra con el corte del recurso |
| `golpe` | Santi | HN Bold MAYÚSCULAS 230 px, −3 % | 1–3 palabras de remate ("SIN HOTEL", "HACE 10 DÍAS"); máximo 2–3 por vídeo | Tercio inferior, puede tapar parte del sujeto (va delante); con impacto grave |
| `nota` | Santi | HN Bold Italic 62 px, interlínea 0,92, 2 líneas | Aclaración lateral pequeña ("24h para empezar", "martes de hoy") | Lateral libre (x 89 %, y 72 %), sin competir con la cara |
| `cinetica` | Villegas | HN Bold minúscula 470 px, tracking −6,5 %, **detrás del sujeto** | La idea central del vídeo dicha palabra a palabra; nombre propio en la presentación. 1–2 veces por vídeo | Gigante a la altura del pecho/cabeza, el cuerpo la tapa; palabras largas bajar `px` (300) |
| `doc` | Villegas | HN Bold 50 px, −3 %, se apila palabra a palabra | Momento serio/documental, título de capítulo | Abajo-izquierda sobre fondo oscuro |
| `cifra` | Nil | SF Pro Rounded Bold 265 px, −2 %, **detrás de la cabeza**, entrada `nil4` (4 frames: opacidad 35→100 %, escala 106→100 %) | Cifra o dato que impresiona ("200.000.000 €", "1.000.000 $", "3 exámenes") | Arriba, de lado a lado; la cabeza la tapa en parte |
| `sub` | Nil | HN Bold Italic 58 px, trazo negro 5 px + sombra dura, palabra clave **amarilla #FFE000** | Tramos clave hablados a cámara (no todo el vídeo); frases de 2–5 palabras por sintaxis | Centro, y 90 %; la palabra clave en amarillo |

Campos: `t` (inicio), `fin`, `texto`, `lineas: [[texto, t]]`, `palabras: [[texto, t, x, y,
"limpia"?]]`, `frases: [[texto, t, palabra_amarilla?]]`. Cualquier medida del estilo
(`x`, `y`, `px`, `track`, `detras`, `color`) se puede sobrescribir por gráfico.

## Texto detrás del sujeto

`detras: true` (por defecto en `cinetica` y `cifra`) recorta el texto con la máscara
de persona de Apple Vision (`~/.local/share/video-tools/matte`, compilado de
`scripts/matte.swift`), **aplicando el mismo zoom del plano en Resolve** para que
encaje. Requisitos: persona clara en el encuadre y el texto cruzándose con ella
(si la tapa entera, no se lee: mover `y` o reducir `px`).

Corregido el 03-11 (fallo visto en revisión: hueco desplazado de la cabeza):
- La máscara de cada frame de la línea de tiempo se toma del **instante real del
  bruto** (`round(t × fps_del_bruto)`), no del índice: brutos a 25/29,97/60 fps en
  línea de 30 desplazaban el hueco al moverse el sujeto.
- Bordes: filtro guiado sobre la imagen (radio 8 px a 1080p, eps 1e-3) y curva
  (m − 0,12)/0,76. Sin esto el borde de Vision sale blando y escalonado.
- Revisar sobre el **borrador** (lleva el zoom), nunca componiendo sobre el bruto.
- Límite conocido: manos muy rápidas con desenfoque dejan un halo leve.

## Zooms (`"zoom"` por plano en v1 → keyframes de Basic Motion en Resolve)

| preset | Medido | Úsalo |
|---|---|---|
| `golpe` | Nil/Villegas: 100→112,5 % en 5 frames, luego +3 %/s | Arranque de una frase con énfasis, entrada de subtítulos clave |
| `empuje` | Nil: 100→120 % casi lineal en ~1 s y se queda | Revelación, cifra, "y entonces…" |
| `acercamiento` | 100→107 % durante todo el plano | Habla a cámara larga (gancho, storytime) para que no esté muerto |
| `salida` | Villegas: últimos 4 frames 100→125 % acelerando | Último plano antes de cambiar de escena (corte en movimiento) |
| `corte` | 115 % fijo | **Saltos de la misma toma**: alternar 100 % / 115 % entre cortes consecutivos para disimular el salto |

Santi casi no usa zoom digital (cámara en mano y planos fijos): en vlog puro, 1 zoom
cada 20–40 s; en ganchos y reflexiones tipo Nil/Villegas, cada 2–4 s.

## Ritmo de una secuencia tipo (gancho)

plano habla (`acercamiento`) + `cinetica` del nombre/idea → salto con `corte` +
`cifra` en la palabra clave + whoosh suave → recurso con `estado` + whoosh →
habla con `golpe` de zoom + `sub` con palabra amarilla → `lista` con pops →
remate con `golpe` de texto + impacto grave + zoom `salida`.
Ejemplo completo y probado: `proyectos/demo-estilo/proyecto/edl.json`.

## Comprobar antes de entregar

- Hoja de fotogramas en cada entrada de texto (frame del onset y el anterior).
- Ningún texto 1 frame antes/después del corte (comparar `n_at` en timeline.xml).
- `detras`: revisar pelo, manos y bordes en 3 frames repartidos.
- Legible en móvil: nada por debajo de 50 px a 1080p salvo subtítulo.

## Firma de Álvaro · estilos propios (08-12-2026)

Corrección de Álvaro tras el vlog de StartCamp: «los motion graphics eran muy genéricos».
Se mantienen la **maquetación, los tiempos y las entradas** medidos en Santi, Villegas y Nil
(son los que funcionan), pero el **aspecto** pasa a ser el de su marca (banner del canal y Portfolio):

| Elemento | Valor |
|---|---|
| Tipografía | **Archivo** variable (`assets/fonts/archivo/`, OFL): Black en golpes y cifras, ExtraBold en listas, Bold en subtítulos, Black Italic en estados |
| Acento | **cobalto `#2439FF`** como barra bajo el golpe y la cifra (`barra` en preset) |
| Palabra clave | **eléctrico `#8593FF`** en `firma_sub` (el cobalto puro no se lee sobre un plano oscuro) |
| Fondo de pantallas | **navy `#0E1A3B`** + halo cobalto arriba a la izquierda + grano de película |

Estilos: `firma_cifra`, `firma_golpe`, `firma_lista`, `firma_estado`, `firma_sub`,
`firma_cinetica` (campo `tipo` en preset = estilo base cuya maquetación reutiliza).
**En los vídeos de Álvaro, usar `firma_*` por defecto**; los de Helvetica quedan para otros
editores o si él lo pide.

### `pantalla`: grabación de pantalla en tarjeta (scripts/pantalla.py)

Una grabación de pantalla a pantalla completa no se lee en el móvil. `pantalla` la mete en
una tarjeta redondeada (86 % del ancho, radio 22 px, sombra) sobre el fondo de la firma, con
una píldora cobalto con el nombre de la app (`etiqueta`) y un **acercamiento suave a lo que
se está contando** (`foco`: `[[t_rel, cx, cy, zoom]]`, suavizado). Va en V2 encima del plano
que habla: la voz sigue siendo la del plano. Una pantalla por frase, y `in` en el instante
de la grabación que corresponde a lo que se dice; `velocidad` > 1 para acortar esperas.
Zoom 1,6–2,3 para leer un chat o un panel a 1080p; cambiar de foco a la vez que la palabra.
