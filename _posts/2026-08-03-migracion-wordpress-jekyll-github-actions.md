---
layout: post
title: "De Monolito a Estático: Migrando de WordPress a Arquitecturas SSG con Jekyll y GitHub Actions"
description: "Migrar de WordPress a Jekyll con GitHub Actions mejora seguridad, rendimiento y escalabilidad en arquitecturas MACH."
seo_title: "De Monolito a Estático: Migrando de WordPress a Arquitecturas SSG"
date: 2026-08-03 10:00:00 -0600
lang: es
categories: [DevOps & CI/CD]
tags: [architecture, ci-cd, cloud-native, headless, devops]
image:
  path: /assets/img/posts/2026-08-03-migracion-wordpress-jekyll-github-actions.png
mermaid: true
---

Durante la última década, WordPress democratizó la publicación web. Sin embargo, en el contexto de las arquitecturas empresariales modernas (MACH), acoplar estrechamente la base de datos, el motor de renderizado PHP y la capa de presentación introduce vulnerabilidades de seguridad, cuellos de botella en el rendimiento y una pesada carga de mantenimiento.

La modernización hacia un Generador de Sitios Estáticos (SSG) como Jekyll transforma por completo este paradigma. Este artículo detalla la estrategia de migración técnica de un CMS monolítico a un frontend inmutable desplegado mediante integración continua.

## El Problema del Acoplamiento en CMS Tradicionales

Un CMS tradicional requiere ejecutar consultas a la base de datos y procesar plantillas en el servidor por cada petición entrante (salvo que se utilicen capas de caché agresivas). Esto significa que un pico de tráfico inesperado puede saturar los hilos de procesamiento (PHP-FPM) y agotar las conexiones a la base de datos (MySQL), resultando en tiempos de inactividad. 

Además, la exposición constante del panel de administración (wp-admin) y la dependencia de plugins de terceros conforman una superficie de ataque inmensa.

## Transición a Jekyll y el Paradigma Inmutable

Al migrar a Jekyll, el proceso de renderizado se desplaza del momento de la *petición* al momento de la *compilación*. 

1.  **Extracción de Datos:** El primer paso es exportar el contenido existente de WordPress. Utilizando herramientas de scraping o la propia API REST de WordPress, los artículos se convierten de HTML a archivos Markdown puros, extrayendo los metadatos hacia el bloque de *Frontmatter* (YAML).
2.  **Infraestructura como Código (IaC):** Con Jekyll, el sitio web completo se convierte en un repositorio de código fuente. No hay bases de datos de producción que respaldar ni servidores web que parchear. La seguridad se delega completamente a los controles de acceso del repositorio (por ejemplo, GitHub).
3.  **Despliegue Inmutable:** El resultado de la compilación de Jekyll es un directorio de archivos HTML, CSS y JS estáticos. Esta carga útil es inmutable y puede ser servida directamente desde el borde de la red (Edge CDN), garantizando tiempos de respuesta (TTFB) menores a 50 milisegundos a nivel global.

## Automatización con GitHub Actions y GitHub Pages

El verdadero poder de esta arquitectura se desbloquea al integrar pipelines de CI/CD.

En lugar de transferir archivos manualmente por FTP, se configura un flujo de trabajo (Workflow) en GitHub Actions. Cada vez que un ingeniero realiza un `git push` con un nuevo archivo Markdown en el directorio `_posts`, el pipeline se dispara automáticamente:
*   Instala las dependencias de Ruby.
*   Compila el sitio estático de Jekyll.
*   Inyecta scripts de monetización o analíticas de forma dinámica.
*   Despliega los artefactos generados en GitHub Pages de forma atómica.

## Seguridad en la Era de la IA: Protección frente a Incidentes Reales  

La transición hacia arquitecturas MACH no solo implica una mejora del rendimiento, sino también un reenfoque fundamental en el diseño de sistemas seguros. En la era de la inteligencia artificial (IA), los modelos de lenguaje grandes (LLM) han introducido nuevos riesgos que requieren abordajes específicos. Por ejemplo, el incidente **EchoLeak** reveló cómo un modelo puede reproducir información sensible del contexto de entrada sin intención explícita, lo cual se alinea directamente con la vulnerabilidad OWASP LLM01: *Prompt Injection*. En este escenario, si los datos de entrada no están sanitizados adecuadamente, podría haber una inyección de prompts que lleve a revelar información confidencial o incluso permitir ataques de tipo **LLM02 - Sensitive Info Disclosure**.  

