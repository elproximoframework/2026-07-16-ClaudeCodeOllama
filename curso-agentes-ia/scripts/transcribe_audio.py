"""
Transcribe los audios *.mp3 en el directorio indicado con OpenAI Whisper.
"""
import json
import os
import sys
import glob

MODEL_SIZE = "base"   # base | small | medium | large (medium da buen balance velocidad/precisión en español)

try:
    import whisper
except ImportError:
    print("ERROR: openai-whisper no encontrado.")
    print("Instala con:  pip install openai-whisper")
    sys.exit(1)

def fmt_ts(seconds: float) -> str:
    h, rem = divmod(int(seconds), 3600)
    m, s   = divmod(rem, 60)
    ms     = int((seconds - int(seconds)) * 1000)
    if h > 0:
        return f"[{h:02d}:{m:02d}:{s:02d}.{ms:03d}]"
    return f"[{m:02d}:{s:02d}.{ms:03d}]"

def transcribe_file(model, script_dir, audio_name):
    AUDIO_PATH = os.path.join(script_dir, audio_name)
    if not os.path.exists(AUDIO_PATH):
        print(f"Saltando {audio_name} (no encontrado)")
        return

    # Mapeo de nombres de salida según formato
    if audio_name == "1.mp3" or audio_name == "guion_parte_1.mp3":
        OUT_TXT    = os.path.join(script_dir, "transcript.txt")
        OUT_JSON   = os.path.join(script_dir, "transcript.json")
    else:
        base_name = os.path.splitext(audio_name)[0]
        OUT_TXT    = os.path.join(script_dir, f"transcript_{base_name}.txt")
        OUT_JSON   = os.path.join(script_dir, f"transcript_{base_name}.json")

    print(f"\n>>> Transcribiendo {AUDIO_PATH} ...")
    result = model.transcribe(
        AUDIO_PATH,
        language="es",      # forzar español para mejor precisión
        verbose=True,
        word_timestamps=False,
    )

    # ── TXT legible ──────────────────────────────────────────────────────────
    lines = []
    for seg in result["segments"]:
        ts   = fmt_ts(seg["start"])
        text = seg["text"].strip()
        lines.append(f"{ts} {text}")

    txt_content = "\n".join(lines)
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write(txt_content)

    # -- JSON para Remotion / HTML Slides -------------------------------------
    segments = [
        {
            "id":    seg["id"],
            "start": round(seg["start"], 3),
            "end":   round(seg["end"],   3),
            "text":  seg["text"].strip(),
        }
        for seg in result["segments"]
    ]
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"segments": segments, "language": result.get("language")}, f, ensure_ascii=False, indent=2)

    print("OK Texto con timestamps -> " + OUT_TXT)
    print("OK JSON para Slides     -> " + OUT_JSON)
    print("Total segmentos: " + str(len(segments)))
    print("Duración total:  " + fmt_ts(result["segments"][-1]["end"]))

def main():
    if len(sys.argv) < 2:
        print("Uso: python transcribe_audio.py <DIRECTORIO_DEL_CAPITULO>")
        sys.exit(1)
        
    script_dir = sys.argv[1]
    
    print(f"Cargando modelo Whisper '{MODEL_SIZE}' una sola vez...")
    model = whisper.load_model(MODEL_SIZE)

    mp3_files = sorted([os.path.basename(f) for f in glob.glob(os.path.join(script_dir, "*.mp3"))])
    if not mp3_files:
        print(f"No se encontraron archivos *.mp3 en {script_dir}")
        return
        
    for audio_name in mp3_files:
        transcribe_file(model, script_dir, audio_name)

if __name__ == "__main__":
    main()
