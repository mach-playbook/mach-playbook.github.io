---
layout: post
title: "GraphQL Federation en Comercio Headless: Unificando Microservicios MACH con un Supergraph"
description: "GraphQL Federation unifica microservicios MACH en un supergraph, simplificando la integración frontend y optimizando la experiencia del usuario."
seo_title: "GraphQL Federation en Comercio Headless"
date: 2026-08-25 09:00:00 -0600
lang: es
categories: [API Design]
tags: [api-first, architecture, headless, microservices, cloud-native]
image:
  path: /assets/img/posts/2026-08-25-graphql-federation-comercio-headless-mach.png
mermaid: true
---

Las arquitecturas MACH para comercio electrónico presentan un dilema clásico: los microservicios independientes maximizan la modularidad y la velocidad de despliegue individual, pero complican enormemente la experiencia del frontend. Un componente de página de producto necesita datos de catálogo (del PIM), precios (del motor de precios), inventario (del WMS), reviews (del servicio de reviews) y recomendaciones (del motor de ML). Sin una capa de agregación, el frontend debe hacer 5 llamadas HTTP independientes con toda la complejidad de manejo de errores, timeouts y cacheo que eso implica.

**GraphQL Federation** (o Federated GraphQL) es la solución arquitectónica que resuelve este problema en el contexto MACH. En lugar de un GraphQL monolítico o múltiples APIs GraphQL desconectadas, la Federation permite a cada microservicio exponer su propio subgraph (una porción del schema GraphQL) que luego se compone automáticamente en un **Supergraph** unificado que el frontend consume como si fuera una sola API.

## El Problema: N+1 de APIs en Comercio Headless

Antes de explorar la solución, vale la pena cuantificar el problema que GraphQL Federation resuelve en el contexto del comercio headless MACH.

Considera la página de listado de productos (PLP) de una tienda con arquitectura MACH típica. Para renderizar 24 productos con sus precios, disponibilidad, imágenes y badges de promoción, el frontend necesita en una arquitectura sin Federation: una llamada al PIM para obtener los datos básicos de los 24 productos, una llamada al motor de precios con los 24 SKUs para obtener precios y descuentos, una llamada al WMS para verificar disponibilidad de los 24 productos, una llamada al CDN o servicio de imágenes para las URLs optimizadas, y una llamada al servicio de promociones para los badges activos.

Esto es 5 llamadas en paralelo con 120 roundtrips de datos, complejidad de cacheo distribuida entre el frontend y el BFF, y lentitud perceptible para el usuario en redes móviles. Si el servicio de precios tarda 800ms, toda la página se bloquea.

Con GraphQL Federation, el frontend hace **una sola query** al Supergraph que internamente orquesta las llamadas a los subgraphs, aplica el cacheo correcto a nivel de campo, y retorna exactamente los datos que el frontend necesita, sin over-fetching ni under-fetching.

## Como Funciona la GraphQL Federation

La Federation (especificamente la Apollo Federation v2, que es el estandar de facto) funciona mediante tres conceptos clave:

**Subgraphs:** Cada microservicio expone su propio schema GraphQL parcial. El servicio de Catalogo define los tipos Product y Category. El servicio de Precios extiende el tipo Product con los campos price y discountedPrice. El servicio de Inventario extiende Product con el campo inStock. Cada subgraph solo conoce sus propios tipos y los campos que extiende de otros servicios.

**El Router (Gateway):** Un componente central que recibe las queries del frontend, las parsea, determina que subgraphs necesitan ser consultados, orquesta las llamadas en paralelo y combina las respuestas en una sola respuesta unificada. Apollo Router es la implementación de referencia, aunque también existen alternativas como Cosmo Router de WunderGraph y Hive Gateway.

**El Supergraph Schema:** La composición automática de todos los subgraph schemas en un schema unificado. Este proceso detecta automáticamente las referencias entre tipos (como cuando Precios extiende Product de Catalogo) y construye el plan de ejecución óptimo para cada query.

## Implementación en una Arquitectura MACH de E-commerce

Para implementar GraphQL Federation en una plataforma MACH de comercio, el proceso típico sigue estos pasos:

El primer paso es identificar los dominios que exponen subgraphs. En e-commerce típicamente son: Catalogo y PIM (productos, categorías, variantes), Precios y Promociones (precios por segmento, descuentos, cupones), Inventario y Logística (disponibilidad, tiempos de entrega), Cuenta y Perfil (datos del usuario, listas de deseos, historial), Checkout y Ordenes (carrito, orden, estado de envío), y Contenido y CMS (páginas, banners, descripciones enriquecidas).

