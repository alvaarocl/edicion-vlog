# Adrián Sáenz · estudio de miniaturas · 08-12-2026

## Alcance, fuentes y reutilización

Petición de Álvaro: incorporar a Adrián Sáenz como referencia, archivar todas las miniaturas
públicas y estudiar también el acabado; las fotos usadas en las propuestas de Open2Agents
no le convencen y hará una sesión específica. No volver a usar por defecto caras del vídeo.

Canal verificado: [@AdrianSaenz](https://www.youtube.com/@AdrianSaenz/videos), ID
`UCVt4ugq2txl_szlXAO7B3-g`. Se verificaron con Computer Use en Brave el canal, la parrilla
reciente, el orden «Más antiguos» y la entrada a Shorts. La extracción masiva de metadatos
se hizo con yt-dlp y las descargas con HTTP: no se afirma haber guardado manualmente cada
imagen desde la interfaz. El primer y último vídeo del inventario coinciden con la UI.

**Archivo: 975 vídeos + 109 Shorts = 1.084 imágenes únicas, 1.084 descargas válidas, 0 errores.**
1.078 a 1280×720; cinco a 480×270; una a 405×608. Se conserva la resolución recibida.
37 paneles recorridos visualmente en esta sesión; 13 imágenes ampliadas individualmente
para estudiar el acabado. Esto es un barrido de todo el catálogo y una lectura detallada
de casos, no una inspección píxel a píxel individual de las 1.084 imágenes.

- [Galería local con buscador](../../assets/referencias/adrian-saenz/2026-12-08/index.html).
- [Inventario completo](../../assets/referencias/adrian-saenz/2026-12-08/inventario.json):
  ID, título, URL de vídeo e imagen, resolución, hash SHA-256, bytes y métricas por imagen.
- [Paneles 001–037](../../assets/referencias/adrian-saenz/2026-12-08/paneles/001.jpg),
  imágenes originales en `../../assets/referencias/adrian-saenz/2026-12-08/miniaturas/`.
- [Cobertura y métricas](adrian-saenz-cobertura.json), [13 casos](adrian-saenz-casos.json).
- Copia de trabajo: `/Users/alvarocarpintero/Proyectos/Contenido/referencias/adrian-saenz/2026-12-08/`.
- Captura aportada por Álvaro: `captura-aportada.png` dentro del archivo local.

Las imágenes quedan como material local de estudio en `assets/referencias/`, excluido por
el `.gitignore` de la skill. El análisis y los manifiestos pequeños sí viajan por git.
Si falta el archivo visual en otro Mac, recuperar desde la copia de trabajo o reconstruir
el inventario con `archivar.py`; no afirmar que se han abierto imágenes no disponibles.

### Límites de la evidencia

- «Todas» significa las miniaturas públicas actuales devueltas por Vídeos y Shorts en
  esta captura. No incluye vídeos privados, borrados, otras cuentas ni versiones antiguas
  de miniaturas y tests A/B que el canal no expone.
- La captura de Álvaro muestra en Montse una casa sostenida por una mano; la descarga
  muestra una burbuja con un edificio. Se conservan ambas evidencias. No sabemos si la
  diferencia viene de prueba, actualización o caché.
- El orden de publicación no fecha el diseño de la miniatura: los vídeos antiguos pueden
  tener títulos o miniaturas actualizados. No convertir la secuencia en una cronología
  demostrada de cambios de diseño.
- No se conocen PSD, autoría de cada montaje, fuentes exactas, parámetros de luz, opacidad
  de capas ni CTR. Las visitas públicas no prueban qué detalle causó el rendimiento.
- Las cifras financieras de las referencias no se trasladan a Álvaro ni se verifican aquí.
  Estudiar su jerarquía gráfica no acredita esas cifras.

## Resultado aplicable

La cara funciona como ancla constante y los recursos explican el tema. En muchos ejemplos
el gesto es neutro, la boca cerrada y la mirada directa: **la claridad de los ojos, la escala
y la luz hacen más trabajo que una expresión exagerada**. Las manos se usan cuando sostienen
un objeto o dirigen la atención. El sistema admite fotografía integrada, gráficos, logos,
capturas grandes, titulares y fondos blancos: no existe una sola plantilla universal.

Para Open2Agents interesan especialmente: sujeto + dos marcas, sujeto + prueba real en
pantalla y sujeto + contraste bloqueo/permiso. El fondo no sustituye al concepto. Rehacer
los sujetos con fotos de la sesión, sin auriculares por defecto. Las propuestas `codex-v2`
son una prueba previa; sus fotos no están aprobadas.

## Familias observadas en el catálogo

| Familia | Composición y función | Ejemplos, índice de vídeos | Aplicación |
|---|---|---|---|
| Cara + concepto | Cara grande a un lado, logo/cifra al otro; mínimo ruido | 1, 7, 46, 66, 75 | Presentar el problema o la función |
| Mesa + producto | Torso, brazos, portátil o monitor; manos dan escala y contacto | 3, 5, 29, 35, 57 | Demo de compra, captura real legible |
| Cara + ecosistema | Cara central, 3–6 tarjetas en planos de profundidad | 4, 15, 20, 39 | Solo si cada tarjeta ayuda; simplificar para móvil |
| Comparación | Dos objetos, antes/después, rojo/verde, flecha | 12, 104, 112, 220 | Bloqueado frente a compra autorizada |
| Entrevista con metáfora | Dos caras laterales, escena central, frase inferior de dos niveles | 2, 6, 9, 18 | No simular un invitado o una entrevista inexistente |
| Entrevista con cita | Un invitado, fondo oscuro, frase blanca con una línea azul y flecha | 179, 182, 232, 247 | Solo si hay esa persona y esa cita real |
| Curso de serie | Misma pose, bloques de texto, duración, logo y borde de color | 85, 238, 260, 367 | Referencia de consistencia, no plantilla de lanzamiento |
| Experimento con prueba | Teléfono/resultado grande, persona, flecha, tiempo/cantidad | 237, 246, 317, 356 | Usar datos reales de la demo, no ingresos inventados |
| Reportaje/lifestyle | Lugar o producto real reconocible, presentador integrado | 110, 118, 121, 234 | Si el rodaje proporciona la escena |
| Cripto/urgencia | Rojo, fuego, gráficos, titulares grandes y gestos más intensos | 607, 617, 621 | No encaja por defecto con Open2Agents |
| Serie didáctica repetida | Mismo retrato, fondo y marca; cambia una pregunta | 773–786, 849–860 | Banco de retratos reutilizables con consistencia |
| Shorts | Verticales o portada horizontal del clip, subtítulos del vídeo | Shorts 1–109 | No trasladar sin adaptar al formato horizontal |

Estas familias se solapan. No se asigna a cada una un porcentaje no contado manualmente.

## Despiece del acabado: de fondo a primer plano

### 1. Historia, orden de lectura y espacio

Una miniatura debe permitir identificar persona, tema y tensión antes de leer detalles.
En GTA el logo y el bloque rojo identifican el asunto; en la de compra, la pantalla aporta
el resultado. Preguntar qué aporta el título fuera de la imagen: no duplicar todo el título.

El protagonista puede estar centrado o a un tercio; no fijar siempre a Álvaro a la derecha.
Los retratos laterales conservan espacio para un recurso dominante. En composiciones con
más elementos, el solape y la diferencia de nitidez establecen orden. Los bordes de la
pantalla, mesa y brazos forman líneas de dirección hacia cara y prueba.

Para bocetar a 1280×720: reservar aproximadamente un tercio o la mitad de anchura para el
sujeto, y comprobar que el rostro sigue reconocible a 168 px. Son puntos de partida, no
medidas universales del canal. No tapar los ojos, cortar los dedos por accidente o colocar
el dato clave donde lo cubre la duración de YouTube.

### 2. Foto, expresión y luz del sujeto

Se ven poros, pequeñas diferencias de tono, sombras bajo nariz y labio, mechones separados
y brillos pequeños en ojos: una cara nítida no exige borrar textura. En el retrato frontal
la nariz, mandíbula y pómulos conservan volumen. Ojos enfocados y un tono de piel separable
del fondo hacen que un gesto neutro funcione.

Hay iluminación relativamente frontal y suave en retratos; en escenas de portátil aparece
un acento frío desde abajo combinado con luz ambiente cálida. La imagen final no permite
saber cuántas luces se usaron. Para Álvaro esa relación se construye **en la captura**:
no regenerar ojos, piel, pelo, expresión ni iluminar el rostro mediante IA. Si la foto es
oscura o movida, repetirla; no reconstruir detalle para fingir nitidez.

### 3. Recorte y máscara

El pelo necesita transparencia parcial en el borde y mechones que no formen un casco.
La oreja, cuello y ropa deben mantener su continuidad. Un halo claro del fondo original
se nota contra fondo oscuro. No resolverlo comiéndose rizos ni pintando un contorno blanco.

La serie de Shopify muestra que el retrato y el recorte pueden reutilizarse; se cambia el
contenido lateral. En otras zonas del catálogo sí hay contornos blancos gruesos y efectos
más llamativos. Su presencia no obliga a aplicarlos: para la dirección de Álvaro, empezar
con borde natural y separación por fondo. Conservar máscara y RGB original por separado;
comprobar la cara contra la fuente antes de escalar.

### 4. Sombras: funciones distintas

| Sombra o transición | Qué se observa | Qué hacer en nuestro montaje |
|---|---|---|
| Propia de la cara | Nariz, pómulo, cuello; da volumen | Conservar la luz de la foto, no inventar otra cara |
| Contacto | Portátil/mesa, mano/tarjeta, brazo/mesa | Más compacta y oscura en el contacto, se suaviza al alejarse |
| Proyectada | Tarjetas y recursos elevados respecto al fondo | Desplazamiento y suavidad coherentes con altura y luz |
| Separación detrás del sujeto | Zona oscura suave detrás de hombro/cabeza | En capa detrás de la persona, nunca pintar sobre el rostro |
| Texto | Sombra corta o banda que garantiza contraste | Elegir una solución principal; evitar texto con múltiples efectos |
| Viñeta | Esquinas oscuras y caída periférica | Orienta el ojo; no oscurecer cara o prueba importante |
| Resplandor | Pantallas, iconos y gráficos de marca | Local, con fuente reconocible; no línea luminosa uniforme en todo el pelo |

No se puede extraer la opacidad original de una sombra mezclada con el fondo. Para
reproducir su función, estos son **ajustes nuestros para empezar**, no parámetros de Adrián:
texto a 1280×720, sombra negra de 2–5 px de desplazamiento y 4–10 px de suavidad, ajustando
la opacidad a lectura; tarjetas, sombra más ancha de 8–20 px según distancia; contacto,
1–4 px y poco desplazamiento. Revisar a 100 % y a 168 px. Si parece una pegatina, revisar
primero luz/perspectiva/escala antes de aumentar sombra. No aplicar todos los rangos a todo.

### 5. Profundidad, foco y material

En `63jULxIaH6E`, el icono naranja inferior izquierdo y el verde superior derecho aparecen
más desenfocados y parcialmente fuera de cuadro; las tarjetas detrás compiten menos que
la cara y los iconos principales. Esto construye varios planos sin una escena física única.

En `R9HLtrNlRj4`, la mesa, mano del ratón, teclado y monitor comparten perspectiva. Los logos
sostenidos por dedos tienen solape real: sin él parecerían objetos flotantes. Una pantalla
no debe tener el mismo desenfoque que la pared si es la prueba. El recurso secundario puede
perder detalle; el dato central y los ojos, no.

El fondo blanco no está prohibido: permite logo, gesto y flecha. El fondo oscuro tampoco
requiere un degradado navy. Elegir según contraste de ropa y recurso, no por una receta fija.

### 6. Tipografía y énfasis

Predominan grotescas gruesas, mayúsculas y pocos niveles de lectura en los casos recientes.
Hay también serif de marcas, letra manuscrita en pizarras, contornos y estilos de series.
No se identifica con certeza una familia de fuente desde el JPG.

Las bandas rojas/azules/verdes aíslan **una frase o palabra importante**, y no siempre son
un defecto. El rechazo de Álvaro era al acabado genérico de las propuestas, no una prueba
de que ninguna miniatura profesional use bandas. Mantener la preferencia por escena
integrada; tomar una banda solo cuando mejore la jerarquía del concepto elegido.

La altura de letra manda más que el número de palabras. En el caso GTA la línea roja mide
aproximadamente 130 px de alto en un lienzo de 720; la letra blanca tiene cerca de 90 px.
En la entrevista de Montse las dos líneas ocupan aproximadamente la franja y=500–670.
Son estimaciones de lectura visual, no medición del PSD. Ensayar titulares de 70–110 px
según longitud y comprobar el resultado a tamaño móvil. No encogerlos para meter todo.

### 7. Color, contraste y logos

GTA usa fondo violeta/rosa y rojo editorial; Claude suele aparecer con naranja; Shopify con
verde; las entrevistas recientes repiten azul en el segundo nivel. El acento se asocia a
un recurso/función. No convertir toda la piel a naranja para armonizar con Claude.

Diferenciar contraste local del rostro y contraste global: aumentar ambos indiscriminadamente
puede recortar luces y perder ropa. Para Álvaro, capturar piel legible y ajustar el fondo
a ella. No añadir retoque facial. Logos oficiales con bordes limpios y tamaño reconocible;
si se sostienen, fotografiar un soporte real con la mano y conservar dedos y oclusión.

### 8. Capturas, cifras y credibilidad

Las cifras dominan muchas referencias; las interfaces se simplifican o se amplían para
que una cifra o curva sea visible. No copiar los importes ni convertir una representación
gráfica en una captura de prueba falsa. En Open2Agents usar una captura real de la compra
confirmada, el permiso o el bloqueo, y distinguir cualquier ilustración de esa evidencia.
El 39 % requiere su contexto de estudio; no generalizarlo como cuota total de ventas.

### 9. Control en pequeño

Comprobar 1280, 400 y 168 px. Primero silueta y cara; segundo recurso; tercero texto.
Si logos, flechas y capturas forman un mosaico ilegible, retirar elementos antes de agrandar
todo. Una esquina borrosa o una palabra pequeña que ya no se lee no se convierte en un
segundo gancho. Revisar bordes al 100 %; juzgar la jerarquía en pequeño.

## Trece casos abiertos a tamaño completo

| ID / vídeo | Observación concreta | Transferencia a Open2Agents |
|---|---|---|
| [eSKtElOffVU](https://www.youtube.com/watch?v=eSKtElOffVU) · GTA | Retrato izquierdo ocupa casi toda la altura; ojos frontales; piel con textura. Logo sobre blanco de borde roto; rojo horizontal. Fondo violeta secundario. Sombra suave del recorte y oscuridad inferior dan separación sin contorno grueso. | Retrato frontal nítido + un logo/objeto dominante. No copiar la cara ni la composición literal. |
| [0sO6Kb10WKQ](https://www.youtube.com/watch?v=0sO6Kb10WKQ) · Montse | Dos caras en extremos mirando al interior; burbuja central con edificio y reflejos especulares. Dos líneas blancas, una en azul; degradado inferior negro detrás del texto. No hay un supuesto «filtro azul» en todas las caras. | Aprender el triángulo de atención, no fingir una entrevista. Registrar que la captura del usuario muestra otra metáfora. |
| [2drvLH-3o0Q](https://www.youtube.com/watch?v=2drvLH-3o0Q) · YouTube + Claude | Cabecera de marcas en y≈45–135; persona centrada y más pequeña que el retrato GTA. Pantalla de portátil en primer plano y luz fría sobre cuello/cara. Panel de cifra oscuro a la derecha; fondo de pantallas apagado. | Foto real sentado mirando el portátil, luz frontal controlada; una prueba verdadera, sin ingresos ilustrativos. |
| [63jULxIaH6E](https://www.youtube.com/watch?v=63jULxIaH6E) · tres negocios | Cara central al frente; recursos alternan tamaño y foco; naranja abajo-izquierda y verde arriba-derecha desenfocados y cortados. Portátil corta el torso por abajo. Tarjetas blancas sobre fondo oscuro y bordes redondeados. | Profundidad por planos; simplificar a uno o dos recursos para el lanzamiento. |
| [UXSxWVajMBg](https://www.youtube.com/watch?v=UXSxWVajMBg) · curso dropshipping | Persona a izquierda; pantalla casi frontal a derecha con manos rodeando bordes. Contacto de brazo y mano con mesa y ordenador. Blanco/verde de los rótulos por encima de la pantalla; sombras discretas bajo equipo. | Foto sentado con portátil real, dedos completos. Sustituir solo pantalla por captura real, manteniendo oclusiones. |
| [JWJY-csNUi8](https://www.youtube.com/watch?v=JWJY-csNUi8) · crisis | Caras grandes a ambos lados; metáfora central con toro, lluvia, humo y luces calientes contra gris. Texto inferior blanco/azul sobre sombra. El contexto es claramente dramático, no un panel analítico documental. | Aprender separación de planos, evitar dramatismo financiero ajeno al vídeo. |
| [UMYv-LFiIXw](https://www.youtube.com/watch?v=UMYv-LFiIXw) · app con Claude | Fondo claro cuadriculado, cifra enorme arriba-izquierda, flecha curva, tarjeta naranja sostenida. Mano en sien y ojos directos sin sorpresa exagerada. Casi sin sombra de texto; contraste negro/blanco suficiente. | Gesto pensativo con mano y soporte real; una cifra solo si está acreditada. |
| [DBdC5Y5vNuo](https://www.youtube.com/watch?v=DBdC5Y5vNuo) · Claude explicado | Frontal central, ambas manos sostienen dos bloques. Un bloque negro agrietado frente a otro blanco intacto. Fondo naranja con textura y viñeta; sombras propias de dedos y objetos. El contraste ya cuenta la comparación sin titular. | Dos tarjetas reales para bloqueo/permiso; no afirmar superioridad o daño de una marca que el vídeo no demuestra. |
| [0g8krWW4Of8](https://www.youtube.com/watch?v=0g8krWW4Of8) · comparación IA | Palamas abiertas a los lados, torso central; pizarra en fondo negro con tabla. Cabeza tapa parte de una columna. Titular inferior blanco y subrayado rojo irregular. Color de tiza distingue datos. | Foto con palmas abiertas y una comparación simple; no introducir tablas diminutas o cifras de ingresos. |
| [R9HLtrNlRj4](https://www.youtube.com/watch?v=R9HLtrNlRj4) · canal con Claude | Cámara elevada y oblicua, sujeto izquierdo y pantalla derecha en perspectiva. Dos tarjetas en mano cerca de cámara, mano contraria en ratón; luz cálida de mesa y pantalla fría. Sombras reales bajo teclado, mano y pie del monitor. | Mejor referencia de escena integrada para demo; requiere foto específica, no pegar torso frontal sobre cualquier mesa. |
| [qH7EUv1v4ng](https://www.youtube.com/watch?v=qH7EUv1v4ng) · Cowork | Retrato grande izquierdo, fondo casi blanco, diagrama naranja de una app hacia seis funciones. Nodos con relieve y sombras muy suaves; cabecera con banda naranja. Silueta solapa parte del diagrama, lo acerca al frente. | Mostrar una función clara del producto con dos o tres salidas; no copiar «trabaja solo» si requiere permiso. |
| [DRE8lqZoIn0](https://www.youtube.com/watch?v=DRE8lqZoIn0) · Shopify + Claude | Persona derecha y dos logos sostenidos con dedos. Barras verdes detrás del sujeto, importe a izquierda y fondo cálido oscuro. La piel mantiene textura y sombras aunque esté cálida. | Foto sujetando tarjetas; recurso de marcas reconocibles y una prueba real del vídeo, sin adoptar el importe. |
| [HaRM_d6mYq0](https://www.youtube.com/watch?v=HaRM_d6mYq0) · impuestos Shopify | El mismo retrato se repite en una serie de tutoriales. Cara izquierda con gran luz lateral suave; pregunta o palabra a derecha, logo en cápsula oscura de borde claro y halo verde suave; fondo oscuro con textura. | Un banco pequeño de fotos muy buenas puede servir para varios vídeos. Variar concepto, no inventar un rostro nuevo. |

## Registro del barrido de los 37 paneles

Paneles de 30 imágenes, en orden del inventario; 33 mezcla últimos vídeos y primeros Shorts.
La observación es de composición global en panel, no certificación anatómica de cada cara.

| Panel | Observación del conjunto |
|---|---|
| 001 | IA y actualidad; grandes retratos, tarjetas de producto, citas de entrevistas y metáforas centrales. |
| 002 | Poses de mesa, recursos físicos, comparaciones y paquetes de marcas; varias citas azules. |
| 003 | Caras sobre blanco, pizarras, logos sostenidos y pantallas de producto. |
| 004 | Contraste blanco/oscuro; ilustraciones financieras y escenas reales alternadas. |
| 005 | Bandas rojas cortas, flechas hacia un solo logo, escenarios domésticos y reportajes. |
| 006 | Retratos neutros, aplicaciones, pantallas y experimentos; también caras intervenidas como robot, no transferibles. |
| 007 | Cifras, objetos físicos en manos y estudios de mesa; casos con fondos dramáticos. |
| 008 | Reportajes, entrevistas de cita única, mapas y capas de productos. |
| 009 | Cursos de serie, citas con flecha, pizarras físicas y tutoriales de marca. |
| 010 | Tarjetas de notificación, cursos, mesas, collage de marcas y diagramas. |
| 011 | Entrevistas, exteriores y pantallas grandes junto al rostro. |
| 012 | Ecosistemas de apps, tutoriales consistentes y fotografía de trabajo. |
| 013 | Flechas antes/después, llamadas cortas, portadas de curso y objetos tecnológicos. |
| 014 | Pizarras, avisos de riesgo, círculos de productos y pantallas de resultados. |
| 015 | Retratos más sencillos, plantillas de cursos, rótulos de prueba y productos. |
| 016 | Teléfonos cerca del objetivo, gesto pensativo/sorpresa y gran contraste de tarjetas. |
| 017 | Pizarras con iconos, miniaturas de entrevistas y manipulación física de productos. |
| 018 | Mosaicos y pantallas, bordes claros más visibles, gestos y recursos de experimento. |
| 019 | Blancos/grises con móviles, grandes cifras y portadas de actualidad dramática. |
| 020 | Avisos, productos y pantallas; muchas flechas curvas y siluetas remarcadas. |
| 021 | Rojo/crisis, monedas, tablas y cifras; gestos más intensos y contornos. |
| 022 | Minería, equipos, interfaces y antes/después con color saturado. |
| 023 | Productos pequeños agrandados, marcos claros y muchas flechas; rótulos condensados. |
| 024 | Cifras sobre fondos claros, teléfonos y escenas de producto; collage en actualidad. |
| 025 | Retratos ante mesa, capturas, objetos y recursos de videojuegos/NFT. |
| 026 | Mezcla de escenas simples y serie Shopify con retrato repetido y acento verde. |
| 027 | Serie Shopify y otras plantillas, fondos planos saturados, micrófonos visibles. |
| 028 | Tutoriales, grandes títulos, flechas, rótulos con mucha densidad y collage. |
| 029 | Serie definiciones con mismo retrato, variantes ilustradas y escenas de venta. |
| 030 | Series con fondos planos, contornos y texto de varios niveles; algunas fotos documentales. |
| 031 | Texto condensado, colores intensos, objetos/palmas y contornos más gruesos. |
| 032 | Tutoriales, escenas reales, bordes rojos, gráficos y textos grandes. |
| 033 | Últimos 15 vídeos y primeros 15 Shorts; conviven diseños actuales y simples. Shorts con vertical dentro de fondo horizontal. |
| 034 | Shorts con presentador/entrevista vertical, subtítulos y algún encabezado de clip. |
| 035 | Shorts de explicación a cámara y recursos; la mayor parte del horizontal es fondo secundario. |
| 036 | Shorts mayoritariamente de vídeo; al final portadas diseñadas con cifras y contorno. |
| 037 | Cuatro últimos Shorts, portadas diseñadas de experimentos, comparaciones y cifras. |

## Métricas que sí están calculadas

Sobre los RGB reducidos a 160×90, sin linealizar sRGB, mediana del brillo proxy de los 975
vídeos = 0,4375; fracción oscura (<0,15) mediana = 22,35 %; fracción clara (>0,80) mediana =
17,15 %. Son propiedades globales del archivo, no exposición de cara ni calidad.
Los Shorts tienen brillo proxy mediano 0,1694 y fracción oscura mediana 61,76 %, en parte
porque muchas portadas incluyen una franja vertical sobre fondo horizontal oscurecido.
Por eso no mezclar ambos grupos para decidir cómo iluminar la cara en un vídeo largo.

No hay medición de CTR ni inferencia de rendimiento desde estas estadísticas. Los valores
sirven para buscar archivos comparables, no para recomendar oscurecer un porcentaje fijo.

## Aplicación siguiente a Open2Agents

1. Sesión de retratos según [sesión de fotos](../miniaturas-sesion-fotos.md). Seleccionar
   fotos reales y aprobar la expresión antes de montar. No extraer caras del vídeo como
   sustitución silenciosa si faltan fotos.
2. Tres hipótesis: problema de bloqueo; demostración de compra autorizada; marcas/agentes
   con permiso. Elegir un concepto por variante y dos o tres referencias concretas.
3. Diseñar entorno y gráficos alrededor de la foto elegida. No diseñar un fondo que
   después exija girar, reiluminar o reconstruir la cara para encajarla.
4. Persona en capa original protegida, fondos/recursos separados. Si una mano sostiene
   un objeto, conservar dedos y puntos de contacto reales; no regenerar manos o poses.
5. Guardar qué foto se usó, máscara, hipótesis, referencia, tamaño móvil y correcciones.
   No publicar automáticamente. Reutilizar este estudio sin reextraer el canal salvo
   petición de actualización o un objetivo de investigación nuevo.
