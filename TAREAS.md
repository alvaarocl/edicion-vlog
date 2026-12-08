# Tareas abiertas de la skill

Claude: al empezar una sesión con esta skill, mira si hay tareas abiertas para el editor
actual (`~/.local/share/video-tools/config.json › autor` o lo que diga el editor). Si las
hay, proponlas antes de editar y hazlas con su OK. Al terminar una: márcala ✅ con fecha,
anótala en `references/aprendizajes.md` y súbela como dice SKILL.md › Guardar lo aprendido.

## 1. Estilo `mapa` · abierta

**Para qué:** el vlog de Múnich (y cualquier viaje): «de Madrid a Múnich, 1.480 km».

**Referencia:** vídeo «cruzamos España» de Santi Fernández (las capturas de estudio
viven solo en local, en `assets/referencias/`, fuera de git por derechos). Santi usa una captura de Google Maps con la ruta ya dibujada,
un acercamiento lento (~100 → 110 % en ~3 s) y la etiqueta **«600Km»** que entra seca a
la izquierda (Helvetica Neue Bold blanca, sombra suave, como `estado`), ~1,5 s después
de que aparezca el mapa. Lo sostiene ~3 s.

**Qué construir (en `scripts/graficos.py` + `assets/preset.json` + `references/graficos.md`):**
- Estilo `mapa` en la EDL: `{"estilo": "mapa", "desde": "Madrid", "hasta": "Múnich",
  "etiqueta": "1.480 km", "t": …, "fin": …}` → clip ProRes a pantalla completa en V2.
- **Mapa propio, no capturas**: Google Maps/Apple Maps tienen derechos. Usar datos de
  dominio público (Natural Earth 1:10m países, costas, ciudades; descargarlos en
  `setup.sh` a `~/.local/share/video-tools/mapas/`) y pintarlos con la paleta de la
  referencia (mar cian claro, tierra verde pálido, fronteras finas grises, nombres de
  ciudad pequeños). Encuadre automático: caja que contenga origen y destino + margen.
- Coordenadas: tabla de ciudades de Natural Earth (`populated_places`); si no está,
  pedir lat/lon al editor. Sin servicios web de pago.
- Ruta: arco suave entre los dos puntos (o recta si están cerca), trazo de 6–8 px a
  1080p en azul tipo navegador con borde blanco, chinchetas en los extremos.
- Animación (frame exacto como el resto): el mapa aparece con el corte; acercamiento
  continuo 100 → 110 % durante todo el plano; la ruta se dibuja de origen a destino en
  ~0,8 s (ease-out) **(mejora sobre Santi, opcional con `"dibujar": false`)**; la
  etiqueta entra seca al terminar la ruta, con un pop (SFX `pop/2364-hard-pop-click`).
- Distancia: si no se da `etiqueta`, calcular en línea recta (haversine) y escribir
  «≈ N km»; avisar de que por carretera es más.

**Aceptación:** render 1080p Madrid → Múnich en un proyecto de prueba, hoja de
fotogramas (aparición, mitad del trazo, etiqueta), comparación lado a lado con la
referencia, importado en Resolve sin offline, doctor en verde, entrada en
`references/aprendizajes.md`, commit y push (SKILL.md › Guardar lo aprendido).

## Pendientes sin asignar
- Medir Marc Lou y Erik Cupsa (vídeos de lanzamiento) con `analizar_referencia.py` y pasar las cifras a estilo.md › Vídeo de lanzamiento.
- Probar los estilos `firma_*` en un vlog largo (StartCamp 2) y ajustar tamaños con lo que corrija Álvaro.
- Estilos de Hurtaldo (ver estilo.md): ficha de personaje (cifra gigante + líneas «Clave: valor»), cartela «NOMBRE · EP 01», sello de fecha estilo pantalla de bloqueo iOS, modo cinematográfico (bandas 2,39:1 + subtítulo amarillo pequeño), captura real de pantalla sobre el plano (tarjeta con sombra).
- Estilos de Sergi Mejuto (ver estilo.md): `hora` con actividad en 2 líneas, widget iOS con cifra + producto, píldora de ubicación, palabra rellena de imagen, palabra clave en color dentro de frase, mockup 3D de app.
- Tarjeta de presentación: foto recortada + flecha dibujada + nombre (Santi, «Juan →»).
- Sincronizar dos cámaras por audio (iPhone + Osmo del mismo momento).
- Formato vertical 9:16 (gráficos y recorte siguiendo al sujeto) para TikTok.
