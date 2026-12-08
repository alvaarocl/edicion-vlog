#!/usr/bin/env python3
"""Importa timeline.xml en DaVinci Resolve sin que el editor toque nada.

Resolve gratis no deja scripting (fusionscript.scriptapp('Resolve') devuelve None, comprobado en 21.1 y
21.2.1), así que se maneja su interfaz con AppleScript (System Events). Requisito una sola vez: la app
desde la que corre Claude (Terminal, Ghostty, Claude, haaarness…) en Ajustes del Sistema › Privacidad y
seguridad › Accesibilidad.

Pasos: abre Resolve → si no hay proyecto abierto, crea uno con el nombre dado → File › Import ›
Timeline… → ⌘⇧G con la ruta → Abrir → acepta el diálogo «Load XML» (importar clips automáticamente).
Cada versión entra como una línea de tiempo nueva con el nombre del XML; las anteriores se quedan.

Uso: PY resolve_importar.py RUTA/timeline.xml [--proyecto NOMBRE] [--comprobar]
"""
import argparse, subprocess, sys, time
from pathlib import Path


def osa(script, timeout=30):
    r = subprocess.run(['osascript', '-e', script], capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout + r.stderr).strip()


PROC = 'tell application "System Events" to tell process "Resolve"'


def permiso():
    code, out = osa(f'{PROC} to get name of menu bar 1')
    if code and '-1719' in out:
        sys.exit('FALTA PERMISO: Ajustes del Sistema › Privacidad y seguridad › Accesibilidad → activar la app '
                 'desde la que corre Claude (y volver a lanzar). Sin él no se puede importar solo.')
    return code == 0


def item_import_timeline():
    """(menú Import encontrado, Timeline… activo)."""
    code, out = osa(f'''{PROC}
        set m to menu "Import" of menu item "Import" of menu "File" of menu bar item "File" of menu bar 1
        set nombres to name of every menu item of m
        repeat with n in nombres
            if (n as text) starts with "Timeline" then return (enabled of menu item (n as text) of m) as text
        end repeat
        return "no"
    end tell''')
    return code == 0, out.strip() == 'true'


def nuevo_proyecto(nombre):
    # En el Project Manager: botón «New Project» → diálogo con el nombre → Create
    code, out = osa(f'''{PROC}
        set frontmost to true
        delay 0.5
        set ws to every window
        repeat with w in ws
            try
                click (first button of w whose name is "New Project")
                exit repeat
            end try
        end repeat
        delay 1
        keystroke "a" using command down
        keystroke "{nombre}"
        delay 0.3
        key code 36
    end tell''')
    return code == 0, out


def importar(xml):
    code, out = osa(f'''{PROC}
        set frontmost to true
        set m to menu "Import" of menu item "Import" of menu "File" of menu bar item "File" of menu bar 1
        repeat with n in (name of every menu item of m)
            if (n as text) starts with "Timeline" then
                click menu item (n as text) of m
                exit repeat
            end if
        end repeat
        delay 1.5
        keystroke "g" using {{command down, shift down}}
        delay 0.8
        keystroke "{xml}"
        delay 0.5
        key code 36
        delay 1
        key code 36
        delay 2.5
        key code 36
    end tell''', timeout=60)
    return code == 0, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('xml')
    ap.add_argument('--proyecto', default=None)
    ap.add_argument('--comprobar', action='store_true', help='solo mira permiso y estado, no toca nada')
    a = ap.parse_args()
    xml = str(Path(a.xml).expanduser().resolve())
    nombre = a.proyecto or Path(xml).parents[2].name  # proyectos/<slug>/proyecto/salida/timeline.xml
    subprocess.run(['open', '-a', 'DaVinci Resolve'])
    for _ in range(40):  # hasta 20 s a que arranque
        if osa(f'{PROC} to get name of menu bar 1')[0] == 0 or '-1719' in osa(f'{PROC} to get name of menu bar 1')[1]:
            break
        time.sleep(0.5)
    permiso()
    hay, activo = item_import_timeline()
    if a.comprobar:
        print(f'permiso ok · menú Import {"sí" if hay else "no"} · Timeline… {"activo" if activo else "inactivo (sin proyecto abierto)"}')
        return
    if not activo:
        ok, out = nuevo_proyecto(nombre)
        time.sleep(4)
        hay, activo = item_import_timeline()
        if not activo:
            sys.exit(f'No pude abrir un proyecto en Resolve ({out}). Abre uno a mano y repite.')
    ok, out = importar(xml)
    print('Importada en Resolve' if ok else f'Fallo al importar: {out}', '→', xml)


if __name__ == '__main__':
    main()
