# Guía Técnica: Redirección de Claude Code a la API Cloud de Kimi (Moonshot AI)

**Ubicación del Proyecto:** `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama`  
**Fecha:** 27 de Julio de 2026  
**Autor:** Antigravity AI  

---

## 1. Introducción y Arquitectura de Integración

Dado que ejecutar los modelos gigantescos de Kimi (`K3` de 2.8T o `K2.7 Code` de 1T) en hardware local es inviable para la mayoría de los PCs, la alternativa recomendada es **redirigir las peticiones locales de Claude Code a la API en la nube de Kimi**.

### El desafío técnico
*   **Claude Code** solo habla el protocolo de la **API de Anthropic (`v1/messages`)**.
*   **Kimi API (Moonshot AI)** ofrece una API compatible con el formato de **OpenAI (`v1/chat/completions`)**.
*   **Solución:** Desplegaremos un micro-proxy local en Python llamado **LiteLLM**. Este proxy actuará como un traductor en tiempo real: recibirá los formatos de Claude y los convertirá a Kimi de manera transparente.

```
[ Terminal (Claude Code) ] --(Anthropic API)--> [ Local Proxy (LiteLLM:11434) ]
                                                       |
                                            (Traducción en tiempo real)
                                                       |
                                                       v
[ Moonshot Cloud API ] <--------(OpenAI API)-----------+
```

---

## 2. Paso 1: Registro y Obtención de la API Key en Kimi

Para utilizar los modelos en la nube de Moonshot AI (Kimi), debes registrarte en su plataforma de desarrollo:

1.  **Enlace de Registro:** Accede al portal oficial de desarrolladores:  
    👉 [**https://platform.moonshot.ai**](https://platform.moonshot.ai) (o su versión regional [https://platform.moonshot.cn](https://platform.moonshot.cn)).
2.  **Creación de Cuenta:** Puedes registrarte cómodamente utilizando una cuenta de Google.
3.  **Saldo Gratis:** Al registrarte por primera vez, Moonshot suele otorgar un pequeño saldo de cortesía en créditos (equivalente a unos 15 RMB / $2 USD), suficiente para realizar miles de consultas de desarrollo y pruebas para tus videos.
4.  **Generación de la Clave:**
    *   Una vez dentro del panel (Dashboard), dirígete a la sección **API Keys** en la barra lateral.
    *   Haz clic en **Create API Key**.
    *   Copia la clave generada (tendrá un formato similar a `sk-...`) y guárdala en un lugar seguro.

---

## 3. Paso 2: Configuración de LiteLLM (Traductor Local)

### 1. Instalación de LiteLLM en Windows
Abre una terminal normal en tu PC e instala la librería mediante `pip`:
```bash
pip install litellm
```

### 2. Creación del archivo de configuración
Crea un archivo llamado `litellm_config.yaml` en la carpeta `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama\` con el siguiente contenido:

```yaml
model_list:
  # Engañamos a Claude Code haciéndole creer que habla con Sonnet/Opus,
  # pero LiteLLM redirigirá el tráfico al modelo moonshot-v1-128k (con 128k de contexto)
  - model_name: claude-opus-5
    litellm_params:
      model: moonshot/moonshot-v1-128k
      api_key: os.environ/MOONSHOT_API_KEY

  - model_name: claude-opus-4-8
    litellm_params:
      model: moonshot/moonshot-v1-128k
      api_key: os.environ/MOONSHOT_API_KEY

  - model_name: claude-3-5-sonnet-20241022
    litellm_params:
      model: moonshot/moonshot-v1-128k
      api_key: os.environ/MOONSHOT_API_KEY
```

---

## 4. Paso 3: Lanzamiento del Proxy (El Truco del Puerto 11434)

Para evitar tener que reconfigurar las variables de entorno de Windows que ya apuntan a `http://localhost:11434`, podemos configurar LiteLLM para que escuche **exactamente en el puerto 11434** (el puerto estándar de Ollama).

Dado que el contenedor Docker de Ollama está apagado, este puerto está libre y podemos reutilizarlo.

### Instrucciones para levantar el proxy:

1.  Abre una terminal de PowerShell en la carpeta del proyecto.
2.  Establece tu API Key de Kimi en la sesión de terminal:
    ```powershell
    $env:MOONSHOT_API_KEY="tu_clave_api_de_kimi_aquí"
    ```
3.  Lanza el proxy de LiteLLM en el puerto `11434`:
    ```powershell
    litellm --config litellm_config.yaml --port 11434
    ```

Una vez ejecutado, LiteLLM quedará escuchando en segundo plano en `http://localhost:11434`.

---

## 5. Paso 4: Ejecución de Claude Code con Kimi Cloud

¡Listo! Con el proxy escuchando en el puerto de Ollama, ya puedes lanzar tu consulta de terminal normal de Claude Code. Este creerá que habla con un servidor local, pero en su lugar las solicitudes viajarán a la nube de Moonshot AI y procesarán el texto usando su potente motor Kimi:

```bash
claude -p "haz una pregunta de prueba para Kimi" --dangerously-skip-permissions --no-session-persistence
```

Esta arquitectura te proporciona:
1.  **Contexto Masivo de 128K:** El modelo `moonshot-v1-128k` procesará archivos y carpetas grandes con soltura.
2.  **Cero Consumo de GPU/VRAM:** Tu gráfica RTX 3060 Ti estará completamente libre (0% de uso) mientras programas, evitando bloqueos de memoria en tu PC.
3.  **Adherencia Perfecta de Herramientas:** Al ser un modelo cloud robusto de grado comercial, interpretará a la perfección las herramientas agénticas de Claude Code (búsqueda web, lectura de archivos, etc.) sin fallar en el formato.
