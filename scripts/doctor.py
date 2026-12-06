#!/usr/bin/env python3
"""Comprueba que este Mac tiene todo lo que necesita la skill. Sale con 1 si falta algo."""
import importlib, json, shutil, subprocess
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
TOOLS = Path.home() / '.local/share/video-tools'
P = json.loads((SKILL / 'assets/preset.json').read_text())
ok = True


def check(nombre, cond, ayuda=''):
    global ok
    print(('  ✅ ' if cond else '  ❌ ') + nombre + ('' if cond else f'  → {ayuda}'))
    ok &= bool(cond)


print('Herramientas')
for t in ('ffmpeg', 'ffprobe', 'yt-dlp', 'cliclick'):
    check(t, shutil.which(t), f'brew install {t}')
print('Python')
for m in ('mlx_whisper', 'demucs', 'librosa', 'PIL', 'cv2', 'opentimelineio', 'numpy'):
    try:
        importlib.import_module(m); check(m, True)
    except Exception:
        check(m, False, './setup.sh')
print('Máscara de persona')
check('matte (Apple Vision)', (TOOLS / 'matte').exists(), './setup.sh (necesita Xcode Command Line Tools)')
print('Fuentes del estilo')
check('Helvetica Neue', Path(P['fuentes']['hn']).exists(), 'viene con macOS')
check('SF Pro Rounded', Path(P['fuentes']['sf_rounded']).exists(), 'viene con macOS')
print('Biblioteca de audio')
man = json.loads((SKILL / 'assets/biblioteca.json').read_text())
falt = [e for e in man if not (TOOLS / 'biblioteca' / e['archivo']).exists()]
check(f'{len(man) - len(falt)}/{len(man)} audios', not falt, 'PY scripts/biblioteca.py')
print('Configuración')
cfg = TOOLS / 'config.json'
check('config.json (carpeta de trabajo)', cfg.exists(), './setup.sh')
if cfg.exists():
    print('     carpeta de trabajo:', json.loads(cfg.read_text())['home'])
check('skill enlazada en ~/.claude/skills', (Path.home() / '.claude/skills/edicion-vlog').exists(), './setup.sh')
r = subprocess.run(['git', '-C', str(SKILL), 'status', '--porcelain'], capture_output=True, text=True)
if r.returncode == 0 and r.stdout.strip():
    print('  ℹ️  hay cambios sin publicar en la skill (aprendizajes nuevos): ver SKILL.md › Aprender')
print('\nTodo listo.' if ok else '\nFalta algo: ejecuta ./setup.sh')
raise SystemExit(0 if ok else 1)
