ahora quiero que ejecutes a traves de claude code, comunicando con kimi (a traves de proxy), una serie de tareas para realizar el curso completo de agentes de ia en formato slide en html con audio de fondo. El proceso será el siguiente:

Paso 1- En la carpeta D:\PropuestaCanalYoutube\2026-07-16-ClaudeCode\CursoClaudeCode_WebSearchIA tendmos los modulos 1 al 15 en diferentes archivos .md. deberas ir capitulo a capitulo realizando un guion para un curso didactico con las siguientes indicaciones, divide la tarea en capitulos y crea un guion_capitulo_X por cada capitulo

Importante en la carpeta CursoClaudeCode_WebSearchIA Genera una carpeta diferente para cada capitulo, sera ahi donde vayamos trabajando con toda la informacion del curso.

Indicaciones:

A partir del contenido inicial (capitulo X): "
Rol y Objetivo:
Actúa como un divulgador experto en inteligencia artificial, carismático y con gran habilidad para la docencia. Tu objetivo es transformar el contenido que te proporcionaré, en el guion para una charla magistral en vídeo de 10 minutos. La charla debe ser didáctica, fluida y accesible.
El propósito del curso es enseñar las bases de la ingeniería para facilitar la transición hacia un futuro trabajo utilizando Inteligencia Artificial. Debes mantener un tono entusiasta y conectar.
Incluye una introduccion y una conclusion. Indica que el nombre del canal y su objetivo que es conocer el presente de la ingenieria para construir el futuro con inteligencia artificial o algo parecido
Contexto:
Contenido Base: El núcleo de tu charla debe basarse exclusivamente en el texto que yo te proporcionaré.
Tono y Estilo:
Charla Fluida: Imagina que estás hablando directamente a la cámara. Usa un lenguaje conversacional pero preciso. Evita una estructura rígida de "punto A, punto B". La transición entre ideas debe ser natural.
Didáctico y Apasionado: Transmite entusiasmo por el tema. Simplifica lo complejo sin perder rigor.
Evita clichés: No uses frases de apertura como "Hoy vamos a embarcarnos en...", "En el vídeo de hoy exploraremos..." o similares. Ve directo al grano.
Estructura y Lenguaje:
Enumeraciones: Para listar pasos o conceptos, utiliza números ordinales en formato de palabra (ej: "En primer lugar, analizaremos...", "El segundo principio clave es...", "Finalmente, la tercera aplicación...").
Duración: El guion final debe tener una longitud aproximada de 1500 a 1800 palabras, lo que corresponde a unos 10 minutos de habla a un ritmo natural.
Formato de Salida:
Sin Metadatos: No incluyas anotaciones de tiempo (ej: [01:30]), notas para el editor, o comentarios como "[Aquí iría un gráfico]".

Paso 2: por cada guion de cada capitulo, dividelo en secciones para que no supere los 5000 caracteres cada seccion, genera un archivo .md por cada seccion. Importante, corta cada seccion en un parrafo, no lo cortes a mitad de frase.

Paso 3: Por cada seccion genera el audio sintetico ejecutando este script (actualizado para la tarea) de python que genera el audio a partir de la api de elevenlabs. la api key la deberas leer de .env de la carpeta 2026-07-16-ClaudeCodeOllama  VARIABLE`API_KEY_ELEVENLABS`

```python
import os
import glob
import sys

# Configuración — se reemplaza al copiar el script al directorio del usuario
API_KEY = ""
VOICE_ID = "TX3LPaxmHKxFdv7VOQHJ"
MODEL_ID = "eleven_v3"

# Directorio donde están los guion_parte_*.md
BASE_DIR = r"BASE_DIR_PLACEHOLDER"

try:
    from elevenlabs.client import ElevenLabs
except ImportError:
    print("Error: No se encontró la librería elevenlabs.")
    print("Ejecuta: pip install elevenlabs")
    sys.exit(1)

client = ElevenLabs(api_key=API_KEY)


def generate_audio():
    pattern = os.path.join(BASE_DIR, "guion_parte_*.md")
    script_files = sorted(glob.glob(pattern))

    if not script_files:
        print(f"No se encontraron archivos guion_parte_*.md en {BASE_DIR}")
        return

    print(f"Procesando {len(script_files)} partes del guion...")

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

    print("\n¡Proceso completado!")


if __name__ == "__main__":
    generate_audio()
```



Paso 4: Una vez tengamos los audios deberemos obtener los transcripts a partir de este script (adaptado)


