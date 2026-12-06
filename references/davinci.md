# DaVinci Resolve · cómo llega el montaje

Situación verificada el 02-11-2026:
- **Resolve gratis 21.1** bloquea el scripting Python y el MCP nativo de
  Blackmagic (ambos solo Studio, 295 $). Los puentes in-app de la comunidad
  dejaron de funcionar en 21.1.
- **Resolve gratis sí importa FCPXML**: Archivo → Importar → Línea de tiempo →
  elegir `timeline.fcpxml`, marcar "importar automáticamente los clips". Trae
  cortes, pistas, imágenes, audio con ganancia y marcadores.
- **Resolve Studio**: además permite que Claude controle Resolve por MCP
  (render, color, Text+). Opcional; no hace falta para el flujo de esta skill.

Probado con **Resolve 21.1.2 gratis (Mac App Store)**.
Probado el 03-11-2026: `fusionscript.scriptapp('Resolve')` devuelve None con
Resolve abierto → no hay control externo. Proyectos en la carpeta de trabajo del editor (`config.json › home`).

Pasos para el editor: abrir Resolve → **crear/abrir un proyecto primero** (sin
proyecto, File › Import › Timeline… está desactivado y solo queda "Import
Project…", que pone en gris todo lo que no sea .drp) → File › Import ›
Timeline… → `salida/timeline.xml` → dejar marcado importar clips
automáticamente → Ok.

**Formato probado el 03-11-2026 en Resolve 21.1.2:** `timeline.xml` (FCP7,
generado con OTIO + niveles «Audio Levels» y marcadores de secuencia añadidos
por `exportar.py`) es el único que deja cada cosa en su pista (A1 diálogo, A2
música, A3 SFX), con volumen (−14 dB comprobado en el Inspector) y marcadores.
El FCPXML importa bien pero manda el audio del último plano a otra pista.
En cada Mac nuevo hay que autorizar la carpeta de trabajo una vez (lo recuerda `setup.sh`).

**Versión App Store = sandbox:** solo lee carpetas autorizadas. Si los clips
salen "Media Offline": Settings › System › Media Storage › Add →
la carpeta de trabajo (una vez), y en el Media Pool ⌘A › Relink Selected
Clips… → la carpeta de trabajo. Por eso todo el material de un proyecto (brutos,
rótulos, música vía `<carpeta>/biblioteca`) debe vivir dentro de la carpeta de trabajo.

Automatización posible: con permiso de Accesibilidad, AppleScript (System
Events, proceso "Resolve", menús en inglés) puede crear el proyecto y abrir
el diálogo de importar. Pedir permiso al editor antes de usarlo: toma el
control de su pantalla.

## Contrato de `exportar.py`
- FCPXML 1.9, 30 fps (frameDuration 1/30s), formato del proyecto según la EDL.
- Cada clip referencia la ruta absoluta del original (`file://`). Si el editor
  mueve los brutos, Resolve pide reenlazar: apuntar a la carpeta nueva.
- v1 = spine; v2 gráficos y a2/a3 música/SFX como clips conectados (lane).
- Marcadores en la línea de tiempo con el nombre del acto.
- Tiempos redondeados a frame (múltiplos de 1/30 s). Nunca medio frame.

## Si algo no importa bien
- Comprobar que el FCPXML valida (`exportar.py --solo-validar`).
- Clips VFR del iPhone: si Resolve desincroniza, transcodificar ese clip a CFR
  30 con `ffmpeg -fps_mode cfr -r 30` y apuntar la EDL a la copia.
