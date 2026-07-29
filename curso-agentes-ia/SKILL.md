Me he propuesto el reto de construir un pipeline automatizado capaz de generar un curso interactivo completo de Inteligencia Artificial, con diapositivas animadas, locución sintética y transcripción sincronizada, en menos de 3 horas. Y ojo, porque el plan inicial era hacer todo esto ejecutando el agente Claude Code de forma cien por cien local en mi propia tarjeta gráfica. Si venís del vídeo anterior, recordaréis que ya generamos un curso de Claude Code en formato texto y os prometí que íbamos a intentar correr esta bestia en local. Os dejo los enlaces a esos vídeos en la descripción, junto con todos los repositorios actualizados.

El objetivo de este canal es claro: conocer el presente de la ingeniería para construir el futuro con Inteligencia Artificial. Y para este reto no estoy solo... Todo lo que vais a ver hoy es fruto de un trabajo mano a mano. Yo defino la idea original y la arquitectura base, se la planteo a la IA, ella me propone mejoras y optimizaciones, y yo las adapto. En esta locura me acompaña nuestra herramienta estrella, el agente Antigravity. Pero no os confundáis, aquí el humano sigue al mando. Trabajamos codo con codo, lidiando con bugs absurdos y peleando contra el reloj.

Antes de arrancar el cronómetro, quiero que entendáis la arquitectura técnica que he diseñado para hoy. Nuestro objetivo inicial es engañar al CLI de Claude Code. Claude Code es una herramienta de terminal de Anthropic diseñada para conectarse a sus servidores en la nube y usar modelos gigantes como Claude 3.5 Sonnet. Lo que queremos hacer es interceptar esas llamadas de red desde Windows y redirigirlas a un puerto local, concretamente el 11434, donde tendremos un contenedor Docker corriendo Ollama con un modelo de código abierto.

El gran cuello de botella aquí es el hardware. Mi gráfica es una RTX 3060 Ti con 8 Gigabytes de VRAM. Intentar meter un modelo con capacidades agénticas reales en 8 gigas de VRAM es como intentar aparcar una nave Starship de SpaceX en el garaje de tu casa. Tienes que comprimirlo, o "cuantizarlo", perdiendo precisión por el camino. Si el modelo local falla porque no es lo suficientemente inteligente para entender las complejas instrucciones de Claude Code, tenemos un plan B: una arquitectura de proxy inverso.

Este plan B consiste en levantar un microservicio llamado LiteLLM en ese mismo puerto local. LiteLLM actuará como un traductor universal en tiempo real. Claude Code le hablará en el protocolo de Anthropic, LiteLLM lo traducirá al protocolo de OpenAI, y lo enviará a la nube para que lo procese un modelo de terceros, en este caso, los nuevos y brutales modelos Kimi de Moonshot AI. Es como tener un centro de control de misión que intercepta la telemetría en un idioma y la retransmite a la nave en otro, todo en milisegundos y de forma transparente para el usuario.

¡Arrancamos el cronómetro! Tres horas por delante.

Lo primero es meterse al barro. Le pido a Antigravity que compruebe la VRAM de mi gráfica y levante el Docker con Ollama. Parece que lo hace rapidísimo, me dice que tengo la VRAM libre, solo 1 giga en uso por Windows. Levanta el contenedor, pero al intentar entrar a la interfaz de Open WebUI para probar el chat... no me acuerdo de la contraseña. Le digo a Antigravity que me la resetee. Se mete en la base de datos SQLite del contenedor, genera un hash con bcrypt y lo inyecta. Intento entrar... y error. "Invalid salt".

¿Qué ha pasado? Pues un bug ridículo. Resulta que Antigravity ejecutó el comando de inyección directamente en PowerShell. Y en PowerShell, cualquier cosa que empiece por el símbolo del dólar se interpreta como una variable. El hash de la contraseña estaba lleno de dólares, así que PowerShell se los comió todos, inyectando basura en la base de datos. Tuvimos que hacer un script en Python aparte para saltarnos a PowerShell y meter el hash limpio. Primer obstáculo superado.

