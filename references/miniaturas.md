# Miniaturas · siempre 3 para «Probar y comparar» de YouTube (desde 08-12-2026)

Álvaro quiere probar varias miniaturas por vídeo para ir viendo qué funciona. YouTube Studio
(ordenador) › vídeo › Miniatura › **Probar y comparar**: hasta 3 miniaturas; YouTube reparte
las impresiones y elige por **tiempo de visualización**, no por clics. La prueba dura días o
semanas; anotar el resultado en Knode (qué ganó y con qué cuota) para afinar la siguiente.

Antes de diseñar, leer [referencias profesionales](miniaturas-profesionales/indice.md) y abrir
las cuatro imágenes archivadas. Es la dirección de miniaturas de Álvaro; no usar como
referencias las tres versiones de Open2Agents rechazadas.

Consultar también el [estudio de Plex, Nil y Fufi](miniaturas-profesionales/plex-nil-fufi.md).
En cada petición abrir 2–3 originales relevantes y registrar sus IDs y la decisión visual;
reutilizar este archivo antes de repetir búsquedas masivas.

Reglas:
- **3 variantes, cada una una hipótesis distinta** (no tres colores de lo mismo): la cifra,
  la escena o demo, la promesa o las marcas. Se aprende qué tipo de gancho funciona.
- **Persona y cara originales, nunca generadas por IA.** Actualización de Álvaro: fotos
  de una [sesión específica](miniaturas-sesion-fotos.md) por defecto, no fotogramas del vídeo;
  las fotos de `codex-v2` no le convencen. El uso anterior de fotogramas queda como recurso
  que requiere hablarlo, no como sustitución silenciosa si faltan fotos. StartCamp ya
  había mostrado diferencias de identidad al regenerar la cara.
- Dirección de Álvaro: escena fotográfica integrada, persona grande, un recurso narrativo
  dominante y luz coherente según el estudio profesional. Añadir también el
  [estudio de Adrián Sáenz](miniaturas-profesionales/adrian-saenz.md): retratos de sesión,
  jerarquía, tarjetas, sombras de contacto y marcas. 2–4 palabras grandes si hacen
  falta; capturas legibles y reales. **Corrección 08-12-2026:** se retira para miniaturas la
  pauta de barra cobalto y degradado navy; corresponde a gráficos del vídeo, y las tres
  miniaturas que la aplicaban no le gustan. Evitar aspecto de cartel genérico. El nuevo
  estudio de Adrián sí contiene bandas de énfasis: no prohibirlas universalmente ni
  convertirlas en plantilla obligatoria; decidir según concepto y referencia concreta.
- Marcas con su logo (`assets/logos/`). Ninguna cifra o resultado inventado.
- 1280×720, JPG < 2 MB. Plantilla: `scripts/miniaturas_ejemplo.py`.


## Identidad y referencias de Álvaro (confirmado 08-12-2026)

- **El rostro debe ser Álvaro al 100 % y no se puede modificar.** No generar una persona
  parecida, hacer face swap, embellecer, reconstruir detalles ni cambiar expresión, ojos,
  boca, nariz, mandíbula, piel, edad o proporciones. «Mantener identidad» en un prompt
  no garantiza este requisito.
- Partir de imágenes originales o fotogramas reales de Álvaro y de las referencias
  profesionales analizadas (MigueZ Studios y su portfolio), archivadas en esta skill. Las referencias de estilo no autorizan
  a copiar ni sustituir un rostro. Si faltan los originales, pedir su ubicación.
- Componer con el rostro original en una capa protegida: recorte, máscara del contorno,
  posición y escalado proporcional para encajarlo; nada de deformación o retoque facial.
  Si se genera un fondo o un recurso, hacerlo por separado y superponer después el
  recorte original. No pasar el rostro por una regeneración de la imagen completa.
  El segmentador solo aporta alfa: copiar RGB del archivo fuente y proteger el interior
  facial con alfa 255. Verificar diferencia RGB cero antes del escalado; conversiones de
  color implícitas pueden cambiarlo. Escalado y JPG no conservan igualdad píxel a píxel.
- Mantener la dirección fotográfica profesional analizada y probar **tres hipótesis de gancho** con
  material real del vídeo. Se puede variar composición, texto y fondo sin cambiar la cara.
- Guardar junto a cada variante el archivo fuente (y timecode si procede), las referencias
  usadas y la hipótesis. Comparar el rostro del resultado con el original antes de entregar;
  descartar cualquier variante que altere rasgos. Revisar además legibilidad a tamaño móvil.
