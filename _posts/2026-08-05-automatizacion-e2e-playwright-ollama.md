---
layout: post
title: "Pipelines CI/CD Deterministas de Regresión Visual E2E con Playwright y Ollama"
description: "Optimiza pipelines CI/CD con Playwright y Ollama para pruebas E2E deterministas, reduciendo mantenimiento y mejorando estabilidad en flujos de integración."
seo_title: "Pipelines CI/CD Deterministas E2E con Playwright y Ollama"
date: 2026-08-05 14:00:00 -0600
lang: es
categories: [DevOps & CI/CD]
tags: [ai-engineering, ci-cd, qa-automation, devops, kubernetes]
image:
  path: /assets/img/posts/2026-08-05-automatizacion-e2e-playwright-ollama.png
mermaid: true
---

Las pruebas End-to-End (E2E) tradicionales suelen ser frágiles. Pequeños cambios en el DOM o en los selectores CSS pueden romper cientos de *scripts* de prueba, generando falsos positivos y cuellos de botella en los flujos de Integración Continua (CI). 

Para mitigar la "fatiga de mantenimiento" en QA, los ingenieros de software están combinando frameworks de automatización de última generación, como Playwright, con la inferencia de Modelos de Lenguaje Grande (LLMs) ejecutados localmente a través de Ollama.

## Playwright: Estabilidad y Ejecución Cross-Browser

Playwright ha superado a herramientas legacy gracias a su arquitectura fuera de proceso (out-of-process) y su comunicación directa con el navegador mediante el protocolo DevTools.

*   **Auto-espera (Auto-waiting):** A diferencia de *Selenium*, Playwright espera de forma inherente a que los elementos sean interactivos (visibles, habilitados, sin animaciones) antes de realizar una acción (clic, escritura). Esto elimina la necesidad de `Thread.sleep()` artificiales en el código.
*   **Aislamiento de Contextos:** Permite levantar múltiples contextos de navegador anónimos en milisegundos dentro de la misma instancia, ideal para probar flujos multi-usuario simultáneos en tiempo real (ej. aplicaciones de chat o juegos estratégicos sincronizados).

## Inyectando Inteligencia Artificial Local con Ollama

La dependencia estricta de selectores (`xpath`, `css`) es el talón de Aquiles de las pruebas. Al integrar Ollama, podemos correr modelos como `Llama 3` o `Mistral` directamente en el agente de CI (sin costos de API ni problemas de privacidad) para dotar al *script* de razonamiento heurístico.

### Casos de Uso Avanzados

1.  **Validación de Datos No Estructurados:**
    Supongamos que el test debe verificar que un ticket de soporte autogenerado tenga un tono "amable y resolutivo". En lugar de aserciones de cadenas de texto rígidas, Playwright extrae el texto del DOM y lo envía al modelo local en Ollama:
    ```javascript
    // Pseudo-código de Playwright + Ollama
    const ticketText = await page.locator('.ticket-body').innerText();
    const evaluation = await ollama.chat({
      model: 'mistral',
      messages: [{ role: 'user', content: `Evalúa si este texto es amable y resolutivo respondiendo solo YES o NO: "${ticketText}"` }]
    });
    expect(evaluation.message.content).toBe('YES');
    ```
2.  **Auto-reparación (Self-Healing) Básica:**
    Si un selector estricto falla, el *script* de Playwright puede capturar el HTML del componente actual, enviarlo a Ollama y pedirle que identifique el nuevo selector semántico más probable basándose en roles de accesibilidad (ARIA) o texto visible, permitiendo que la prueba continúe y reporte el cambio.

## Seguridad en la Era de la IA: Protección frente a Incidentes Reales

La integración de LLMs como Ollama dentro del pipeline CI/CD introduce nuevos riesgos cibernéticos que deben ser abordados con rigor. Según el OWASP LLM 2025, las vulnerabilidades más críticas en este contexto incluyen la **LLM01: Prompt Injection**, donde un atacante podría inyectar instrucciones maliciosas para manipular la salida del modelo; y la **LLM08: Vector/Embedding Weaknesses**, que puede permitir ataques de tipo *poisoning* si no se controla adecuadamente el contenido de los embeddings. Además, el CVE-2025-51471 (fuga de tokens) y el CVE-2025-48889 (copia arbitraria de archivos) son incidentes reales que han afectado a implementaciones inadecuadas de Ollama.

Para mitigar estos riesgos, es fundamental aplicar principios MACH: **Modularidad**, **APIs**, **Cloud** y **Harnessing AI**. La arquitectura debe incluir un contenedor Docker con red interna (`internal: true`) que evite la exposición externa del modelo. Además, se deben implementar límites de tokens para evitar flakiness en las respuestas generadas por el LLM. El uso de **loopback privado** y una **red Docker interna** reduce significativamente los riesgos de explotación remota o inyección maliciosa.