```python
"""
Transcribe los audios 1.mp3, 2.mp3, 3.mp3 y 4.mp3 en Video2 con OpenAI Whisper cargando el modelo una sola vez.
"""
import json
import os
import sys

script_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(__file__)
if not script_dir:
    script_dir = "."

MODEL_SIZE = "base"   # base | small | medium | large  (medium da buen balance velocidad/precisión en español)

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

def transcribe_file(model, audio_name):
    AUDIO_PATH = os.path.join(script_dir, audio_name)
    if not os.path.exists(AUDIO_PATH):
        print(f"Saltando {audio_name} (no encontrado)")
        return

    if audio_name == "1.mp3":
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

    # -- JSON para Remotion ---------------------------------------------------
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
    print("OK JSON para Remotion   -> " + OUT_JSON)
    print("Total segmentos: " + str(len(segments)))
    print("Duracion total:  " + fmt_ts(result["segments"][-1]["end"]))

def main():
    print(f"Cargando modelo Whisper '{MODEL_SIZE}' una sola vez...")
    model = whisper.load_model(MODEL_SIZE)

    import glob
    mp3_files = sorted([os.path.basename(f) for f in glob.glob(os.path.join(script_dir, "*.mp3"))])
    for audio_name in mp3_files:
        transcribe_file(model, audio_name)

if __name__ == "__main__":
    main()
```


Paso 5: A partir de cada transcript deberas generar las diapositivas de cada parte de cada capitulo. Te dejo las indicaciones para generar esas diapositivas:


Actúa como un experto desarrollador Front-End y Diseñador de UI/UX especializado en visualización de datos y presentaciones interactivas de alto impacto.
Tu tarea es tomar el guion proporcionado por el usuario y transformarlo en una presentación HTML5 autónoma de una diapositivas (slides) cada 1 o 2 frases, segun consideres.
Instrucciones de Diseño y Comportamiento:
ESTRUCTURA:
Genera un único archivo HTML que contenga todo el CSS y JS necesario.
Mantén la estructura de layout: Diapositiva visual a la izquierda/centro (flex-grow) y Panel de texto/guion a la derecha (ancho fijo).
Incluye el reproductor de audio ('audio.wav') y los controles de navegación.
ESTILO VISUAL (MODO AZUL - "TECH BLUEPRINT"):
Paleta de Colores: Fondo principal en tonos Azules (Azul Real, Azul Marino Profundo o un degradado sutil de Azul Tecnológico, ej: bg-blue-900 a bg-slate-900).
Tipografía y Contraste: Texto CLARO (Blanco, Gris Hielo, Cian Pálido) para máxima legibilidad sobre el fondo azul. Usa fuentes modernas como 'Montserrat', 'Roboto' o 'Inter'.
Elementos UI:
Utiliza un estilo "Glassmorphism" técnico: cajas translúcidas con bordes sutiles en cian o blanco y sombras suaves.
Acentos: Usa Cian Eléctrico, Amarillo Neón o Blanco Brillante para destacar elementos sobre el fondo azul.
ANIMACIONES (CRUCIAL - FLUIDEZ Y TÉCNICA):
Implementa CSS Keyframes para dar vida a la presentación.
Fondo Animado: Crea un efecto de "Technical Blueprint" (Papel milimetrado o rejilla técnica) con líneas finas blancas o cian (con baja opacidad) que se mueven suavemente sobre el fondo azul.
Objetos: Iconos flotantes, engranajes que giran, flujos de datos representados por partículas sólidas o brillantes viajando por líneas de conexión.
añade iconos 3d
Las transiciones deben sentirse limpias, rápidas y profesionales.
CONTENIDO:
Centrate solo en el contenido que te envio, no añade diapositiva extra ni contenido extra.
Extrae frases clave para los títulos (grandes y llamativos).
Texto completo en el panel lateral derecho (Fondo semitransparente oscuro o azul profundo, texto claro).
Nota: si hay faltas de ortografia corrigelas
CÓDIGO BASE:
Usa el código proporcionado como base para la lógica (JS) y estructura, pero AJUSTA EL CSS para cumplir con el requisito de FONDO AZUL y LETRAS CLARAS.
Cambios específicos de CSS requeridos sobre el ejemplo:
body: de tonos claros a tonos Azules (ej. #0f172a, #1e3a8a o degradados similares).
#script-panel: fondo oscuro/azul translúcido (rgba(15, 23, 42, 0.95)) con borde sutil y texto claro.
.tech-title y textos: asegura que sean text-white o text-blue-100 para contraste.
.glass-box: ajusta el fondo para que sea blanco/azul muy translúcido (rgba(255,255,255,0.1)) que brille sobre el fondo azul.
.blueprint-grid (o .cyber-grid): cambia las líneas para que sean blancas/cian tenues sobre el fondo azul.

Usa el siguiente código 'Ejemplo.html' como base estricta para la funcionalidad (JS y estructura), pero MEJORA la creatividad de las animaciones CSS basándote en el estilo azul técnico solicitado.
Muy importante, añade iconos en movimiento en las diapositivas y animaciones.

ejemplo en: D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama\ejempl_slides.html


Paso 6: por cada archivo html modifica el archivo audio que se va a ejecutar por el archivo que corresponde a esa seccion.
