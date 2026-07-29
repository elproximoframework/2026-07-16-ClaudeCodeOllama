# Informe de Viabilidad: Límites del Sistema y Modelos Locales Recomendados para Claude Code

**Ubicación del Proyecto:** `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama`  
**Fecha:** 27 de Julio de 2026  
**Autor:** Antigravity AI  

---

## 1. Resumen de lo que se ha intentado hacer

Hemos configurado un entorno para ejecutar el agente de terminal **Claude Code** en local y sin costos, utilizando la compatibilidad nativa de **Ollama** con la API de Anthropic Messages:

1.  **Orquestación con Docker:** Desplegamos un contenedor de Ollama con soporte para GPU en la RTX 3060 Ti (8 GB VRAM).
2.  **Redirección de la API:** Modificamos las variables de entorno del sistema (`ANTHROPIC_BASE_URL` y `ANTHROPIC_API_KEY`) para desviar el tráfico de la terminal de Windows hacia el puerto `11434` de Ollama.
3.  **Configuración de Capas de Red y Bypass:**
    *   Forzamos el protocolo HTTP/1.1 con `NODE_FORCE_HTTP_1_1=1` para corregir los cuelgues por errores de conexión (`ECONNRESET`).
    *   Mapeamos alias de modelos oficiales de Claude (`claude-opus-5`, `claude-opus-4-8`, `claude-3-5-sonnet-20241022`) hacia los modelos locales usando archivos `Modelfile`.
4.  **Pruebas de Inferencia:** Evaluamos la ejecución de prompts con **Qwen 2.5 Coder 7B** y **Qwen 2.5 Coder 14B**.

---

## 2. Limitaciones Detectadas y Diagnóstico

Aunque la conexión técnica y el enrutamiento de red funcionan al 100%, la ejecución local presenta una limitación crítica: **la adherencia a las llamadas de herramientas (Tool-Call Adherence)**.

### ¿Por qué fallan los modelos locales pequeños (7B / 14B)?
*   **Complejidad del Prompt de Sistema:** Claude Code inyecta un prompt de sistema extremadamente denso y restrictivo que instruye al modelo a usar herramientas del CLI (lectura/escritura de archivos, ejecución de comandos, búsquedas web) utilizando formatos XML o esquemas JSON específicos.
*   **Falla de Formato ("Fallas Silenciosas"):** Los modelos de 7B y 14B parámetros, al ser expuestos a este prompt de sistema masivo, se confunden. En lugar de ejecutar la herramienta real (por ejemplo, disparar la herramienta `webSearch`), devuelven texto plano simulando la llamada en JSON (`{"name": "Write", ...}`), lo cual el CLI de Claude Code no puede interpretar. Como resultado, el agente no realiza ninguna acción y la sesión se rompe.
*   **Cuantización Agresiva:** Para meter el modelo en los 8 GB de VRAM de la gráfica, dependemos de cuantizaciones de 4 bits. Esto reduce ligeramente la capacidad del modelo para seguir instrucciones de sintaxis estrictas (como los esquemas JSON de llamadas a funciones).

---

## 3. ¿Qué modelos locales funcionan bien con Claude Code?

Para que un modelo local funcione de forma efectiva como agente de desarrollo con Claude Code, necesita una **excelente capacidad de razonamiento lógico y soporte nativo y robusto para Function Calling/Tool Use**.

Los modelos de pesos abiertos recomendados en el ecosistema actual son:

### 1. Modelos de Nivel Medio (Equilibrio entre Velocidad y Capacidad)
Estos modelos requieren una GPU de gama media/alta con al menos **16 GB o 24 GB de VRAM** para cargarse por completo en local:
*   **Qwen 2.5/3.6 Coder 32B (o Qwen 3.6 35B MoE):** Es la mejor opción en la categoría media. Ha sido ampliamente entrenado en llamadas a APIs y posee la capacidad cognitiva para procesar prompts del sistema complejos sin fallar en el formato de salida.
*   **Codestral 22B / Devstral 24B:** Modelos diseñados por Mistral AI específicamente para tareas de codificación agéntica. Tienen una gran adherencia al formato de herramientas y un excelente soporte multilingüe.
*   **GLM-4.7-Flash / GLM-4-9B-Chat:** Modelos excepcionalmente optimizados en el formateo de llamadas a herramientas, capaces de mantener el orden lógico de las instrucciones de Claude Code incluso en tamaños más reducidos.