Entro a la interfaz, le hago una pregunta al modelo Qwen 2.5 Coder de 7 Billones de parámetros y... ¡Pumba! "CUDA out of memory". El servidor crashea. Vuelvo a mirar la VRAM. Resulta que Windows, en su infinita sabiduría, me había fragmentado la memoria de vídeo porque tenía abiertos en segundo plano como ocho Paint, la aplicación de Fotos y el Clipchamp chupando RAM como si no hubiera un mañana. Mato todos los procesos, reinicio el contenedor y por fin, el modelo de 7B responde.

Quedan dos horas y media. Es el momento de conectar Claude Code. Le digo a Antigravity que configure las variables de entorno en Windows para que Claude apunte a nuestro Ollama local. Lanzamos un simple "di hola" y... error de conexión. `ECONNRESET`.

Resulta que Claude Code intenta conectarse usando el protocolo HTTP/2, pero nuestro humilde Ollama en Docker solo habla HTTP/1.1 en texto plano. Antigravity lo soluciona inyectando una variable de entorno para forzar el HTTP/1.1. Volvemos a probar. Nuevo error. Claude Code se queja de que el modelo "claude-opus-4-8" no existe. Claro, el CLI de Anthropic tiene los nombres de sus modelos hardcodeados. No acepta que le pidas un "Qwen". ¿La solución? Magia pura. Creamos un `Modelfile` en Ollama y hacemos un alias. Básicamente le ponemos una careta de Claude a nuestro Qwen local.

Lanzamos la prueba. Claude Code se conecta a nuestro Qwen de 7B local, le pide que busque en internet información sobre el vuelo 13 de la Starship y... decepción absoluta. El modelo nos devuelve un bloque de código JSON crudo simulando que escribe un archivo.

Aquí nos damos de bruces con la realidad de la ingeniería. Esto se llama "Tool-Call Adherence". Claude Code inyecta un prompt de sistema gigantesco, lleno de reglas estrictas en formato XML para que el modelo sepa cómo usar herramientas de la terminal. Un modelo de 7 billones de parámetros, al ver ese bloque de texto masivo, se satura. Es como darle el manual de vuelo de un cohete Raptor a un estudiante de primaria; entra en pánico y te devuelve una plantilla genérica.

Quedan dos horas. Decido subir la apuesta. Le digo a Antigravity: "Mata el contenedor, libera toda la VRAM, vamos a descargar Qwen 2.5 Coder de 14 Billones de parámetros". Son 9 gigas de descarga. Mientras esperamos, le pido a Antigravity que investigue qué hay de nuevo en HuggingFace. Descubrimos que los chinos de Moonshot AI acaban de sacar Kimi K3, un monstruo de 2.8 billones de parámetros, y Kimi K2.7 Code, especializado en agentes. Le pido un informe técnico de hardware para correr eso en local. Antigravity me lo genera y me dice que necesito un clúster de 64 GPUs empresariales H100 y casi un Terabyte de VRAM. Casi nada. Evidentemente, descartado para mi pobre 3060 Ti.

Termina la descarga del modelo de 14B. Hacemos los alias, configuramos todo, lanzo la misma consulta sobre la Starship a Claude Code apuntando a nuestro 14B local y... vuelve a fallar. Hace exactamente lo mismo. Devuelve un JSON inventado. Crisis mental.

Me tomo un café mientras miro la pantalla. Queda una hora y cuarto. Asumo la derrota local. Los modelos pequeños, por muy buenos que sean programando, no tienen la capacidad cognitiva para mantener el formato estricto de un agente autónomo complejo como Claude Code. Necesitamos un modelo de al menos 32 o 70 billones de parámetros, y eso no cabe en mi gráfica.

