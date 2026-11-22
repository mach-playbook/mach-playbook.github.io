---
layout: post
title: "Arquitecturas MACH Serverless: Orquestando NestJS y PostgreSQL en Google Cloud Run"
description: "Optimiza tu backend con NestJS, PostgreSQL y Google Cloud Run en arquitecturas MACH Serverless para escalabilidad y rendimiento en producción."
seo_title: "Arquitecturas MACH Serverless"
date: 2026-08-04 09:00:00 -0600
lang: es
categories: [Data Engineering]
tags: [cloud-native, gcp, microservices, postgresql, data-engineering]
image:
  path: /assets/img/posts/2026-08-04-arquitecturas-mach-serverless-nestjs-postgresql.png
mermaid: true
---

En el diseño de backends modernos bajo el paradigma MACH (Microservices, API-first, Cloud-native, Headless), la elección del framework y la infraestructura de despliegue define la escalabilidad a largo plazo. NestJS ha surgido como el estándar empresarial para Node.js gracias a su arquitectura modular fuertemente tipada con TypeScript. Al combinar la rigurosidad de NestJS, la robustez de PostgreSQL y el auto-escalado de Google Cloud Run, obtenemos una plataforma de microservicios virtualmente indestructible.

Este artículo detalla los patrones arquitectónicos para desplegar esta triada tecnológica en entornos de producción de misión crítica.

## NestJS: Inyección de Dependencias y Modularidad

A diferencia de Express o Fastify (sobre los cuales se construye), NestJS impone una arquitectura de software predecible inspirada en Angular. 

*   **Abstracción de Controladores y Servicios:** NestJS fuerza la separación entre el enrutamiento HTTP (Controladores) y la lógica de negocio (Servicios). Esto resulta fundamental en arquitecturas API-first, donde un mismo servicio de facturación puede ser consumido por un controlador REST, un resolver de GraphQL o un microservicio gRPC, maximizando la reutilización del código.
*   **Inyección de Dependencias (DI):** Facilita la creación de pruebas unitarias (Unit Testing) inyectando *mocks* de repositorios de bases de datos, garantizando que el ciclo de Integración Continua (CI) valide la lógica de negocio sin requerir conexiones a infraestructura real.

## El Desafío del Pool de Conexiones Serverless (PostgreSQL)

Desplegar aplicaciones en Google Cloud Run introduce un reto significativo para las bases de datos relacionales. Al escalar horizontalmente de 0 a 1,000 instancias en segundos frente a un pico de tráfico, cada contenedor de NestJS intentará abrir su propio pool de conexiones hacia PostgreSQL. Esto puede agotar rápidamente el límite de conexiones concurrentes del motor de base de datos (típicamente `max_connections` en `postgresql.conf`), provocando caídas masivas del servicio.

Para mitigar este problema de *Connection Exhaustion*:

1.  **Cloud SQL Auth Proxy:** Utilizar el proxy de autenticación nativo de GCP en modo sidecar para gestionar túneles seguros y optimizar el multiplexado de red.
2.  **PgBouncer / Connection Pooling Centralizado:** Interponer una capa de PgBouncer (o habilitar el *connection pooling* integrado de Supabase/Cloud SQL) permite que miles de clientes efímeros compartan un número reducido de conexiones persistentes a nivel del servidor, protegiendo la RAM de la base de datos subyacente.
3.  **Tuning de TypeORM / Prisma:** Configurar el ORM dentro de NestJS para mantener un pool local muy agresivo (ej. máximo de 2 a 5 conexiones por contenedor de Cloud Run).

## Optimización de Tiempos de Arranque (Cold Starts)

Un problema recurrente en Node.js + Serverless es el *Cold Start* (tiempo de arranque en frío). NestJS, al inicializar su árbol de dependencias, puede ser pesado.

*   **Lazy Loading de Módulos:** En lugar de cargar todos los módulos (Catálogo, Usuarios, Facturación) al iniciar la aplicación, se debe implementar *Lazy Loading* para que NestJS instancie módulos específicos solo cuando reciben su primera petición HTTP.
*   **Optimización de Compilación:** Deshabilitar la emisión de decoradores en tiempo de ejecución para entornos de producción y utilizar empaquetadores como Webpack o esbuild para reducir el tamaño del contenedor final, disminuyendo el tiempo que tarda Cloud Run en descargar la imagen de Artifact Registry.

## Seguridad en la Era de la IA: Protección frente a Incidentes Reales

La integración de modelos de lenguaje con sistemas backend tradicionales introduce una serie de vulnerabilidades críticas que deben ser abordadas desde el diseño arquitectónico. Uno de los principales riesgos es el **Improper Output Handling (OWASP LLM05)**, donde un modelo puede generar contenido inadecuado o incluso malicioso al procesar solicitudes externas sin una validación estricta. Este problema se ha manifestado en incidentes reales como la explotación de LangGraph mediante **CVE-2025-67644**, donde consultas SQL no parametrizadas permitieron inyecciones que comprometieron datos sensibles.