### 2. Modelos de Nivel Superior (Inferencia de Calidad Profesional)
Para igualar el comportamiento de *Claude 3.5 Sonnet* en la nube, se requiere un modelo de gran escala:
*   **Llama 3.3 70B / Llama 4 Scout:** Ofrecen una adherencia casi perfecta a esquemas de herramientas y un razonamiento de contexto de alta calidad para refactorizaciones en múltiples archivos.
*   **DeepSeek-R1 (671B MoE) / DeepSeek V4 Pro:** Mediante su razonamiento analítico Chain-of-Thought, logran planificar y ejecutar herramientas complejas de desarrollo con una precisión inigualable.

---

## 4. Requisitos de Hardware Necesarios para Ejecución Fluida

Para ejecutar de forma local y fluida los modelos que sí son viables con Claude Code, se recomiendan los siguientes perfiles de hardware:

### Perfil A: Estación de Trabajo Avanzada (Para Modelos de 24B a 35B)
*Este perfil es ideal para correr `Qwen 3.6 35B MoE` o `Codestral 22B` con excelente velocidad.*

*   **GPU (VRAM):** Mínimo **24 GB de VRAM** dedicada.
    *   *Opciones recomendadas:* NVIDIA GeForce RTX 3090, RTX 4090, o GPUs profesionales como la NVIDIA RTX A5000 / A6000.
*   **RAM del Sistema:** 32 GB o 64 GB de RAM.
*   **Procesador:** CPU de 8 núcleos o superior (Intel i7/i9 o AMD Ryzen 7/9 de última generación).
*   **Almacenamiento:** SSD NVMe M.2 de alta velocidad (velocidades de lectura de 5000+ MB/s).

### Perfil B: Estación de Trabajo Profesional / Dual-GPU (Para Modelos de 70B)
*Este perfil permite ejecutar `Llama 3.3 70B` de forma local a velocidades comerciales (>15 tokens/seg).*

*   **GPU (VRAM):** Mínimo **48 GB de VRAM** combinada.
    *   *Opciones recomendadas:* Configuración dual de **2x NVIDIA RTX 3090 / 4090** conectadas, o aceleradoras profesionales equivalentes.
*   **RAM del Sistema:** 128 GB de RAM.

### Perfil C: Arquitectura Unificada (Apple Silicon)
*Una de las formas más rentables y eficientes de ejecutar modelos grandes locales en 2026 debido a la memoria compartida.*

*   **Hardware recomendado:** Mac Studio o MacBook Pro con procesador M3 Max / M4 Ultra y **128 GB o 192 GB de Memoria Unificada**. 
*   **Beneficio:** Permite asignar hasta 100 GB+ de memoria unificada directamente como VRAM para cargar modelos gigantes como `Llama 3.3 70B` o incluso destilados pesados de `DeepSeek-R1 (32B/70B)` con ventanas de contexto amplias.

---

## 5. Conclusión y Estrategia de Contenido para YouTube

Para tus videos, la mejor narrativa didáctica que puedes plantear es:

1.  **Mostrar las Limitaciones:** Grabar cómo los modelos locales de consumo de 7B y 14B fallan de forma agéntica (devolviendo JSONs simulados) debido a la complejidad del prompt oficial de Claude Code.
2.  **Explicar la Barrera del Hardware:** Detallar que para que un agente autónomo de terminal actúe con seguridad en local, se necesita un modelo de al menos **32B o 70B parámetros**, lo que traslada la necesidad a tarjetas como la RTX 3090/4090 o Mac Studios de alta gama.
3.  **La Solución Híbrida Inteligente:** Mostrar cómo puedes disfrutar de lo mejor de ambos mundos:
    *   Mantener el agente **Claude Code en local** en tu terminal (para que tenga acceso a tu sistema de archivos, git, compiladores locales, etc.).
    *   Redirigir las llamadas de inferencia a una API en la nube para el modelo de razonamiento (como *Claude 3.5 Sonnet* o *DeepSeek-R1* en la nube), logrando una velocidad, inteligencia y agilidad insuperables con un costo mínimo por token.
