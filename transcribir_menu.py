"""Menu/explorador para elegir que audio transcribir.

Uso:  python transcribir_menu.py            (o doble-clic a transcribir.cmd)
Navega las carpetas de output/ (output/ANIO/mes/). Entra a una carpeta, elige
un audio y al dar Enter corre transcribir.py sobre el. Marca los ya transcritos.

Controles:  Arriba/Abajo mover · Enter abrir carpeta / transcribir · q/Esc salir
Sin dependencias: usa msvcrt (Windows). En otro SO cae a elegir por numero.
"""
import os
import subprocess
import sys

try:  # nombres con caracteres no-cp1252: no dejar que el print crashee
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(AQUI, "output")
TRANSCRIBIR = os.path.join(AQUI, "transcribir.py")
AUDIO_EXT = (".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac")


def _mtime(p):
    try:
        return os.path.getmtime(p)
    except OSError:
        return 0


def entradas(cur):
    """Entradas de la carpeta actual: '..' (si aplica), subcarpetas y audios,
    cada grupo ordenado por mas reciente primero."""
    out = []
    if os.path.abspath(cur) != os.path.abspath(OUTPUT):
        out.append({"tipo": "up", "nombre": ".."})
    items = [os.path.join(cur, n) for n in os.listdir(cur)]
    dirs = sorted((p for p in items if os.path.isdir(p)), key=_mtime, reverse=True)
    for p in dirs:
        out.append({"tipo": "dir", "nombre": os.path.basename(p), "ruta": p})
    files = sorted((p for p in items if os.path.isfile(p) and p.lower().endswith(AUDIO_EXT)),
                   key=_mtime, reverse=True)
    for p in files:
        out.append({"tipo": "file", "nombre": os.path.basename(p), "ruta": p,
                    "ya": os.path.exists(_texto_de(p)), "mb": os.path.getsize(p) / (1024 * 1024)})
    return out


def _texto_de(audio):
    """Ruta esperada del .txt del audio. Si el audio esta en .../audio/, el
    texto vive en la carpeta hermana .../texto/; si no, al lado."""
    d, base = os.path.dirname(audio), os.path.splitext(os.path.basename(audio))[0]
    if os.path.basename(d).lower() == "audio":
        return os.path.join(os.path.dirname(d), "texto", base + ".txt")
    return os.path.join(d, base + ".txt")


def _fila(e, activo):
    cur = ">" if activo else " "
    if e["tipo"] == "up":
        return f" {cur} [..] subir"
    if e["tipo"] == "dir":
        return f" {cur} [carpeta]   {e['nombre']}/"
    marca = "[transcrito]" if e["ya"] else "[  pend.   ]"
    return f" {cur} {marca}  {e['nombre']}  ({e['mb']:.0f} MB)"


def _rel(cur):
    r = os.path.relpath(cur, os.path.dirname(OUTPUT))
    return r.replace("\\", "/")


def render(cur, items, sel):
    sys.stdout.write("\033[2J\033[H")  # limpiar pantalla + cursor arriba
    sys.stdout.write(f"\n  {_rel(cur)}/   (Arriba/Abajo · Enter abrir/transcribir · q salir)\n\n")
    if not items:
        sys.stdout.write("  (vacio)\n")
    for i, e in enumerate(items):
        sys.stdout.write(_fila(e, i == sel) + "\n")
    sys.stdout.flush()


def navegar_flechas():
    import msvcrt

    cur = OUTPUT
    items = entradas(cur)
    sel = 0
    render(cur, items, sel)
    while True:
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            code = msvcrt.getwch()
            if code == "H" and items:
                sel = (sel - 1) % len(items)
            elif code == "P" and items:
                sel = (sel + 1) % len(items)
            else:
                continue
            render(cur, items, sel)
        elif ch in ("\r", "\n"):
            if not items:
                continue
            e = items[sel]
            if e["tipo"] == "up":
                cur = os.path.dirname(cur)
            elif e["tipo"] == "dir":
                cur = e["ruta"]
            else:
                return e["ruta"]
            items = entradas(cur)
            sel = 0
            render(cur, items, sel)
        elif ch in ("q", "Q", "\x1b"):
            return None


def navegar_numerico():
    cur = OUTPUT
    while True:
        items = entradas(cur)
        print(f"\n  {_rel(cur)}/\n")
        for i, e in enumerate(items):
            print(f"  {i + 1:2d}.{_fila(e, False)}")
        try:
            n = int(input("\n  Numero (vacio=salir): ") or 0)
        except ValueError:
            return None
        if not (1 <= n <= len(items)):
            return None
        e = items[n - 1]
        if e["tipo"] == "up":
            cur = os.path.dirname(cur)
        elif e["tipo"] == "dir":
            cur = e["ruta"]
        else:
            return e["ruta"]


def main():
    if not os.path.isdir(OUTPUT):
        print(f"No existe {OUTPUT}")
        return
    try:
        import msvcrt  # noqa: F401
        ruta = navegar_flechas()
    except ImportError:
        ruta = navegar_numerico()
    if not ruta:
        print("\nCancelado.")
        return
    print(f"\n>> Transcribiendo: {os.path.basename(ruta)}\n")
    subprocess.run([sys.executable, TRANSCRIBIR, ruta], check=False)


if __name__ == "__main__":
    main()
