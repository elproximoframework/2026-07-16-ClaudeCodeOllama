# Informe Técnico: Integración Local de Claude Code con Ollama (RTX 3060 Ti)

**Fecha:** 27 de Julio de 2026
**Ubicación del Proyecto:** `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama`
**Entorno de Hardware:** GPU NVIDIA GeForce RTX 3060 Ti (8 GB VRAM)
**Plataforma:** Windows 11 (WSL2 + Docker Desktop)

---

## 1. Introducción y Arquitectura

**Claude Code** es el agente autónomo de terminal oficial de Anthropic. Por defecto, está diseñado para conectarse a los servidores en la nube de Anthropic y utilizar modelos comerciales como *Claude 3.5 Sonnet*.

Sin embargo, a partir de las versiones recientes de **Ollama**, la plataforma ofrece **compatibilidad nativa con la API de Anthropic Messages**. Esto nos permite redirigir el tráfico de Claude Code desde la terminal de Windows hacia nuestro servidor de Ollama local (que corre encapsulado en Docker), logrando un entorno de desarrollo agéntico completamente **local, gratuito y privado**.

### Diagrama de Conectividad:

```
[ Terminal Host (Windows) ] --(HTTP/1.1)--> [ Puerto 11434 (Host) ]
                                                   | (Port Forwarding)
                                                   v
[ Contenedor Docker (Ollama) ] <---------- [ WSL2 VM (Docker Engine) ]
```

---

## 2. Los Retos Técnicos y sus Soluciones

Durante la configuración inicial bajo Windows y Docker, nos enfrentamos a dos problemas críticos que deben resolverse para que la integración sea exitosa:

### ⚠️ Problema A: Error de Conexión `ECONNRESET`

Al redirigir Claude Code a `http://localhost:11434`, el cliente Node.js de Anthropic intenta negociar conexiones usando **HTTP/2** por defecto. El servidor de Ollama corriendo en Docker no soporta HTTP/2 en texto plano (cleartext), lo que provoca que la conexión se cierre abruptamente.

* **Solución:** Forzar el uso de HTTP/1.1 estableciendo la variable de entorno de Node.js:
  ```powershell
  $env:NODE_FORCE_HTTP_1_1="1"
  ```

### ⚠️ Problema B: Restricción de Nombres de Modelos en el CLI

El CLI de Claude Code tiene validaciones internas y solo permite solicitar nombres de modelos oficiales de Anthropic (como `claude-3-5-sonnet-20241022` o el nuevo `claude-opus-4-8`). Si intentamos pasar `--model qwen2.5-coder:7b`, el cliente lo rechaza o devuelve un error indicando que el modelo no existe.

* **Solución (Aliasing en Ollama):** En lugar de intentar forzar al CLI a usar nombres de modelos de Ollama, creamos alias dentro de nuestro servidor local de Ollama con los nombres que espera Claude. Así, cuando Claude solicite `claude-opus-4-8`, Ollama lo mapeará transparentemente a nuestro modelo de código local `qwen2.5-coder:7b`.

---

## 3. Guía Paso a Paso para la Configuración

### Paso 1: Asegurar que el Contenedor de Ollama está activo

El servidor de Ollama debe estar ejecutándose en Docker con soporte de GPU:

```bash
docker start ollama_local
```

*(Puedes verificar que responde desde el navegador o terminal en `http://localhost:11434/api/tags`)*.

### Paso 2: Crear los Alias del Modelo en Ollama

1. Crea un archivo llamado `Modelfile.alias` en la carpeta de datos de Ollama (`D:\PropuestaCanalYoutube\H-2026-06-16-ModeloLLMLocal\ollama_data\Modelfile.alias`) con el siguiente contenido:
   ```dockerfile
   FROM qwen2.5-coder:7b
   ```
2. Ejecuta los comandos en la terminal de Windows para crear los alias dentro del contenedor:
   ```bash
   # Crear el alias para el modelo Opus predeterminado
   docker exec ollama_local ollama create claude-opus-4-8 -f /root/.ollama/Modelfile.alias

   # Crear el alias para el modelo Sonnet
   docker exec ollama_local ollama create claude-3-5-sonnet-20241022 -f /root/.ollama/Modelfile.alias
   ```

### Paso 3: Configurar las Variables de Entorno en el Host (Windows)

Para desviar a Claude Code hacia el servidor local, configura estas variables de entorno en tu terminal antes de lanzar el agente:

* **En PowerShell (Sesión temporal):**

  ```powershell
  $env:ANTHROPIC_BASE_URL="http://localhost:11434"
  $env:ANTHROPIC_API_KEY="ollama"
  $env:NODE_FORCE_HTTP_1_1="1"
  ```
* **En CMD (Sesión temporal):**

  ```cmd
  set ANTHROPIC_BASE_URL=http://localhost:11434
  set ANTHROPIC_API_KEY=ollama
  set NODE_FORCE_HTTP_1_1=1
  ```
* **Configuración Permanente (Recomendado para desarrollo cómodo):**
  Añade estas variables a las Variables de Entorno de tu usuario en Windows:

  1. Presiona `Win + R`, escribe `sysdm.cpl` y ve a la pestaña **Opciones avanzadas**.
  2. Haz clic en **Variables de entorno**.
  3. En las variables de usuario, crea tres nuevas variables:
     * Nombre: `ANTHROPIC_BASE_URL` | Valor: `http://localhost:11434`
     * Nombre: `ANTHROPIC_API_KEY` | Valor: `ollama`
     * Nombre: `NODE_FORCE_HTTP_1_1` | Valor: `1`

### Paso 4: Ejecutar Claude Code

Una vez configuradas las variables, abre una nueva terminal en la carpeta del proyecto que quieras analizar y ejecuta el comando normal de Claude:

```bash
# Iniciar sesión interactiva local
claude

# O bien, realizar una consulta rápida de una sola línea (modo no interactivo)
claude -p "explica brevemente qué hace este repositorio" --no-session-persistence
```

---

## 4. Limitaciones Conocidas y Recomendaciones

1. **Capacidad Agéntica de Modelos de 7B:**
   Aunque esta integración técnica funciona al 100%, los modelos pequeños como `qwen2.5-coder:7b` pueden tener dificultades para formatear correctamente las llamadas a herramientas (tool calls) siguiendo los esquemas de XML estrictos requeridos por Claude Code. Es posible ver respuestas del modelo en formato JSON crudo en lugar de la ejecución real del comando de terminal.
2. **Uso de Modelos Superiores:**
   Para un uso productivo local real de Claude Code, se recomienda utilizar un modelo con mayor capacidad de seguimiento de instrucciones complejas, como:
   * `qwen2.5-coder:14b` o `qwen2.5-coder:32b` (si el hardware y la VRAM lo permiten).
3. **Cómo volver a la API oficial en la nube:**
   Si deseas volver a usar la API oficial de Anthropic (con Claude 3.5 Sonnet en la nube), simplemente elimina o desestablece las variables de entorno de tu terminal o sistema.
