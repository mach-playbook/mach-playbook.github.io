---
layout: post
title: "Infraestructura Inmutable y Despliegues Blue/Green en Google Cloud Run"
description: "La infraestructura inmutable y despliegues Blue/Green en Google Cloud Run garantizan estabilidad y escalabilidad en aplicaciones de producción."
seo_title: "Infraestructura Inmutable y Despliegues Blue/Green en Google Cloud"
date: 2026-07-31 15:00:00 -0600
lang: es
categories: [DevOps & CI/CD]
tags: [ci-cd, cloud-native, devops, gcp, kubernetes]
image:
  path: /assets/img/posts/2026-07-31-infraestructura-inmutable-despliegues-blue-green-cloud-run.png
mermaid: true
---

La promesa de los servicios serverless como Google Cloud Run es la escalabilidad instantánea. Sin embargo, en entornos de producción de misión crítica, desplegar nuevas versiones de una aplicación directamente sobre el tráfico en vivo es una receta para interrupciones del servicio. 

Para alcanzar la madurez en DevOps, los ingenieros deben adoptar el principio de la "Infraestructura Inmutable" combinado con estrategias basadas en liberación de tráfico, como los despliegues Blue/Green o Canary.

## El Principio de la Infraestructura Inmutable

En Cloud Run, cada vez que se despliega una nueva imagen de contenedor, se crea una *Revisión* inmutable. Esta revisión es una instantánea exacta del código y la configuración en ese instante de tiempo.
A diferencia de los servidores tradicionales donde se aplican parches sobre la marcha, si una revisión de Cloud Run presenta errores, no se repara; se descarta, y el tráfico se redirige inmediatamente a la revisión anterior (Rollback).

## Estrategia Blue/Green con Control de Tráfico

La división de tráfico nativa de Cloud Run permite realizar pruebas seguras en producción antes de comprometer al 100% de los usuarios.

1.  **Despliegue de la Versión Green (Nueva):** Mediante un pipeline de CI/CD (por ejemplo, GitHub Actions), la nueva imagen de contenedor se despliega en Cloud Run, pero se configura explícitamente para recibir el **0% del tráfico público**.
2.  **Validación Interna (Smoke Testing):** Se asigna una etiqueta de tráfico (Traffic Tag) a esta nueva revisión. Esto genera una URL interna dedicada (ej. `green---mi-servicio.run.app`) que el equipo de QA o los scripts de automatización pueden atacar para validar que las conexiones a la base de datos (Cloud SQL) y la lógica de negocio funcionen correctamente.
3.  **Conmutación (Cutover):** Una vez validada, el pipeline actualiza la configuración del servicio para enrutar el 100% del tráfico de la revisión Blue (Antigua) a la revisión Green. En Cloud Run, este cambio es atómico y ocurre sin pérdida de peticiones (Zero Downtime).

## El Desafío de las Migraciones de Bases de Datos

El verdadero reto en los despliegues Blue/Green no es el cómputo, sino el estado (State). Si la versión Green requiere un cambio destructivo en el esquema de la base de datos (por ejemplo, renombrar una columna en PostgreSQL), la versión Blue fallará instantáneamente.

Para solucionar esto, los cambios de esquema deben ser siempre retrocompatibles:
*   Fase 1: Añadir la nueva columna (Blue y Green funcionan).
*   Fase 2: Desplegar Green para que escriba en ambas columnas.
*   Fase 3: Backfill de datos antiguos.
*   Fase 4: Desplegar una nueva revisión que solo dependa de la nueva columna, y finalmente, eliminar la antigua.

## Seguridad en la Era de la IA: Protección frente a Incidentes Reales

En el contexto actual, donde los modelos de lenguaje y las arquitecturas basadas en IA son fundamentales para la operación empresarial, es crucial implementar contenedores inmutables que resistan ataques como *slopsquatting* o *supply chain attacks*. El incidente reciente relacionado con **LiteLLM** (CVE-2025-48889) reveló cómo una vulnerabilidad en la copia de archivos puede permitir a un atacante inyectar código malicioso durante el despliegue, comprometiendo así la integridad del modelo. Este tipo de incidente se alinea directamente con **OWASP LLM03 (Supply Chain)** y requiere una arquitectura MACH que garantice la inmutabilidad de los contenedores.

