Me he propuesto el reto de construir un pipeline automatizado capaz de generar un curso interactivo completo de Inteligencia Artificial, con diapositivas animadas, locución sintética y transcripción sincronizada, en menos de 3 horas. Y ojo, porque el plan inicial era hacer todo esto ejecutando el agente Claude Code de forma cien por cien local en mi propia tarjeta gráfica. Si venís del vídeo anterior, recordaréis que ya generamos un curso de Claude Code en formato texto y os prometí que íbamos a intentar correr esta bestia en local. Os dejo los enlaces a esos vídeos en la descripción, junto con todos los repositorios actualizados.

El objetivo de este canal es claro: conocer el presente de la ingeniería para construir el futuro con Inteligencia Artificial. Y para este reto no estoy solo... Todo lo que vais a ver hoy es fruto de un trabajo mano a mano. Yo defino la idea original y la arquitectura base, se la planteo a la IA, ella me propone mejoras y optimizaciones, y yo las adapto. En esta locura me acompaña nuestra herramienta estrella, el agente Antigravity. Pero no os confundáis, aquí el humano sigue al mando. Trabajamos codo con codo, lidiando con bugs absurdos y peleando contra el reloj.

Antes de arrancar el cronómetro, quiero que entendáis la arquitectura técnica que he diseñado para hoy. Nuestro objetivo inicial es engañar al CLI de Claude Code. Claude Code es una herramienta de terminal de Anthropic diseñada para conectarse a sus servidores en la nube y usar modelos gigantes como Claude 5 Sonnet. Lo que queremos hacer es interceptar esas llamadas de red desde Windows y redirigirlas a un puerto local, concretamente el 11434, donde tendremos un contenedor Docker corriendo Ollama con un modelo de código abierto.

El gran cuello de botella aquí es el hardware. Mi gráfica es una RTX 3060 Ti con 8 Gigabytes de VRAM. Intentar meter un modelo con capacidades agénticas reales en 8 gigas de VRAM es como intentar aparcar una nave Starship de SpaceX en el garaje de tu casa. Tienes que comprimirlo, o "cuantizarlo", perdiendo precisión por el camino. Si el modelo local falla porque no es lo suficientemente inteligente para entender las complejas instrucciones de Claude Code, tenemos un plan B: una arquitectura de proxy inverso.

Este plan B consiste en levantar un microservicio llamado LiteLLM en ese mismo puerto local. LiteLLM actuará como un traductor universal en tiempo real. Claude Code le hablará en el protocolo de Anthropic, LiteLLM lo traducirá al protocolo de OpenAI, y lo enviará a la nube para que lo procese un modelo de terceros, en este caso, los nuevos y brutales modelos Kimi de Moonshot AI. Y una vez que hayamos conseguido comunicarnos comenzaremos a generar el curso de forma automática. Quiero destacar que mi forma de trabajar no es la que vamos a presentar en este ejemplo, este ejemplo es solo para que veamos un caso de uso con claude code y modelos en local y en la nube diferentes a los de anthropic. Vamos a ver todo el proceso.



¡Arrancamos el cronómetro! Tres horas por delante.

Lo primero es meterse al barro. Le pido a Antigravity que compruebe la VRAM de mi gráfica y levante un  Docker con Ollama, que habiamos creado en el anterior proyecto. Os dejo en la descripcion el enlace del video. Parece que lo hace rapidísimo, me dice que tengo la VRAM libre, solo 1 giga en uso por Windows. Levanta el contenedor.

Entro a la interfaz, le hago una pregunta al modelo Qwen 2.5 de 7 Billones de parámetros y... ¡Pumba! "CUDA out of memory". El servidor crashea. Vuelvo a mirar la VRAM. Resulta que Windows, en su infinita sabiduría, me había fragmentado la memoria de vídeo porque tenía abiertos en segundo plano como ocho Paint, la aplicación de Fotos y el Clipchamp chupando RAM como si no hubiera un mañana. Mato todos los procesos, reinicio el contenedor y por fin, el modelo de 7B responde.

Es el momento de conectar Claude Code. Le digo a Antigravity que configure las variables de entorno en Windows para que Claude apunte a nuestro Ollama local. Lanzamos un simple "di hola" y... error de conexión. `ECONNRESET`.

