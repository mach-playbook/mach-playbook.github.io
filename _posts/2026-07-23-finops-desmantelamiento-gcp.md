---
lang: es
layout: post
title: "FinOps y Gestión del Ciclo de Vida: Desmantelamiento Seguro de Infraestructura Serverless en GCP"
description: "Aprende a desmantelar seguramente infraestructura serverless en GCP con Cloud Run y Cloud SQL, optimizando costos y evitando facturas innecesarias."
seo_title: "FinOps y Gestión del Ciclo de Vida"
author: leninmeza
date: 2026-07-23 00:00:00 -0600
categories: [DevOps & CI/CD]
tags: [cloud-native, data-engineering, finops, gcp, postgresql, qa-automation]
image:
  path: /assets/img/posts/2026-07-23-finops-desmantelamiento-gcp.png
mermaid: true
---

En la era del Cloud-Native, la facilidad para aprovisionar recursos a menudo conduce a la expansión descontrolada de la infraestructura y a facturas mensuales infladas. La práctica de FinOps (Operaciones Financieras en la Nube) exige que los ingenieros asuman la responsabilidad del ciclo de vida completo de las aplicaciones, desde el despliegue hasta el desmantelamiento (decommissioning) sistemático.

Este documento técnico detalla una metodología estructurada para el apagado de proyectos en Google Cloud Platform (GCP), centrándose específicamente en entornos que utilizan Cloud Run y Cloud SQL.

## El Desafío de la Facturación Automatizada

Los servicios gestionados y serverless, aunque eficientes operativamente, pueden incurrir en costos residuales significativos si no se desmantelan correctamente. Incluso cuando el tráfico de una aplicación en Cloud Run se reduce a cero, los componentes de almacenamiento subyacentes, las copias de seguridad automáticas de Cloud SQL y las direcciones IP estáticas reservadas continúan generando cargos.

Para detener completamente la facturación automatizada de un proyecto obsoleto, no basta con apagar las instancias; es necesario ejecutar una limpieza profunda y secuencial.

## Estrategia de Desmantelamiento por Fases

Un proceso de "teardown" seguro asegura que los datos críticos se preserven para auditorías futuras mientras se eliminan los componentes computacionales.

### Fase 1: Extracción de Datos y Dumps Lógicos
Antes de destruir cualquier instancia de base de datos, se debe garantizar la retención de datos.
1.  **Dumps Lógicos de Base de Datos:** En lugar de depender de los snapshots binarios nativos de Cloud SQL (los cuales desaparecen al eliminar la instancia o requieren mantener el proyecto activo), se deben crear *dumps* lógicos (por ejemplo, utilizando `pg_dump` para PostgreSQL o `mysqldump` para MySQL).
2.  **Almacenamiento en Frío:** Estos archivos deben descargarse localmente o migrarse a un *bucket* de Cloud Storage configurado con la clase de almacenamiento *Archive* o *Coldline*, asegurando un costo mínimo a largo plazo.

### Fase 2: Eliminación de Recursos Computacionales
Una vez que los datos están seguros y validados localmente:
1.  **Cloud Run:** Eliminar todas las revisiones activas y los servicios de Cloud Run. Asegurarse de purgar las imágenes de contenedor asociadas en el Artifact Registry o Container Registry para liberar el almacenamiento.
2.  **Cloud SQL:** Proceder a eliminar la instancia activa de Cloud SQL. Este es el paso crítico para detener los cargos por capacidad de procesamiento (vCPUs) y almacenamiento en discos de estado sólido (SSD).

### Fase 3: Limpieza de Red y Monitoreo
Los recursos de red "huérfanos" son una fuente común de facturación silenciosa.
*   Liberar cualquier IP externa estática que haya sido reservada.
*   Eliminar balanceadores de carga y reglas de reenvío asociadas al proyecto.
*   Revisar los registros de facturación de GCP (*Billing Reports*) 48 horas después del desmantelamiento para confirmar que los costos recurrentes se han aplanado a cero.

## Seguridad en la Era de la IA: Protección frente a Incidentes Reales

En el contexto de la implementación de soluciones MACH (Microservices, API-First, Cloud-Native, Headless), la seguridad no se limita a la protección de datos en reposo, sino también a la prevención de ataques que aprovechen la infraestructura para generar costos no autorizados. Un ejemplo reciente es el incidente de **DeepSeek ClickHouse leak**, donde la exposición de puertos como 8123 y 9000 sin autenticación permitió el acceso no autorizado a bases de datos analíticas. Este tipo de incidente resalta la importancia de implementar controles de acceso estrictos, especialmente durante el desmantelamiento de recursos.

El **OWASP LLM10 (Unbounded Consumption)** también representa un riesgo significativo en entornos de IA y procesamiento de datos. Este patrón de ataque se refiere a la explotación de servicios como Vertex AI y GPU en GCP, donde los atacantes pueden consumir recursos sin límites, generando costos excesivos y afectando la disponibilidad del sistema. Para mitigar esto, es fundamental establecer cuotas de presupuesto, implementar etiquetado FinOps y restringir el acceso a redes públicas, asegurando que los recursos no puedan ser accesados desde fuera de la VPC.