En Cloud Run, el uso de imágenes firmadas mediante *Cosign* o *Notary* asegura que solo se ejecuten imágenes cuya integridad ha sido verificada. Esto previene ataques como el *slopsquatting*, donde un atacante publica una dependencia falsa en PyPI o npm para interceptar actualizaciones críticas de modelos IA. Además, la configuración del **rootfs de solo lectura** y la asignación de usuarios no-root limitan significativamente el potencial de compromiso local dentro de los contenedores.

Para mitigar riesgos como *LLM01 (Prompt Injection)* o *LLM07 (System Prompt Leakage)*, es fundamental implementar una separación clara entre las capas de ejecución y la lógica del modelo. Esto se logra mediante el uso de VPCs privados para egress, lo que limita el acceso a recursos externos no autorizados.

## Arquitectura Segura y Flujo de Control

```mermaid
flowchart TD
    A["CI/CD Firma Digest (Cosign)"] --> B["Cloud Run Revisión Verde"]
    B --> C["Canary 10%"]
    C --> D["Promoción 100%"]
    D --> E["Revisión Azul (Antigua)"]

    subgraph "MACH"
        A
        B
        C
        D
        E
    end

    style MACH fill:#f5f5dc,stroke:black
```

## Implementación Productiva y Controles de Endurecimiento

```yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: mi-servicio
spec:
  template:
    spec:
      containers:
        - image: gcr.io/mi-proyecto/mi-imagen:v1.2.3
          ports:
            - containerPort: 8080
          envFrom:
            - configMapRef:
                name: mi-config-map
            - secretRef:
                name: mi-secret
      serviceAccountName: no-root-sa
      containers:
        - image: gcr.io/mi-proyecto/mi-imagen:v1.2.3
          ports:
            - containerPort: 8080
          envFrom:
            - configMapRef:
                name: mi-config-map
            - secretRef:
                name: mi-secret
      terminationGracePeriodSeconds: 5
      imagePullPolicy: IfNotPresent
      initContainers:
        - name: setup-readonly-rootfs
          image: gcr.io/cloud-run-samples/readonly-rootfs:v1.0
          command:
            - sh
            - "-c"
            - "mount --bind /etc/ssl/certs /etc/ssl/certs && mount --bind /usr/share/ca-certificates /usr/share/ca-certificates"
      volumes:
        - name: certs-volume
          secret:
            secretName: mi-secret-certs
  traffic:
    - percent: 10
      tag: canary
    - percent: 90
      tag: main
```

## Modos de Fallo en Producción y Matriz de Controles

En un entorno de producción, los siguientes escenarios pueden ocurrir:

- **Fallo de la Base de Datos:** Si una revisión Green no puede acceder a Cloud SQL debido a una mala configuración de red o credenciales incorrectas.
- **Inyección de Prompt Malicioso (LLM01):** Un atacante logra inyectar un prompt que altera el comportamiento del modelo, generando respuestas dañinas o no seguras.
- **Leakage de System Prompt (LLM07):** La revisión Green expone accidentalmente la configuración interna del sistema al cliente final.

| Modo de Fallo | Descripción | Control MACH | Mitigación |
|---------------|-------------|--------------|------------|
| Fallo de BD   | Revisión no puede conectar a Cloud SQL. | Red privada y VPC egress restringido | Validar conexión en Smoke Testing |
| Inyección de Prompt | Ataque que altera la salida del modelo IA. | Separación de capas, solo lectura rootfs | Uso de firmas digitales para imágenes |
| Leakage System Prompt | Exposición accidental de configuraciones internas. | Control de acceso y separación de roles | Configuración de headers HTTP y validación en runtime |

## Conclusión

La adopción de arquitecturas MACH, combinada con principios como la infraestructura inmutable y despliegues Blue/Green, es fundamental para garantizar una operación segura y escalable en entornos que integran IA. Estas prácticas no solo mejoran la resiliencia del sistema frente a fallos técnicos, sino también su capacidad de resistir ataques cibernéticos modernos.

- [ ] Validar todas las imágenes con firmas digitales antes del despliegue
- [ ] Implementar VPC egress restringido para limitar el acceso externo no autorizado
- [ ] Realizar pruebas de smoke testing internas en cada revisión nueva
- [ ] Configurar tráfico Blue/Green con escalado graduado y monitoreo continuo
- [ ] Documentar y auditar todas las revisiones mediante logs centralizados y análisis forense