Resulta que Claude Code intenta conectarse usando el protocolo HTTP/2, pero nuestro humilde Ollama en Docker solo habla HTTP/1.1 en texto plano. Antigravity lo soluciona inyectando una variable de entorno para forzar el HTTP/1.1. Volvemos a probar. Nuevo error. Claude Code se queja de que el modelo "claude-opus-4-8" no existe. Claro, el CLI de Anthropic tiene los nombres de sus modelos hardcodeados. No acepta que le pidas un "Qwen". ¿La solución? Magia pura. Creamos un `Modelfile` en Ollama y hacemos un alias. Básicamente le ponemos una careta de Claude a nuestro Qwen local.

Lanzamos la prueba. Claude Code se conecta a nuestro Qwen de 7B local, le pide que busque en internet información sobre el vuelo 13 de la Starship y... decepción absoluta. El modelo nos devuelve un bloque de código JSON crudo simulando que escribe un archivo.

Aquí nos damos de bruces con la realidad de la ingeniería. Esto se llama "Tool-Call Adherence". Claude Code inyecta un prompt de sistema gigantesco, lleno de reglas estrictas en formato XML para que el modelo sepa cómo usar herramientas de la terminal. Un modelo de 7 billones de parámetros, al ver ese bloque de texto masivo, se satura. Es como darle el manual de vuelo de un cohete Raptor a un estudiante de primaria; entra en pánico y te devuelve una plantilla genérica. Esto ya lo comentamos en el anterior video, sabiamos que iba a ser imposible, pero habia que intentarlo.

Quedan dos horas. Decido subir la apuesta. Le digo a Antigravity: "Mata el contenedor, libera toda la VRAM, vamos a descargar Qwen 2.5 Coder de 14 Billones de parámetros". Son 9 gigas de descarga. Mientras esperamos, le pido a Antigravity que investigue qué hay de nuevo en HuggingFace. Descubrimos que los chinos de Moonshot AI acaban de sacar Kimi K3, un monstruo de 2.8 billones de parámetros, y Kimi K2.7 Code, especializado en agentes. Le pido un informe técnico de hardware para correr eso en local. Antigravity me lo genera y me dice que necesito un clúster de 64 GPUs empresariales H100 y casi un Terabyte de VRAM. Casi nada. Evidentemente, descartado para mi pobre 3060 Ti.

Termina la descarga del modelo de 14B. Hacemos los alias, configuramos todo, lanzo la misma consulta sobre la Starship a Claude Code apuntando a nuestro 14B local y... vuelve a fallar. Hace exactamente lo mismo. Devuelve un JSON inventado.

Me tomo un café mientras miro la pantalla. Queda una hora y media. Asumo la derrota local. Los modelos pequeños, por muy buenos que sean programando, no tienen la capacidad cognitiva para mantener el formato estricto de un agente autónomo complejo como Claude Code. Necesitamos un modelo de al menos 32 o 70 billones de parámetros, y eso no cabe en mi gráfica. 

Para este caso no vamos a tirar la toalla. Si no podemos correr el cerebro en local, vamos a usar el plan B: la arquitectura de proxy. Le digo a Antigravity: "Cierra Ollama. Vamos a usar la API de Kimi en la nube, pero sin tocar la configuración de Claude Code".

Aquí es donde el trabajo en equipo brilla. Antigravity me guía para registrarme en la plataforma de Moonshot AI y sacar una API Key. Luego, instalamos LiteLLM en local. Creamos un archivo de configuración para que LiteLLM escuche en el puerto 11434 (el mismo de Ollama) y mapee las peticiones de Claude a los modelos Kimi K3 y Kimi Code en la nube.

Lanzo la consulta. La señal sale de Claude Code, engañado pensando que habla con Ollama, entra en LiteLLM, se traduce al formato de OpenAI, viaja a la nube de Kimi y... ¡Error! "Insufficient balance". La cuenta de Kimi está a cero. La cruda realidad del Cloud. Saco la tarjeta, recargo 10 euros a la velocidad de la luz, reinicio el proxy y vuelvo a lanzar.