El segundo paso es definir las entidades compartidas y las referencias entre subgraphs. En Federation, las entidades son tipos que existen en múltiples subgraphs. El tipo Product puede ser definido por el subgraph de Catalogo (con id, name, sku, description) y extendido por Precios (con price, compareAtPrice, promotions), por Inventario (con inStock, availableQuantity, estimatedDelivery), y por Reviews (con rating, reviewCount, featuredReview).

El tercer paso es implementar el Router central. El Apollo Router se configura mediante un archivo YAML que lista las URLs de todos los subgraphs y sus schemas. En producción, el Router se despliega como un pod de Kubernetes con auto-scaling horizontal, ya que es el punto de entrada de todas las queries del frontend y debe ser altamente disponible.

## Cacheo y Performance en GraphQL Federation

El cacheo es uno de los aspectos más críticos de una implementación de Federation en producción. GraphQL Federation ofrece capacidades de cacheo que van más allá de lo que es posible con APIs REST:

El **cacheo por campo** permite definir directivas de cache a nivel de cada campo del schema. Los precios públicos pueden cachearse por 5 minutos, la disponibilidad por 30 segundos, los datos de producto base por 1 hora, y los datos personalizados del usuario por 0 segundos (sin cache). Esto maximiza el hit rate del cache sin servir datos desactualizados en campos críticos.

El **cacheo a nivel de entidad** permite que cuando múltiples queries soliciten el mismo producto, el Router reutilice el resultado cacheado en lugar de hacer múltiples llamadas al subgraph de Catalogo. Esto es especialmente valioso en PLPs donde el mismo producto puede aparecer en múltiples posiciones.

La **persisted queries** en Apollo permite que el cliente envie un hash SHA-256 de la query en lugar del texto completo. Esto reduce el payload de las requests, mejora el tiempo de parsing en el Router, y permite activar el modo de seguridad donde solo se aceptan queries pre-registradas, bloqueando ataques de queries maliciosas.

## Observabilidad y Trazabilidad en el Supergraph

Una de las complejidades de GraphQL Federation es que una sola query del usuario puede traducirse en 5 o 10 llamadas a subgraphs diferentes. La observabilidad correcta es critica para diagnosticar problemas de latencia.

Apollo Router integra nativamente con OpenTelemetry, generando trazas distribuidas que muestran exactamente cuánto tiempo tomó cada subgraph en responder a cada query del usuario. Estas trazas se pueden enviar a Jaeger, Tempo de Grafana, o cualquier backend compatible con OTLP.

El Apollo Studio (la plataforma de gestión de graphs de Apollo) ofrece métricas de operación por query, incluyendo percentiles de latencia, tasa de error por campo, y el análisis de cuáles queries son las más costosas en términos de llamadas a subgraphs. Esta visibilidad permite al equipo de Platform Engineering identificar oportunidades de optimización y detectar regresiones de performance cuando se despliegan cambios en los subgraphs.

## Manejo de Versiones y Compatibilidad entre Subgraphs

En una arquitectura MACH, los subgráfs son desplegados por equipos independientes con sus propios ciclos de release. GraphQL Federation maneja esto mediante el concepto de **Schema Registry**: antes de que cualquier equipo despliegue cambios a su subgraph, estos se validan contra el Supergraph compuesto para detectar breaking changes.

Apollo Schema Registry y alternativas open-source como Hive de The Guild o Cosmo de WunderGraph ofrecen esta funcionalidad. El proceso típico es: el equipo de Precios hace un pull request que incluye cambios al schema de su subgraph; el CI/CD ejecuta una validación contra el schema registry que compone el nuevo subgraph con todos los otros y verifica que no hay breaking changes; si la composición es exitosa, el pull request puede ser aprobado; si hay un breaking change, el CI/CD falla con un mensaje claro indicando que campos o tipos están siendo eliminados o incompatiblemente modificados.

Este proceso permite iteración rápida de cada equipo mientras se mantiene la estabilidad del Supergraph que todos los frontends consumen.

## Patrón BFF sobre Federation vs. Federation Directa al Frontend

Un debate común en arquitecturas MACH es si el frontend debe consumir el Supergraph directamente o si debe existir un Backend For Frontend (BFF) entre el cliente y el Router de Federation.

La recomendación general es: **Federation directa al frontend para clientes web (Next.js, React), BFF para clientes móviles**. Los clientes web modernos se benefician del code generation de GraphQL que genera tipos TypeScript automáticamente del schema, garantizando type-safety de extremo a extremo. Los clientes móviles (iOS, Android) tienen restricciones diferentes: tamaño del payload, caching off-line, y necesidades de datos muy específicas por pantalla que hacen más práctico un BFF ligero que adapte las queries del Supergraph.

