<div align="center">

# 🎬 edicion-vlog

**Le pasas los brutos a Claude y te devuelve el vlog montado en DaVinci Resolve.**<br>
Cada vez que le corriges algo, aprende. El siguiente vídeo sale más rápido.

`Claude Code skill` · `macOS (Apple Silicon)` · `DaVinci Resolve gratis` · `MIT`

</div>

---

## Qué hace

Lo caro de editar un vlog no son los efectos: es ver horas de material, decidir qué historia
contar y quedarte con el 5–10 %. Esta skill hace ese trabajo y te deja un montaje que solo
tienes que pulir.

| | |
|---|---|
| 🎙️ **Transcribe todo** | Cada clip con tiempos por palabra (Whisper en local) y una hoja de fotogramas para verlo sin abrirlo |
| 🧭 **Propone la historia** | Escaleta con gancho, actos y selección de tomas. Te la enseña antes de montar |
| ✂️ **Monta** | Cortes en límite de palabra, sin silencios ni muletillas, zooms con intención y recursos encima de lo hablado |
| 🔤 **Rotula al ritmo de la voz** | Textos que entran en el fotograma exacto en que se dice la palabra, incluso **detrás de ti** (máscara con Apple Vision) |
| 🎵 **Pone música y efectos** | Con licencia (Mixkit y Openverse), a −14 LUFS, con un golpe o whoosh en 1 de cada 3 cortes |
| 🎞️ **Entrega a DaVinci** | `timeline.xml` con pistas separadas (diálogo, música, SFX, gráficos), niveles, zooms con keyframes y un `borrador.mp4` |

**Caso real:** el vlog de un hackathon de 48 h. Unas 3 horas de brutos, montado en
**hora y media** la primera vez que se usó la skill. A mano, entre 5 y 10 horas.

## Cómo aprende

```mermaid
flowchart LR
    A[Brutos] --> B[Claude monta]
    B --> C[Tú pules en DaVinci<br/>o corriges en el chat]
    C --> D[Claude compara<br/>y saca la regla]
    D --> E[Commit + push<br/>a este repo]
    E --> B
```

- **En el chat:** «los subtítulos más grandes», «corta antes de respirar», «aquí sin zoom».
  Arregla el vídeo y convierte la corrección en una regla medible.
- **En DaVinci:** exportas la timeline que has retocado y dices *«aprende de lo que he
  cambiado»*. `comparar.py` mide qué recortaste, moviste o borraste y Claude separa los
  ajustes de ese vídeo de los patrones.
- **Se guarda sola:** cada regla nueva queda apuntada en
  [`references/aprendizajes.md`](references/aprendizajes.md) y Claude hace commit y push.
  Si alguien más la usa, le llega con `git pull`.

## Instalar

Necesitas un Mac con chip M, [Homebrew](https://brew.sh), [Claude Code](https://claude.com/claude-code)
y [DaVinci Resolve](https://www.blackmagicdesign.com/products/davinciresolve) (vale la versión gratis).

```bash
git clone https://github.com/alvaarocl/edicion-vlog.git
cd edicion-vlog
./setup.sh ~/Movies/vlog          # carpeta donde vivirán tus proyectos
```

`setup.sh` instala ffmpeg y el entorno de Python (Whisper, Demucs, OpenCV…), compila la
máscara de persona, descarga unos 200 MB de música y efectos de Mixkit y enlaza la skill en
`~/.claude/skills`. Se puede repetir sin romper nada.

Queda **un paso manual**, una sola vez:
**DaVinci Resolve › Preferences › System › Media Storage › Add → tu carpeta › Save**.

Para comprobar que todo está bien:
```bash
~/.local/share/video-tools/.venv/bin/python scripts/doctor.py
```

## Usar

1. Copia los brutos a `~/Movies/vlog/proyectos/<nombre>/brutos/`. Si vienen del iPhone,
   pásalos por AirDrop con «Todos los datos de las fotos»: así conservan la hora de grabación,
   que es el esqueleto del vlog.
2. Abre Claude Code y pídeselo:
   > Edita el vlog de ~/Movies/vlog/proyectos/hackathon
3. Revisa la escaleta que te propone. Cuando le des el visto bueno, monta y te deja en
   `proyecto/salida/`:
   - `timeline.xml`: en Resolve, abre un proyecto y ve a **File › Import › Timeline…**
   - `borrador.mp4`: para verlo rápido sin abrir Resolve.

También sirve antes de grabar: *«¿qué grabo para el vlog del viaje?»* te devuelve la lista
de planos y los ajustes de cámara ([`references/captura.md`](references/captura.md)).

## El estilo

Está medido fotograma a fotograma sobre vídeos de **Santi Fernández**, **Yisas Villegas** y
**Nil Ojeda** (y después **Sergi Mejuto** y **Hurtaldo**): duración de los planos, cuánto
sube la voz sobre la música, cuándo entra cada texto, tamaños, tracking y zooms. Las cifras
están en [`references/estilo.md`](references/estilo.md) y las medidas exactas en
[`assets/preset.json`](assets/preset.json).

| Estilo | Para qué |
|---|---|
| `lista` | Lo que está en juego, línea a línea según lo dices |
| `estado` | Reloj o cuenta atrás: *«7 días restantes»* |
| `golpe` | Remate en mayúsculas: *«SIN HOTEL»* |
| `cinetica` | La idea central, gigante y detrás de ti |
| `cifra` | El dato que impresiona, detrás de la cabeza |
| `sub` | Subtítulo con la palabra clave en amarillo |
| `nota` · `doc` | Aclaración lateral · momento serio |

Para que se parezca a ti en lugar de a ellos, solo tienes que corregirla: tus correcciones
mandan sobre las medidas de partida.

## Qué hay dentro

```
SKILL.md                 Instrucciones que lee Claude
references/              Estilo, montaje, gráficos, DaVinci, captura, recursos y aprendizajes
assets/preset.json       Tipografía, posiciones, entradas y zooms
assets/biblioteca.json   Manifiesto de música y SFX (se descargan en setup.sh)
scripts/                 ingesta · exportar · graficos · comparar · doctor · biblioteca · análisis de referencias
TAREAS.md                Lo que todavía no hace
```

Pendiente ([`TAREAS.md`](TAREAS.md)): mapa animado con ruta, tarjeta de presentación con
foto y flecha, sincronizar dos cámaras por audio y formato vertical 9:16.

## Licencias

- El código y la documentación: [MIT](LICENSE).
- La música y los efectos **no están en el repo**: `setup.sh` los descarga de
  [Mixkit](https://mixkit.co/license/) (uso gratuito en vídeos monetizados, sin atribución).
  `openverse.py` solo acepta CC0, dominio público y CC BY, y apunta el crédito que va en la
  descripción del vídeo.
- Los creadores citados son la referencia de estilo, medida a partir de sus vídeos públicos.
  El repo no incluye material suyo ni tiene relación con ellos.

---

<div align="center">
Hecho por <a href="https://x.com/alvaarocl_">@alvaarocl_</a> mientras construye
<a href="https://github.com/bylaaabs">laaabs</a>
</div>