¡Boom! Funciona. Kimi K3 analiza el prompt, se da cuenta de que no sabe nada del vuelo 13 de la Starship, emite una llamada a la herramienta de búsqueda web, LiteLLM la traduce, mi terminal ejecuta la búsqueda real en internet, le devuelve los datos a Kimi, y Kimi me escupe un resumen perfecto en español sobre el amerizaje suave del Super Heavy. Magia pura. Hemos creado un Frankenstein tecnológico que funciona a la perfección.

Quedan 45 minutos. Es la hora del despliegue final. El objetivo real del vídeo: crear el pipeline automatizado para generar el curso de IA.

Yo diseño la arquitectura de una "Skill" personalizada para Claude Code. Una Skill es básicamente un conjunto de instrucciones, prompts y scripts que le dan superpoderes al agente. Le paso a Antigravity mis indicaciones y él me estructura todo en una carpeta `.agents/skills/curso-agentes-ia`.

El pipeline tiene 6 pasos estrictos:
Primero, el agente debe leer mis apuntes en Markdown y generar un guion de 1500 palabras con tono de presentador carismático.
Segundo, debe segmentar ese guion en partes pequeñas cortando exactamente por los saltos de párrafo para no romper las frases.
Tercero, debe ejecutar un script de Python que hemos creado para llamar a la API de ElevenLabs y generar una locución de audio hiperrealista.
Cuarto, debe pasar ese audio por otro script de Python con el modelo Whisper de OpenAI para obtener una transcripción exacta y un JSON con los timestamps de cada frase, esto será util para el siguiente paso.
Quinto, debe inyectar todo esto en una plantilla HTML5 con CSS animado estilo "Tech Blueprint", fondo azul profundo, partículas y aspecto de panel de control. Gracias a las marcas de tiempo las diapositivas iran cambiando automaticamente durante la visualizacion.


Todo esto, de forma autónoma. Le digo a Antigravity que lance el comando a través de Claude Code usando nuestra conexión a Kimi.

Y aquí, amigos, es donde la tensión se palpa. Vemos la terminal escupir logs. El agente lee la Skill. Empieza a crear la carpeta del Capítulo 1. Genera el guion. Lo divide. Llama a ElevenLabs. Veo aparecer los archivos `.mp3` en mi disco duro. Llama a Whisper. Aparecen los JSON con los milisegundos. Empieza a picar el código HTML y CSS de las diapositivas.

El reloj marca que quedan 5 minutos. Antigravity me confirma que la tarea ha terminado. El agente se apaga.

Abro el archivo `diapositivas_parte_1.html` en el navegador. Y esto que estáis viendo en pantalla es el resultado. El fondo azul con la cuadrícula técnica se mueve, el reproductor de audio está integrado, le doy al play y la voz sintética empieza a hablar mientras el texto del guion se va mostrando en el panel lateral perfectamente sincronizado. ¡Es una locura! Hace un año, coordinar la generación de texto, síntesis de voz, transcripción temporal y maquetación web nos habría llevado semanas de trabajo manual. Hoy, un agente de IA orquestado por otro agente de IA lo ha hecho en minutos.

Pero, como siempre en la ingeniería, hay que ser críticos. El proyecto funciona, sí, pero no es perfecto. Si os fijáis en las diapositivas, le pedí explícitamente que pusiera una o dos frases por slide para que fuera dinámico. Sin embargo, el modelo ha metido bloques de cuatro o cinco frases de golpe. Es un problema clásico de contexto. Al procesar todo el pipeline de forma secuencial en una sola pasada, el agente pierde el foco en los detalles finos del diseño UI/UX.

Y ahora quiero que penséis un poco... ¿Cómo solucionaríais esto?

Todo esto que habéis visto no es más que un prototipo, un ejemplo de lo que se puede hacer en 3 horas peleando contra los elementos. Hay muchísimo margen de mejora. 

¿Queréis ver este proyecto llevado al extremo? ¿Queréis un vídeo donde optimicemos este pipeline buscando el modelo más eficiente en coste, donde con un solo prompt podamos tener el curso entero generado en menos de 15 minutos ejecutando múltiples agentes en paralelo, uno para el guion, otro para el código, otro para el audio y uno por capitulo, comunicándose entre sí? Dejadmelo en los comentarios, reventad el botón de like y suscribíos si no lo estáis.

Nos vemos en el próximo vídeo, construyendo el futuro. ¡Hasta la próxima!