Pero no vamos a tirar la toalla. Si no podemos correr el cerebro en local, vamos a usar el plan B: la arquitectura de proxy. Le digo a Antigravity: "Cierra Ollama. Vamos a usar la API de Kimi en la nube, pero sin tocar la configuración de Claude Code".

Aquí es donde el trabajo en equipo brilla. Antigravity me guía para registrarme en la plataforma de Moonshot AI y sacar una API Key. Luego, instalamos LiteLLM en local. Creamos un archivo de configuración para que LiteLLM escuche en el puerto 11434 (el mismo de Ollama) y mapee las peticiones de Claude a los modelos Kimi K3 y Kimi Code en la nube.

Lanzo la consulta. La señal sale de Claude Code, engañado pensando que habla con Ollama, entra en LiteLLM, se traduce al formato de OpenAI, viaja a la nube de Kimi y... ¡Error! "Insufficient balance". La cuenta de Kimi está a cero. La cruda realidad del Cloud. Saco la tarjeta, recargo 10 euros a la velocidad de la luz, reinicio el proxy y vuelvo a lanzar.

¡Boom! Funciona. Kimi K3 analiza el prompt, se da cuenta de que no sabe nada del vuelo 13 de la Starship, emite una llamada a la herramienta de búsqueda web, LiteLLM la traduce, mi terminal ejecuta la búsqueda real en internet, le devuelve los datos a Kimi, y Kimi me escupe un resumen perfecto en español sobre el amerizaje suave del Super Heavy. Magia pura. Hemos creado un Frankenstein tecnológico que funciona a la perfección.

Quedan 45 minutos. Es la hora del despliegue final. El objetivo real del vídeo: crear el pipeline automatizado para generar el curso de IA.

Yo diseño la arquitectura de una "Skill" personalizada para Claude Code. Una Skill es básicamente un conjunto de instrucciones, prompts y scripts que le dan superpoderes al agente. Le paso a Antigravity mis indicaciones y él me estructura todo en una carpeta `.agents/skills/curso-agentes-ia`.

El pipeline tiene 6 pasos estrictos:
Primero, el agente debe leer mis apuntes en Markdown y generar un guion de 1500 palabras con tono de presentador carismático.
Segundo, debe segmentar ese guion en partes pequeñas cortando exactamente por los saltos de párrafo para no romper las frases.
Tercero, debe ejecutar un script de Python que hemos creado para llamar a la API de ElevenLabs y generar una locución de audio hiperrealista.
Cuarto, debe pasar ese audio por otro script de Python con el modelo Whisper de OpenAI para obtener una transcripción exacta y un JSON con los timestamps de cada palabra.
Quinto, debe inyectar todo esto en una plantilla HTML5 con CSS animado estilo "Tech Blueprint", fondo azul profundo, partículas y aspecto de panel de control.
Y sexto, sincronizar el audio con la aparición del texto en las diapositivas.

Todo esto, de forma autónoma. Le digo a Antigravity que lance el comando a través de Claude Code usando nuestra conexión a Kimi.

Y aquí, amigos, es donde la tensión se palpa. Vemos la terminal escupir logs. El agente lee la Skill. Empieza a crear la carpeta del Capítulo 1. Genera el guion. Lo divide. Llama a ElevenLabs. Veo aparecer los archivos `.mp3` en mi disco duro. Llama a Whisper. Aparecen los JSON con los milisegundos. Empieza a picar el código HTML y CSS de las diapositivas.

El reloj marca que quedan 5 minutos. Antigravity me confirma que la tarea ha terminado. El agente se apaga.

