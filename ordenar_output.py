"""Ordena output/ en output/ANIO/mes/{audio,texto}/ segun fecha y tipo.

- Audio (.mp3/.m4a/.wav/.ogg/.flac/.aac) -> .../mes/audio/
- Texto (.txt/.srt)                       -> .../mes/texto/
La fecha sale del nombre (`YYYY-MM-DD ...`); si no, del mtime. Recorre output/
recursivo, asi tambien migra lo que ya estaba suelto en .../mes/. Idempotente.

Uso:   python ordenar_output.py          (mueve)
       python ordenar_output.py --dry    (solo muestra)
Tambien se llama solo al final de la conversion (script.js) y de la
transcripcion (transcribir.py).
"""
import datetime
import os
import re
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

AQUI = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.join(AQUI, "output")
MESES = {1: "enero", 2: "febrero", 3: "marzo", 4: "abril", 5: "mayo", 6: "junio",
         7: "julio", 8: "agosto", 9: "septiembre", 10: "octubre", 11: "noviembre", 12: "diciembre"}
AUDIO_EXT = (".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac")
TEXTO_EXT = (".txt", ".srt")
FECHA_RE = re.compile(r"(\d{4})-(\d{2})-\d{2}")


def _tipo(nombre):
    ext = os.path.splitext(nombre)[1].lower()
    if ext in AUDIO_EXT:
        return "audio"
    if ext in TEXTO_EXT:
        return "texto"
    return None  # desconocido: no se toca


def _anio_mes(nombre, ruta):
    m = FECHA_RE.match(nombre)
    if m and 1 <= int(m.group(2)) <= 12:
        return m.group(1), MESES[int(m.group(2))]
    d = datetime.datetime.fromtimestamp(os.path.getmtime(ruta))
    return str(d.year), MESES[d.month]


def ordenar_todo(dry=False):
    """Mueve cada archivo de output/ a su carpeta ANIO/mes/tipo/. Devuelve (movidos, saltados)."""
    if not os.path.isdir(OUTPUT):
        return 0, 0
    todos = [os.path.join(r, f) for r, _, fs in os.walk(OUTPUT) for f in fs]
    movidos = saltados = 0
    for src in todos:
        nombre = os.path.basename(src)
        tipo = _tipo(nombre)
        if tipo is None:
            continue
        anio, mes = _anio_mes(nombre, src)
        destdir = os.path.join(OUTPUT, anio, mes, tipo)
        dest = os.path.join(destdir, nombre)
        if os.path.abspath(src) == os.path.abspath(dest):
            continue  # ya esta en su lugar
        if os.path.exists(dest):
            print(f"  saltado (ya existe en destino): {nombre}")
            saltados += 1
            continue
        if not dry:
            try:
                os.makedirs(destdir, exist_ok=True)
                shutil.move(src, dest)
            except OSError as e:  # archivo en uso (WinError 32), permisos, etc.
                print(f"  saltado (no se pudo mover, {e.strerror or e}): {nombre}")
                saltados += 1
                continue
        print(f"  {nombre}  ->  {anio}/{mes}/{tipo}/")
        movidos += 1
    return movidos, saltados


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    mov, salt = ordenar_todo(dry=dry)
    print(f"\n{'[DRY] ' if dry else ''}Movidos: {mov} · Saltados: {salt}")