En cuanto a la protección contra *prompt injection*, se recomienda usar un sistema de validación de entrada que filtre cualquier contenido sospechoso antes de enviarlo al modelo. Esto puede incluir el uso de expresiones regulares para detectar patrones comunes en ataques, como cadenas con múltiples puntos o instrucciones ambiguas. Por otro lado, la protección contra *vector poisoning* requiere un control estricto sobre los datos que se utilizan para entrenar o alimentar al modelo, asegurando que no contengan información sensible ni sesgos peligrosos.

## Arquitectura Segura y Flujo de Control

```mermaid
flowchart TD
    CI_Job["CI Job (GitHub Actions)"] --> Contenedor_Playwright["Contenedor Playwright"]
    Contenedor_Playwright --> Red_Docker_Interna["Red Docker Interna (internal: true)"]
    Red_Docker_Interna --> Ollama_Loopback["Ollama Loopback (Sin Internet)"]

    subgraph "Playwright"
        A["Aserciones Visuales"] --> B["Captura de Snapshot"]
        C["Resultado de Test"] --> D["Salida al CI Job"]
    end

    subgraph "Ollama"
        E["Modelo Local Mistral"] --> F["Evaluación Heurística"]
        G["Respuesta Evaluada"] --> H["Feedback a Playwright"]
    end
```

## Implementación Productiva y Controles de Endurecimiento

```yaml
version: '3.8'

services:
  playwright-runner:
    image: mcr.microsoft.com/playwright:v1.40.0-focal
    container_name: playwright-runner
    build:
      context: .
      dockerfile: Dockerfile.playwright
    volumes:
      - .:/app
    networks:
      internal-network:
        aliases:
          - playwright-runner
    environment:
      PLAYWRIGHT_DOWNLOAD_HOST: https://npmmirror.com/mirrors/playwright
    command: npm install && npm run test
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3001"]
      interval: 5s
      timeout: 3s
      retries: 3

  ollama-local:
    image: ghcr.io/ollama/ollama:latest
    container_name: ollama-local
    build:
      context: .
      dockerfile: Dockerfile.ollama
    volumes:
      - .:/app
    networks:
      internal-network:
        aliases:
          - ollama-local
    environment:
      OLLAMA_HOST: http://ollama-local:11434
    ports:
      - "11434:11434"
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/api/tags"]
      interval: 5s
      timeout: 3s
      retries: 3

networks:
  internal-network:
    driver: bridge
    internal: true
```

## Modos de Fallo en Producción y Matriz de Controles

En un entorno real, se pueden presentar los siguientes modos de fallo:

1. **Fallo de Red Docker Interna:** Si el contenedor Ollama no puede comunicarse con Playwright debido a una configuración incorrecta del red `internal: true`, la evaluación heurística fallará.
2. **Exposición Inadecuada del Modelo:** Si se permite acceso externo al modelo en Ollama, podría ser explotado por un atacante mediante inyección de prompts o vector poisoning.
3. **Límites de Tokens Insuficientes:** Un modelo sin límite de tokens puede generar respuestas flaky que no cumplan con las expectativas del test.

| Modo de Fallo | Descripción | Control | Efecto |
|---------------|-------------|---------|--------|
| Red Docker Interna Incorrecta | No se establece correctamente la red interna | Configuración `internal: true` en el YAML | Aislamiento fallido, exposición del modelo |
| Exposición de Modelo | Acceso externo al contenedor Ollama | Uso de red interna y firewall | Vulnerabilidad a inyección de prompts |
| Límites de Tokens Insuficientes | El modelo genera respuestas no controladas | Establecer límites en la configuración del modelo | Flakiness en resultados de evaluación |

## Conclusión

La combinación de Playwright con Ollama representa una evolución significativa en las pruebas E2E, permitiendo un mayor nivel de inteligencia y adaptabilidad. Sin embargo, su implementación debe ser cuidadosamente planificada desde el punto de vista de la seguridad para mitigar riesgos como inyección de prompts o exposición no controlada del modelo. La arquitectura MACH, junto con principios cibernéticos basados en OWASP LLM 2025 y CVEs reales, garantiza una solución robusta y escalable.

- [ ] Verificar que el contenedor Ollama esté configurado correctamente para red interna
- [ ] Establecer límites de tokens en la configuración del modelo
- [ ] Implementar validaciones de entrada contra inyección de prompts
- [ ] Configurar healthchecks y timeouts adecuados en los servicios Docker
- [ ] Asegurarse de que todas las comunicaciones entre componentes ocurran dentro de una red interna aislada