Además, el uso indebido de frameworks como **LangChain** ha llevado a vulnerabilidades en la deserialización de objetos (CVE-2025-68664), lo cual puede ser aprovechado para ejecutar código remoto o manipular flujos de datos. Para mitigar estos riesgos, es fundamental implementar **DTOs estrictos** con `forbidNonWhitelisted: true` en NestJS y asegurar que todas las consultas a PostgreSQL sean parametrizadas mediante el uso de `1 USD`, `2 USD`, etc., evitando la concatenación dinámica de cadenas SQL.

En un entorno MACH, estos controles deben ser integrados desde el nivel más básico: en los controladores NestJS se debe aplicar una validación estricta sobre las entradas del cliente, mientras que en PostgreSQL se deben configurar permisos mínimos para cada usuario y evitar la exposición de información sensible como credenciales o estructuras internas.

## Arquitectura Segura y Flujo de Control

```mermaid
flowchart TD
    A["Payload Cliente / Agente"] --> B["NestJS ValidationPipe (Whitelist Esticto)"]
    B --> C["Caso de Uso Dominio"]
    C --> D["PostgreSQL Menor Privilegio"]
```

Este flujo representa el proceso de validación y procesamiento seguro en una arquitectura MACH. El cliente envía un payload que pasa por la capa de validación NestJS, donde se aplican reglas estrictas para asegurar que solo los campos permitidos sean aceptados. Posteriormente, este payload es procesado dentro del dominio de negocio y finalmente accede a PostgreSQL con permisos limitados, minimizando el riesgo de explotaciones.

## Implementación Productiva y Controles de Endurecimiento

```typescript
import { Controller, Body, Post } from '@nestjs/common';
import { ValidationPipe } from '@nestjs/common/pipes';
import { UsePipes } from '@nestjs/common';

interface CreateOrderDTO {
  customerId: string;
  items: Array<{
    productId: string;
    quantity: number;
  }>;
}

@Controller('orders')
export class OrdersController {
  constructor(private readonly orderService: OrderService) {}

  @Post()
  @UsePipes(new ValidationPipe({ whitelist: true, forbidNonWhitelisted: true }))
  createOrder(@Body() dto: CreateOrderDTO): Promise<void> {
    return this.orderService.create(dto);
  }
}

// En el servicio PostgreSQL
import { Repository } from 'typeorm';
import { InjectRepository } from '@nestjs/typeorm';

@Entity()
export class Order {
  @PrimaryGeneratedColumn('uuid')
  id: string;

  @Column({ type: 'text' })
  customerId: string;

  @OneToMany(() => OrderItem, item => item.order)
  items: OrderItem[];
}

@Injectable()
export class OrderService {
  constructor(
    @InjectRepository(Order)
    private readonly orderRepository: Repository<Order>,
  ) {}

  async create(dto: CreateOrderDTO): Promise<void> {
    const newOrder = this.orderRepository.create({
      customerId: dto.customerId,
      items: dto.items.map(item => ({
        productId: item.productId,
        quantity: item.quantity,
      })),
    });

    await this.orderRepository.save(newOrder);
  }
}
```

Este código muestra una implementación productiva de un controlador NestJS con validación estricta y un servicio que interactúa con PostgreSQL mediante consultas parametrizadas. La capa de validación asegura que solo los campos permitidos sean aceptados, mientras que el repositorio utiliza TypeORM para manejar las operaciones en la base de datos.

## Modos de Fallo en Producción y Matriz de Controles

1. **Inyección SQL por consultas no parametrizadas**: Si un atacante logra manipular los parámetros de una consulta, puede ejecutar comandos arbitrarios sobre PostgreSQL.
2. **Exposición de datos sensibles mediante respuesta inadecuada (Improper Output Handling)**: Un modelo IA podría generar contenido malicioso o exponer información interna si no se controlan las respuestas del backend.
3. **Fallo en la validación estricta**: Si el sistema permite campos adicionales, puede haber un riesgo de inyección de datos no autorizados.

| Riesgo | Descripción | Control | Efectividad |
|-------|-------------|--------|------------|
| Inyección SQL | Consultas dinámicas permiten la ejecución de comandos maliciosos. | Parametrización de consultas y uso de ORM. | Alta |
| Improper Output Handling | Contenido generado por IA puede exponer datos sensibles o ser inadecuado. | Validación estricta en NestJS con DTOs forzados. | Alta |
| Fallo en validación | Campos no permitidos pueden alterar el flujo de negocio. | Uso de `whitelist: true` y `forbidNonWhitelisted: true`. | Alta |

## Conclusión

La combinación de NestJS, PostgreSQL y Google Cloud Run ofrece una plataforma escalable y segura para desplegar microservicios en entornos MACH. La protección contra vulnerabilidades como el **Improper Output Handling (OWASP LLM05)** y la inyección SQL es fundamental, especialmente al integrar modelos de lenguaje con sistemas backend tradicionales. Implementar validaciones estrictas, consultas parametrizadas y permisos mínimos en PostgreSQL son pasos clave para garantizar la seguridad del sistema.

- [ ] Validación estricta mediante `class-validator` en todos los controladores.
- [ ] Consultas parametrizadas en todas las operaciones de base de datos.
- [ ] Configuración de permisos mínimos en PostgreSQL según el principio de menor privilegio.
- [ ] Uso del Cloud SQL Auth Proxy para proteger la conexión a la base de datos.
- [ ] Monitoreo continuo y auditoría de los flujos de entrada/salida.