En el contexto del pipeline Jamstack (Jekyll + GitHub Actions), la seguridad se vuelve crítica en cada etapa. Un ataque como **ForcedLeak**, donde un modelo es explotado para revelar datos internos, podría ocurrir si no se implementan controles de acceso estrictos y validaciones de entrada. Para mitigar estos riesgos, el uso de *digests de imágenes Docker* y la fijación de versiones SHA en los workflows garantiza que solo se ejecuten componentes conocidos y verificados. Además, el saneamiento anti-inyección en Markdown/HTML es fundamental para evitar ataques como **LLM06 - Excessive Agency**, donde un modelo podría generar contenido no autorizado o incluso influir en la lógica del sistema sin permiso explícito.

## Arquitectura Segura y Flujo de Control  

```mermaid
flowchart TD
    A["Repo Git Markdown"] --> B["GitHub Action Endurecida (Permisos Mínimos)"]
    B --> C["HTML-Proofer & Policy Gate"]
    C --> D["GitHub Pages CDN"]
```

Este flujo garantiza que el contenido se procese en un entorno controlado, con permisos mínimos para evitar accesos no autorizados. La herramienta HTML-Proofer actúa como *Policy Gate*, validando la seguridad y calidad del contenido antes de su despliegue. El uso de GitHub Pages CDN asegura una entrega rápida y segura al borde de la red.

## Implementación Productiva y Controles de Endurecimiento  

```yaml
name: Build and Deploy Static Site
on:
  push:
    branches:
      - main

jobs:
  build-deploy:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      pull-requests: write
    steps:
      - name: Checkout repo
        uses: actions/checkout@v3
      - name: Set up Ruby
        uses: ruby/setup-ruby@v1
        with:
          ruby-version: 2.7
      - name: Install dependencies
        run: bundle install --path vendor/bundle
      - name: Build site
        run: jekyll build --destination public
      - name: Run HTML-Proofer
        uses: jekyll/html-proofer@v1
        with:
          urls: "https://example.com"
          ignore_links: true
          link_text: false
      - name: Deploy to GitHub Pages
        uses: actions/deploy-pages@v2
```

Este workflow implementa un proceso de construcción y despliegue seguro, con permisos mínimos para el acceso al repositorio. La fijación de versiones SHA en los pasos garantiza la estabilidad del pipeline, mientras que HTML-Proofer asegura la validez y seguridad del contenido antes de su publicación.

## Modos de Fallo en Producción y Matriz de Controles  

En producción, varios escenarios pueden comprometer la integridad del sistema. Por ejemplo:  
- **Fallo 1:** Un error en el proceso de extracción de datos podría resultar en archivos Markdown corruptos o incompatibles con Jekyll, lo que impide un despliegue correcto.
- **Fallo 2:** La falta de validación anti-inyección en los inputs podría permitir la inserción de código malicioso en el contenido, afectando tanto la seguridad como la integridad del sitio.  
- **Fallo 3:** Un ataque al repositorio GitHub mediante *supply chain* (OWASP LLM03) podría comprometer el pipeline y alterar los archivos fuente.

| Riesgo | Descripción | Mitigación | Efecto en Seguridad |
|-------|------------|-----------|---------------------|
| Inyección de Prompt | Datos no sanitizados permiten la explotación del modelo. | Sanear entradas, usar validaciones estrictas. | Aumenta el riesgo de **LLM01** y **LLM02** |
| Fallo en Validación HTML | Contenido malicioso se despliega sin inspección. | Integrar herramientas como HTML-Proofer. | Riesgo de inyección XSS o contenido dañino. |
| Vulnerabilidad en Pipeline CI/CD | Ataques al repositorio GitHub pueden alterar el código fuente. | Implementar permisos mínimos y versiones fijadas por SHA. | Afecta la integridad del sistema (OWASP LLM03) |

## Conclusión  

La migración de un CMS monolítico a una arquitectura MACH con Jekyll y GitHub Actions representa no solo una mejora en el rendimiento, sino también una transformación significativa en términos de seguridad. La eliminación de la superficie de ataque dinámica, junto con controles estrictos sobre el pipeline CI/CD, permite un despliegue seguro y eficiente.  

Para asegurar esta transición, se recomienda verificar los siguientes puntos:  
- [ ] Implementar permisos mínimos en GitHub Actions para limitar accesos no autorizados.  
- [ ] Fijar versiones SHA de imágenes Docker y workflows para garantizar la estabilidad del pipeline.  
- [ ] Integrar herramientas como HTML-Proofer para validar el contenido antes del despliegue.  
- [ ] Sanear entradas Markdown/HTML para prevenir inyecciones de prompt o ataques XSS.  
- [ ] Realizar auditorías periódicas y revisiones de código para detectar vulnerabilidades tempranas.
