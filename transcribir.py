"""Transcribe un audio a texto con faster-whisper (modelo medium, espanol, CPU).
Decodifica el audio con ffmpeg (evita el bug de PyAV) y escribe .txt y .srt
de forma incremental. Uso: python transcribir.py [ruta_audio]
"""
import os, sys, subprocess
import numpy as np
from faster_whisper import WhisperModel

FFMPEG = r"C:\Users\jaraujo\Documents\DesarrolloExterno\convertidor-mp3\any-to-mp3\node_modules\@ffmpeg-installer\win32-x64\ffmpeg.exe"
AUDIO = sys.argv[1] if len(sys.argv) > 1 else \
    r"C:\Users\jaraujo\Documents\DesarrolloExterno\convertidor-mp3\any-to-mp3\output\2026-09-30 09-32-01.mp3"
OUT = os.path.splitext(AUDIO)[0]

def ts(s):
    h = int(s // 3600); m = int((s % 3600) // 60); sec = s % 60
    return f"{h:02d}:{m:02d}:{sec:06.3f}".replace('.', ',')

def decode_16k_mono(path):
    """ffmpeg -> PCM float32 16kHz mono -> numpy array (evita PyAV)."""
    cmd = [FFMPEG, "-nostdin", "-threads", "0", "-i", path,
           "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    return np.frombuffer(proc.stdout, dtype=np.float32)

print(">> Decodificando audio con ffmpeg...", flush=True)
audio = decode_16k_mono(AUDIO)
print(f">> Duracion: {len(audio)/16000/60:.1f} min", flush=True)

print(">> Cargando modelo medium (CPU int8)...", flush=True)
model = WhisperModel("medium", device="cpu", compute_type="int8")

print(">> Transcribiendo...", flush=True)
segments, info = model.transcribe(audio, language="es", vad_filter=True, beam_size=5)

txt = open(OUT + ".txt", "w", encoding="utf-8")
srt = open(OUT + ".srt", "w", encoding="utf-8")
i = 0
for seg in segments:
    i += 1
    line = seg.text.strip()
    txt.write(line + "\n"); txt.flush()
    srt.write(f"{i}\n{ts(seg.start)} --> {ts(seg.end)}\n{line}\n\n"); srt.flush()
    print(f"[{ts(seg.start)}] {line}", flush=True)
txt.close(); srt.close()
print(f">> LISTO. Texto: {OUT}.txt  |  Subtitulos: {OUT}.srt", flush=True)

# Ordena output/ en ANIO/mes/{audio,texto}/ (el .txt/.srt van a texto/).
try:
    import ordenar_output
    ordenar_output.ordenar_todo()
except Exception as e:
    print(f"(no se pudo ordenar output/: {e})", flush=True)