Abro el archivo `diapositivas_parte_1.html` en el navegador. Y esto que estáis viendo en pantalla es el resultado. El fondo azul con la cuadrícula técnica se mueve, el reproductor de audio está integrado, le doy al play y la voz sintética empieza a hablar mientras el texto del guion se va iluminando en el panel lateral perfectamente sincronizado. ¡Es una locura! Hace un año, coordinar la generación de texto, síntesis de voz, transcripción temporal y maquetación web nos habría llevado semanas de trabajo manual. Hoy, un agente de IA orquestado por otro agente de IA lo ha hecho en minutos.

Pero, como siempre en la ingeniería, hay que ser críticos. El proyecto funciona, sí, pero no es perfecto. Si os fijáis en las diapositivas, le pedí explícitamente que pusiera una o dos frases por slide para que fuera dinámico. Sin embargo, el modelo ha metido bloques de cuatro o cinco frases de golpe. Es un problema clásico de contexto. Al procesar todo el pipeline de forma secuencial en una sola pasada, el agente pierde el foco en los detalles finos del diseño UI/UX.

Y ahora quiero que penséis un poco... ¿Cómo solucionaríais esto?

Todo esto que habéis visto no es más que un prototipo, un ejemplo de lo que se puede hacer en 3 horas peleando contra los elementos. Hay muchísimo margen de mejora. Yo no sé vosotros, pero a mí la cabeza ya me está dando vueltas pensando en la siguiente iteración.

¿Queréis ver este proyecto llevado al extremo? ¿Queréis un vídeo donde optimicemos este pipeline buscando el modelo más eficiente en coste, donde con un solo prompt podamos tener el curso entero generado en menos de 15 minutos ejecutando múltiples agentes en paralelo, uno para el guion, otro para el código y otro para el audio, comunicándose entre sí? Dejadmelo en los comentarios, reventad el botón de like y suscribíos si no lo estáis.

Nos vemos en el próximo vídeo, construyendo el futuro. ¡Hasta la próxima!

*(Escena Post-Créditos)*
*(Se escucha el sonido de teclado rápido)*
A ver, no me podía ir a dormir con el TOC de las diapositivas llenas de texto. Fuera de tiempo, me he metido al barro con Antigravity, hemos ajustado el prompt de diseño en la Skill para forzar un split estricto por punto y seguido en el JavaScript del HTML. Mirad lo que se ha visto ahora... una frase por diapositiva, transiciones limpias. Ahora sí. Ahora sí me voy a dormir tranquilo. ¡Chao!

---
name: curso-agentes-ia
description: Automates the multi-step creation of the AI Agents HTML slide course. It guides the model through script generation, segmentation, ElevenLabs audio synthesis, Whisper transcription, and HTML/CSS blueprint-style interactive slide creation. Use when the user requests generating, editing, or working on the AI Agents HTML course modules, scripts, audios, or slides in D:\PropuestaCanalYoutube\2026-07-16-ClaudeCode\CursoClaudeCode_WebSearchIA.
---
# Curso de Agentes de IA - Skill de Automatización

Esta Skill permite automatizar paso a paso el proceso de generación de un curso didáctico sobre Inteligencia Artificial y Agentes. El curso final constará de guiones didácticos narrados, audios profesionales sintetizados, transripciones temporales y diapositivas interactivas en HTML5 con animaciones dinámicas y estilo "Tech Blueprint" (Modo Azul).

---

## Estructura de la Skill y Recursos

Todos los recursos y plantillas necesarios están organizados dentro del directorio de la Skill:

* **Guiones:** Prompts de sistema en [resources/script_writing_prompt.md](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/script_writing_prompt.md).
* **Diapositivas:** Instrucciones de diseño en [resources/slide_design_prompt.md](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/slide_design_prompt.md) y plantilla base en [resources/ejempl_slides.html](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/ejempl_slides.html).
* **Scripts Automatizados:**
  * Sintetizador ElevenLabs: [scripts/generate_audio.py](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/scripts/generate_audio.py).
  * Transcriptor Whisper: [scripts/transcribe_audio.py](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/scripts/transcribe_audio.py).

---

