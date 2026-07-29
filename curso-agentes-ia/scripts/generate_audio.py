import os
import glob
import sys

VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"
MODEL_ID = "eleven_v3"

def get_api_key():
    # Rutas para intentar leer el archivo .env
    paths_to_try = [
        r"D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama\.env",
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "2026-07-16-ClaudeCodeOllama", ".env")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "2026-07-16-ClaudeCodeOllama", ".env"))
    ]
    
    for path in paths_to_try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("API_KEY_ELEVENLABS="):
                        # Extraer valor y limpiar comillas
                        val = line.split("=", 1)[1].strip()
                        if val.startswith('"') and val.endswith('"'):
                            val = val[1:-1]
                        if val.startswith("'") and val.endswith("'"):
                            val = val[1:-1]
                        return val
    return None

def generate_audio(base_dir):
    api_key = get_api_key()
    if not api_key:
        print("Error: No se pudo encontrar API_KEY_ELEVENLABS en el archivo .env.")
        sys.exit(1)
        
    try:
        from elevenlabs.client import ElevenLabs
    except ImportError:
        print("Error: No se encontró la librería elevenlabs.")
        print("Ejecuta: pip install elevenlabs")
        sys.exit(1)

    client = ElevenLabs(api_key=api_key)

    pattern = os.path.join(base_dir, "guion_parte_*.md")
    script_files = sorted(glob.glob(pattern))

    if not script_files:
        print(f"No se encontraron archivos guion_parte_*.md en {base_dir}")
        return

    print(f"Procesando {len(script_files)} partes del guion en {base_dir}...")

    for script_file in script_files:
        output_file = script_file.replace(".md", ".mp3")

        if os.path.exists(output_file):
            print(f"  Saltando {os.path.basename(script_file)} (MP3 ya existe).")
            continue

        print(f"  Generando audio: {os.path.basename(script_file)}...")

        try:
            with open(script_file, "r", encoding="utf-8") as f:
                content = f.read()

            audio = client.text_to_speech.convert(
                text=content,
                voice_id=VOICE_ID,
                model_id=MODEL_ID,
                output_format="mp3_44100_128",
            )

            with open(output_file, "wb") as f:
                for chunk in audio:
                    f.write(chunk)

            print(f"  ✓ Guardado: {os.path.basename(output_file)}")
        except Exception as e:
            print(f"  ✗ Error en {os.path.basename(script_file)}: {e}")

    print("\n¡Proceso de audio completado!")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python generate_audio.py <DIRECTORIO_DEL_CAPITULO>")
        sys.exit(1)
    
    generate_audio(sys.argv[1])