Durante el proceso de desmantelamiento, es esencial realizar una auditoría completa de los recursos para garantizar que no queden almacenes analíticos expuestos. Esto incluye verificar que los puertos no estén abiertos al mundo, que las credenciales no estén en circulación y que los recursos no estén configurados para permitir acceso no autorizado. La combinación de políticas de seguridad y controles de FinOps permite no solo reducir riesgos de seguridad, sino también optimizar el uso de recursos y cumplir con estándares de auditoría.

## Arquitectura Segura y Flujo de Control

```mermaid
flowchart TD
    A["Inventario Terraform GCP"] --> B["Verificador FinOps & Puertos Públicos"]
    B --> C["Cuarentena VPC / Revocación Credenciales"]
    C --> D["Decomiso Auditado"]
```

Este flujo representa una arquitectura segura y controlada para el desmantelamiento de recursos en GCP. El proceso comienza con un inventario detallado de los recursos gestionados por Terraform, seguido de una verificación de cumplimiento FinOps y de la exposición de puertos públicos. Luego, se coloca el entorno en cuarentena mediante la configuración de una VPC aislada y la revocación de credenciales. Finalmente, se lleva a cabo el desmantelamiento auditado, asegurando que no queden recursos expuestos o datos sensibles en circulación.

## Implementación Productiva y Controles de Endurecimiento

```hcl
# Cuota de presupuesto FinOps + Firewall Zero-Trust anti-exposición
resource "google_billing_budget" "ai_workloads_cap" {
  billing_account = var.billing_account_id
  display_name    = "Guardrail Consumo IA / Decomiso"
  amount {
    specified_amount {
      currency_code = "USD"
      units         = "500"
    }
  }
  threshold_rules { threshold_percent = 0.5 }
  threshold_rules { threshold_percent = 0.85 }
  threshold_rules { threshold_percent = 1.0 }
}

resource "google_compute_firewall" "deny_public_analytics_ports" {
  name      = "deny-public-analytics-clickhouse-ports"
  network   = google_compute_network.private_vpc.id
  direction = "INGRESS"
  priority  = 100

  deny {
    protocol = "tcp"
    ports    = ["8123", "9000", "5433"]
  }
  source_ranges = ["0.0.0.0/0"]
}
```

Este bloque de código en HCL define una política de seguridad y endurecimiento para un proyecto GCP, asegurando que los servicios estén habilitados, se establezcan cuotas de presupuesto y se implemente etiquetado FinOps. Además, se garantiza que los recursos no estén expuestos a redes públicas, lo cual es fundamental para prevenir incidentes de seguridad y cumplir con estándares de auditoría.

## Modos de Fallo en Producción y Matriz de Controles

- **Fallo 1: Exposición de puertos en bases de datos analíticas**  
  Este error puede llevar a la filtración de datos sensibles y a la exposición de recursos a atacantes externos.  
- **Fallo 2: Falta de cuotas de presupuesto en recursos serverless**  
  Puede resultar en costos no controlados y en la generación de facturas excesivas.  
- **Fallo 3: No etiquetar recursos con FinOps**  
  Complica la identificación de recursos obsoletos y dificulta el proceso de desmantelamiento.

| Fallo | Descripción | Control | Efecto de la mitigación |
|-------|-------------|--------|--------------------------|
| Exposición de puertos en bases de datos analíticas | Puertos como 8123 y 9000 sin autenticación | Configuración de reglas de firewall y autenticación | Prevención de accesos no autorizados y filtraciones de datos |
| Falta de cuotas de presupuesto en recursos serverless | No limitar el uso de recursos como Cloud Run o Cloud SQL | Establecer cuotas de presupuesto en GCP | Control de costos y prevención de sobrecostos |
| No etiquetar recursos con FinOps | Dificultad para identificar recursos obsoletos | Implementar etiquetado FinOps obligatorio | Facilita el proceso de desmantelamiento y mejora la visibilidad |

## Conclusión

El desmantelamiento seguro de infraestructura serverless en GCP es un proceso crítico para garantizar la optimización de costos, la seguridad de datos y la cumplimiento de estándares de auditoría. La combinación de prácticas FinOps, controles de seguridad y arquitecturas MACH permite no solo reducir riesgos de seguridad, sino también optimizar el uso de recursos. Para asegurar un proceso efectivo, es fundamental implementar políticas de etiquetado, establecer cuotas de presupuesto, restringir el acceso a redes públicas y realizar auditorías durante el desmantelamiento.

- [ ] Verificar que todos los recursos estén etiquetados con FinOps.
- [ ] Establecer cuotas de presupuesto en GCP para evitar sobrecostos.
- [ ] Configurar reglas de firewall para evitar la exposición de puertos en bases de datos.
- [ ] Implementar una auditoría completa durante el desmantelamiento.
- [ ] Garantizar que los recursos no estén expuestos a redes públicas.