## Flujo de Trabajo en 6 Pasos (Capítulo por Capítulo)

Para cada capítulo (del 1 al 15) que se encuentre en los archivos fuente de `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCode\CursoClaudeCode_WebSearchIA`, debes ejecutar rigurosamente las siguientes fases:

### Paso 1: Creación de la Carpeta y Guionizado

1. Crea una carpeta dedicada para el capítulo dentro del directorio de trabajo:
   `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCode\CursoClaudeCode_WebSearchIA\capitulo_X` (donde X es el número de capítulo).
2. Lee el contenido fuente correspondiente al capítulo desde los archivos de módulos agrupados.
3. Inyecta el prompt de [script_writing_prompt.md](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/script_writing_prompt.md) y genera el archivo `guion_capitulo_X.md` en la carpeta del capítulo.
4. **Verificación:** Asegura que tenga entre 1500 y 1800 palabras, tono carismático, números ordinales escritos en palabras y sin metadatos de tiempo o notas editoriales.

### Paso 2: Segmentación del Guion

1. Toma `guion_capitulo_X.md` y divídelo en secciones que **no superen los 5000 caracteres** cada una.
2. Guarda cada sección como un archivo independiente: `guion_parte_1.md`, `guion_parte_2.md`, `guion_parte_3.md`, etc.
3. **Restricción crítica:** Corta los archivos en saltos de párrafo completos, nunca a mitad de frase.

### Paso 3: Generación del Audio Sintético (ElevenLabs)

1. Ejecuta el script de síntesis pasándole la ruta absoluta del directorio del capítulo:
   ```bash
   python d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/scripts/generate_audio.py d:/PropuestaCanalYoutube/2026-07-16-ClaudeCode/CursoClaudeCode_WebSearchIA/capitulo_X
   ```
2. Este script leerá automáticamente la clave `API_KEY_ELEVENLABS` de tu archivo `.env` en `2026-07-16-ClaudeCodeOllama` y convertirá los archivos `guion_parte_Y.md` en archivos de audio `guion_parte_Y.mp3`.

### Paso 4: Transcripción con Timestamps (Whisper)

1. Ejecuta el script de transcripción pasándole la ruta del directorio del capítulo:
   ```bash
   python d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/scripts/transcribe_audio.py d:/PropuestaCanalYoutube/2026-07-16-ClaudeCode/CursoClaudeCode_WebSearchIA/capitulo_X
   ```
2. Esto procesará todos los archivos `.mp3` y generará archivos de texto legibles (`transcript_guion_parte_Y.txt`) y estructuras JSON con timestamps exactos (`transcript_guion_parte_Y.json`).

### Paso 5: Generación de Diapositivas HTML

1. Lee las especificaciones de diseño en [slide_design_prompt.md](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/slide_design_prompt.md) y la estructura base del archivo [resources/ejempl_slides.html](file:///d:/PropuestaCanalYoutube/.agents/skills/curso-agentes-ia/resources/ejempl_slides.html).
2. Por cada parte `Y` del capítulo, genera una presentación interactiva en HTML5 autónoma llamada `diapositivas_parte_Y.html` en la carpeta del capítulo.
3. Asegura que incorpore:
   * El estilo visual "Tech Blueprint" (Fondo azul profundo, texto cian/blanco).
   * Animación CSS de la cuadrícula técnica de fondo y partículas.
   * El texto completo de la transcripción en el panel lateral derecho (`#script-panel`).
   * Iconos y gráficos temáticos en movimiento en la diapositiva izquierda.

### Paso 6: Vinculación final de Audio

1. Modifica cada archivo `diapositivas_parte_Y.html` generado para que su elemento `<audio>` apunte y reproduzca el archivo `guion_parte_Y.mp3` correspondiente.
2. Comprueba que al navegar de forma interactiva por las diapositivas, los timestamps del script JS de la página cambien sincrónicamente con el progreso del audio `.mp3`.
