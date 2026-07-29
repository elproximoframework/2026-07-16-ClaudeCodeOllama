# Informe Técnico: Requisitos de Hardware para Kimi K3 y Kimi K2.7 Code

**Fecha:** 27 de Julio de 2026  
**Ubicación del Proyecto:** `D:\PropuestaCanalYoutube\2026-07-16-ClaudeCodeOllama`  
**Autor:** Antigravity AI  

---

## 1. Introducción

Los modelos **Kimi K3** y **Kimi K2.7 Code** de **Moonshot AI** representan la vanguardia de los modelos de pesos abiertos (open-weights) provenientes de China en 2026. Están diseñados bajo arquitecturas de **Mixture-of-Experts (MoE)** (Mezcla de Expertos) y destacan por su soporte nativo para ventanas de contexto gigantescas (1 millón de tokens) y capacidades de razonamiento lógico/código de nivel agéntico (planificación y ejecución de tareas complejas).

Sin embargo, debido a su inmensa escala, ejecutarlos en local plantea desafíos de hardware extremos que superan por mucho las capacidades de GPUs domésticas.

---

## 2. Requisitos de Hardware Detallados

### A. Kimi K3 (El Gigante Multimodal de 2.8 Billones de Parámetros)
Kimi K3 es el modelo insignia general de Moonshot AI liberado a finales de julio de 2026. Cuenta con **2.8 billones de parámetros** y capacidades de procesamiento de audio, video y texto a nivel local.

*   **Espacio en Disco Duro (Almacenamiento):** ~1.4 TB de espacio requerido (se recomienda SSD NVMe de alta velocidad debido a la carga inicial).
*   **VRAM / RAM Necesaria para Inferencia:**
    *   **En BF16 (Precisión Completa):** Requiere **~594 GB de VRAM** únicamente para mantener los pesos del modelo en memoria, sin contar el KV Cache para el contexto de 1M de tokens.
    *   **En Cuantización Extrema (ej. 4 bits):** Requiere entre **650 GB y 1 TB+ de VRAM** para operar de forma estable procesando ventanas de contexto largas.
*   **Hardware Recomendado para Despliegue:**
    *   Este modelo **no se puede ejecutar en un solo servidor de consumo ni en estaciones de trabajo comunes**.
    *   Requiere un **cluster empresarial de GPUs** con interconexión de alta velocidad (InfiniBand/NVLink). La configuración recomendada es de **64 o más aceleradoras de nivel empresarial** como:
        *   NVIDIA H100 (80GB VRAM)
        *   NVIDIA H200 (141GB VRAM)
        *   NVIDIA Blackwell B200

---

### B. Kimi K2.7 Code (Especializado en Desarrollo Agéntico de 1 Billón de Parámetros)
Diseñado específicamente para automatizar flujos complejos de desarrollo de software (coding agents), Kimi K2.7 cuenta con **1 billón de parámetros** bajo una arquitectura MoE optimizada para tareas de largo alcance.

*   **Espacio en Disco Duro (Almacenamiento):**
    *   **Precisión completa (BF16):** Más de **600 GB** de espacio en disco.
    *   **Cuantización dinámica a 2 bits (e.g. Unsloth):** Reduce el espacio a aproximadamente **325 GB**.
*   **VRAM / RAM Necesaria para Inferencia:**
    *   **En precisión completa:** ~610 GB de VRAM.
    *   **Cuantizado dinámicamente a 2 bits:** Requiere entre **310 GB y 350 GB** de memoria combinada (VRAM/RAM).
*   **Hardware Recomendado para Despliegue:**
    *   **Configuración Local Multi-GPU:** Un nodo de servidor equipado con **8 GPUs de alto nivel** (ej. 8x NVIDIA H200 de 141GB o 8x NVIDIA A100 de 80GB) para mantener el modelo y el KV Cache holgadamente.
    *   **Ejecución Híbrida (Offloading a RAM/NVMe):** Es posible cargar el modelo en máquinas con menos VRAM derivando capas a la RAM del sistema (mínimo 512 GB de RAM) o al disco NVMe (usando frameworks como vLLM o DeepSpeed). Sin embargo, la velocidad de respuesta cae por debajo de **1 token por segundo**, haciéndolo inviable para uso interactivo en tiempo real.

---

## 3. Tabla Comparativa de Requisitos

| Métrica / Requisito | Kimi K3 (General/Multimodal) | Kimi K2.7 Code (Código) |
| :--- | :--- | :--- |
| **Parámetros Totales** | 2.8 Billones (2.8T) | 1 Billón (1T) |
| **Arquitectura** | Sparse MoE (Mixture of Experts) | Sparse MoE (Mixture of Experts) |
| **Espacio Mínimo en Disco**| ~1.4 TB | ~600 GB (325 GB en Q2) |
| **VRAM Mínima (Cuantizado)**| **650 GB - 1 TB+** | **310 GB - 350 GB+** |
| **Infraestructura Mínima** | Cluster de 64+ GPUs empresariales | Nodo de 8x GPUs empresariales |
| **Ventana de Contexto** | 1.000.000 tokens (1M) | 1.000.000 tokens (1M) |
| **Público Objetivo** | Centros de Datos / Empresas BigTech | Servidores de Desarrollo / Clientes API |

---

## 4. Conclusión e Impacto para el Canal de YouTube

*   **¿Es posible ejecutar Kimi K3 o K2.7 en una GPU local de 8GB?**
    **No de forma nativa ni funcional.** Incluso con cuantización a 2 bits, el tamaño de Kimi K2.7 supera por más de 30 veces la capacidad de VRAM de una GPU de consumo (RTX 3060 Ti / 4060 Ti). Intentar cargarlo en RAM desbordaría el sistema operativo inmediatamente.
*   **Alternativa Recomendada para Pruebas en el Canal:**
    Para los videos del canal, la mejor estrategia pedagógica es:
    1.  **Ejecutar los agentes (como Claude Code) en local** sobre tu máquina.
    2.  **Redirigir la API de inferencia a proveedores de Cloud API económicos o gratuitos** que alojen estos modelos (como SiliconFlow, OpenRouter o las APIs oficiales de Moonshot), usando sus claves de API en lugar del puerto `11434` de Ollama.
    3.  Para demostraciones **100% locales**, seguir utilizando los líderes indiscutibles de bajo consumo: **Qwen 2.5/3.6 Coder (7B/14B)** y **DeepSeek-R1-Distill (8B/14B)**, los cuales se ejecutan de manera brillante en GPUs domésticas de 8GB/12GB/16GB de VRAM.