---

## Seguridad en la Era de la IA: Controles Aplicados y Resiliencia  

En un entorno donde los agentes LLM generan consultas anidadas complejas, es fundamental implementar controles que limiten el consumo de recursos del sistema. La **LLM10 (Unbounded Consumption)** representa una amenaza significativa al permitir que consultas profundamente anidadas o con alto costo computacional se ejecuten sin límites, lo cual puede llevar a un DoS en los servidores subgraphs federados. Por otro lado, la **LLM05 (Improper Output Handling)** implica el riesgo de exponer datos sensibles o estructuras internas del sistema al consumidor final.

Para mitigar estos riesgos, se implementan mecanismos como `@requiresScopes` para restringir acceso a recursos específicos y persistent queries que permiten optimizar las consultas frecuentes. Además, el uso de un plugin en Apollo Server permite establecer límites de profundidad y complejidad, evitando que los agentes LLM generen consultas incontrolables.

Estos controles no solo mejoran la resiliencia del sistema frente a ataques distribuidos, sino que también garantizan una experiencia más eficiente para los usuarios legítimos. La combinación de limitaciones técnicas y estrategias de seguridad basadas en roles asegura un equilibrio entre funcionalidad y protección.

## Topología de Control y Flujo Seguro  

```mermaid
flowchart TD
    A[Cliente IA] --> B{Controlador de Consultas}
    B --> C["DepthLimit & Costo"]
    B --> D[Allowlist Persistent Queries]
    C --> E[Federated Subgraph]
    D --> E
    E --> F["Servicios Federados (Apollo Router)"]
    F --> G[Apollo Server con @requiresScopes]
    G --> H[Respuesta Segura y Limitada]
```

Este flujo muestra cómo las consultas generadas por agentes LLM son procesadas en una capa de control antes de llegar a los subgraphs federados. Los controles de profundidad, costo y allowlist aseguran que solo consultas válidas y seguras alcancen los servicios backend.

## Implementación de Controles (TYPESCRIPT)

```typescript
import { ApolloServer } from 'apollo-server-express';
import { buildFederatedSchema } from '@graphql/federation'; 
import { makeExecutableSchema } from '@graphql-tools/schema';

// Definición del esquema federado
const typeDefs = `
  type Query {
    hello: String!
  }
  
  extend type Query {
    protectedHello @requiresScopes(scopes: ["read"])
  }
`;

const resolvers = {
  Query: {
    hello() {
      return 'hello world';
    },
    protectedHello() {
      return 'hello from protected query';
    }
  }
};

// Configuración del servidor con limites de consulta
const schema = buildFederatedSchema([
  makeExecutableSchema({ typeDefs, resolvers })
]);

const server = new ApolloServer({
  schema,
  plugins: [
    {
      async requestDidStart() {
        return {
          willExecuteQuery(requestContext) {
            const { query } = requestContext.request;
            
            // Limitar profundidad de consulta
            if (query && query.includes('{' + '{')) {
              throw new Error('Consulta demasiado anidada');
            }
            
            // Verificar si la consulta está en allowlist persistent
            if (!isAllowedQuery(query)) {
              throw new Error('Consulta no permitida');
            }
          },
        };
      },
    },
  ],
});

// Función para verificar consultas permitidas (allowlist)
function isAllowedQuery(query: string): boolean {
  const allowedQueries = [
    '{ hello }',
    '{ protectedHello }'
  ];
  
  return allowedQueries.includes(query);
}
```

---

## Conclusión: GraphQL Federation como API Gateway para MACH

GraphQL Federation no es solo una tecnología de APIs: es una estrategia organizacional que alinea los dominios de negocio de tu arquitectura MACH con la forma en que el frontend consume datos. Al permitir que cada equipo sea dueño de su subgraph (su porción del grafo de datos), Federation extiende el principio de ownership de datos de los microservicios al nivel de la API.

La adopción de GraphQL Federation en comercio headless MACH tiene un ROI claro: reducción del 60 al 80 por ciento en el número de llamadas de red del frontend, type-safety de extremo a extremo que elimina bugs en producción por cambios de API, experiencias de usuario más rápidas por cacheo inteligente por campo, y mayor velocidad de desarrollo por la autonomía de los equipos al evolucionar sus subgraphs sin coordinar cambios de API con todos los consumidores.

El camino hacia un Supergraph maduro es iterativo: empieza con los 3 o 4 dominios más críticos, establece el proceso de Schema Registry desde el primer día, y expande gradualmente a medida que cada equipo adopta el patrón. En 6 a 12 meses, la Federation puede convertirse en el backbone de datos de toda tu arquitectura MACH.
