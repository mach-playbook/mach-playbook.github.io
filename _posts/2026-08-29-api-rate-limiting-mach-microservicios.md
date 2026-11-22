---
layout: post
title: "Rate Limiting y Throttling en APIs MACH: Protección Multicapa sin Impactar Performance"
description: "El rate limiting y throttling en APIs MACH son esenciales para proteger la plataforma sin afectar su rendimiento."
seo_title: "Rate Limiting y Throttling en APIs MACH"
date: 2026-08-29 09:00:00 -0600
lang: es
categories: [Security & Observability]
tags: [api-first, architecture, microservices, distributed-systems, qa-automation]
image:
  path: /assets/img/posts/2026-08-29-api-rate-limiting-mach-microservicios.png
mermaid: true
---

El rate limiting es uno de los mecanismos de protección más fundamentales en cualquier plataforma MACH expuesta al mundo exterior. Sin rate limiting, un cliente malicioso o incluso un consumidor legítimo con un bug de retry infinito podría saturar los recursos de toda la plataforma, causando una denegación de servicio para el resto de los usuarios. En una arquitectura MACH donde un API Gateway central orquesta el acceso a múltiples microservicios, el rate limiting debe implementarse en múltiples capas para ser efectivo.

## Las Cuatro Capas del Rate Limiting en MACH

En una arquitectura MACH de producción, el rate limiting se implementa típicamente en cuatro capas distintas, cada una con un propósito diferente.

### Capa 1: CDN y Edge (Primera Línea de Defensa)

El rate limiting a nivel de CDN (Cloudflare, Fastly, Akamai) es la primera línea de defensa contra ataques volumétricos. Opera a nivel de IP o de ASN (Autonomous System Number) y puede absorber ataques de cientos de miles de requests por segundo sin que ninguna petición llegue a los servidores de la aplicación.

Configurar rate limiting en Cloudflare es simple mediante reglas de WAF: bloquear o challenge cualquier IP que supere 1.000 requests por minuto a cualquier endpoint de la API. Este límite es lo suficientemente alto para no afectar clientes legítimos pero suficientemente bajo para detectar comportamientos anómalos de bots o scripts maliciosos.

### Capa 2: API Gateway (Rate Limiting por Credencial)

El API Gateway (Kong, AWS API Gateway, Apigee, o custom) es donde se implementa el rate limiting por credencial del cliente: por API key, por JWT, o por combinación de usuario y endpoint.

Los algoritmos de rate limiting más comunes en esta capa son:

**Token Bucket**: el cliente tiene un bucket con capacidad máxima de N tokens. Cada request consume un token. El bucket se rellena a una tasa fija de R tokens por segundo. Si el bucket está vacío, la request es rechazada con HTTP 429. Este algoritmo permite bursts controlados: si un cliente ha estado inactivo y su bucket está lleno, puede hacer una rafaga de N requests instantáneas.

**Fixed Window Counter**: se cuenta el número de requests en ventanas de tiempo fijas (por ejemplo, cada minuto). Si el contador supera el límite en la ventana actual, las requests adicionales son rechazadas. Este algoritmo es el más simple pero tiene un problema en las fronteras de ventana: un cliente puede hacer el doble de las requests permitidas en un corto periodo si distribuye las requests en el final de una ventana y el inicio de la siguiente.

**Sliding Window Log**: para cada cliente se mantiene un log de los timestamps de las últimas N requests. Cada nueva request verifica cuántas requests hay en el log en los últimos T segundos. Si supera el límite, la request es rechazada. Es el algoritmo más preciso pero el más costoso en memoria.

La implementación en Redis es el patrón más común para el rate limiting en el API Gateway, ya que Redis ofrece las operaciones atómicas necesarias (INCR, EXPIRE, TIME) para implementar cualquiera de estos algoritmos con latencias de menos de 1ms.

### Capa 3: Microservicio (Rate Limiting por Tenant y Recurso)

El rate limiting a nivel de microservicio es el más granular y permite implementar límites por tenant y por recurso específico. Por ejemplo, en un servicio de búsqueda de productos, un tenant en plan Starter puede hacer hasta 100 búsquedas por minuto, mientras que un tenant Enterprise tiene un límite de 10.000 búsquedas por minuto.

Este rate limiting a nivel de servicio es especialmente importante para los endpoints computacionalmente costosos como las busquedas de texto completo o los reportes que requieren queries complejas. Sin este nivel de control, un tenant agresivo podríA saturar los recursos de la base de datos e impactar a otros tenants.

La libreria **resilience4j** (Java), **tokio-rate-limiter** (Rust) o implementaciones basadas en Redis son comunes en esta capa.

### Capa 4: Circuito (Rate Limiting de Salida)

El rate limiting de salida (egress) es a menudo olvidado pero es crítico en MACH donde los microservicios consumen APIs de terceros (Stripe, Contentful, Algolia, Salesforce) que tienen sus propios rate limits. Si el microservicio hace demasiadas llamadas a la API externa, la API externa rechaza las requests con 429 y el microservicio falla.

El patrón para manejar esto es el **Adaptive Rate Limiter**: el microservicio mantiene un contador de las llamadas a cada API externa y un contador de los errores 429 recibidos. Cuando el rate de 429s supera un umbral, el microservicio reduce automáticamente la tasa de llamadas a esa API hasta que los 429s desaparecen.

## Headers de Rate Limiting: Comunicando los Límites al Consumidor

Cuando un cliente supera el rate limit y recibe un HTTP 429 Too Many Requests, la respuesta debe incluir headers que le indiquen cuando puede reintentar y cuántas requests le quedan disponibles. Los headers estándar son:

X-RateLimit-Limit indica el límite total de requests en la ventana temporal, X-RateLimit-Remaining indica cuántas requests quedan en la ventana actual, X-RateLimit-Reset contiene el timestamp Unix cuando la ventana se resetea y el cliente puede hacer nuevas requests, y Retry-After indica cuántos segundos el cliente debe esperar antes de reintentar (cuando el límite ya fue superado).

Proveer estos headers permite a los clientes implementar un backoff correcto en lugar de simplemente reintentar inmediatamente, lo que exacerbaría el problema.

## Estrategias de Backoff para Consumidores

Del lado del consumidor de la API, implementar una estrategia de retry con backoff exponencial es la contrapartida necesaria al rate limiting del servidor. El algoritmo es simple pero efectivo: en el primer intento fallido (429), esperar 1 segundo antes de reintentar; si vuelve a fallar, esperar 2 segundos; si vuelve a fallar, 4 segundos; hasta un máximo configurado (por ejemplo, 60 segundos).

Agregar un jitter aleatorio al backoff (esperar entre 1 y 1.5 segundos en lugar de exactamente 1 segundo) previene el problema de sincronización donde múltiples clientes que fallaron al mismo tiempo reintentan al mismo tiempo, creando un nuevo spike de tráfico.

## Monitoreo del Rate Limiting en Producción

Las métricas más importantes para monitorear el rate limiting en producción son: el porcentaje de requests que son rate-limited (un valor alto indica que los límites son demasiado bajos o que hay un cliente mal configurado), la distribución de requests por cliente (para identificar clientes que abusan de la API), y la tasa de errores 429 agrupada por endpoint (para identificar endpoints que necesitan limites más restrictivos o necesitan ser optimizados para reducir el tiempo de procesamiento).

---

## Seguridad en la Era de la IA: Controles Aplicados y Resiliencia  

En un entorno donde los agentes de inteligencia artificial (IA) operan como actores autónomos dentro de sistemas distribuidos, el control del flujo de solicitudes se vuelve crítico para prevenir incidentes como **OWASP LLM10: Unbounded Consumption**. Este riesgo surge cuando un agente IA, al no tener límites claros en su uso de recursos computacionales o API, genera bucles infinitos que saturan el sistema y comprometen la disponibilidad. Para contener esto, se implementa una estrategia de **rate limiting adaptativo Token Bucket** con claves de partición basadas en identidades SPIFFE y agente.

La combinación de **SPIFFE (Secure Production Identity Framework for Everyone)** como mecanismo de autenticación y el uso de un presupuesto computacional dinámico permite segmentar las solicitudes por entidad, evitando que una sola identidad consuma recursos inadecuadamente. Este enfoque no solo previene **OWASP LLM10**, sino también reduce la exposición a ataques como **LLM06: Excessive Agency** donde un agente IA podría tomar decisiones fuera de su ámbito autorizado.

La resiliencia del sistema se logra mediante el uso de Redis como almacén distribuido para gestionar los contadores y presupuestos, permitiendo una escalabilidad horizontal sin afectar la experiencia del usuario final. La integración con agentes autenticados asegura que solo las solicitudes legítimas sean procesadas, mientras que las rafagas de bots o agente maliciosos son rechazadas en tiempo real.

## Topología de Control y Flujo Seguro  

```mermaid
flowchart TD
    A["Cliente Autenticado"] --> B["API Gateway"]
    B --> C["Redis Token Bucket (SPIFFE)"]
    C --> D["Lógica de Rate Limiting"]
    D --> E["Servicio Backend"]
    E --> F["Respuesta OK / Error 429"]
    
    A --> G["Cliente Bot/Agente Malicioso"]
    G --> H["Redis Token Bucket (SPIFFE)"]
    H --> I["Lógica de Rate Limiting"]
    I --> J["Bloqueo o Redirección"]
```

## Implementación de Controles (Lua)

```lua
-- Script Lua para Redis: Controlador adaptativo de Token Bucket con SPIFFE

local key = ARGV[1]
local max_tokens = tonumber(ARGV[2])
local refill_rate = tonumber(ARGV[3])
local time_window = tonumber(ARGV[4])

local now = redis.call('TIME')[1]
local last_refill_time = redis.hget(key, 'last_refill')
local current_tokens = redis.hget(key, 'tokens')

if not current_tokens or not last_refill_time then
    -- Inicialización del bucket
    redis.hset(key, 'tokens', max_tokens)
    redis.hset(key, 'last_refill', now)
    return 0
end

current_tokens = tonumber(current_tokens)
last_refill_time = tonumber(last_refill_time)

-- Calcular tiempo transcurrido desde la última refilling
local elapsed = now - last_refill_time

if elapsed >= time_window then
    -- Refilling completo si el tiempo ha pasado
    redis.hset(key, 'tokens', max_tokens)
    redis.hset(key, 'last_refill', now)
end

-- Calcular tokens disponibles según el tiempo transcurrido
local delta = math.min(elapsed / time_window * refill_rate, refill_rate)
current_tokens = current_tokens + delta

if current_tokens > max_tokens then
    current_tokens = max_tokens
end

redis.hset(key, 'tokens', current_tokens)
redis.hset(key, 'last_refill', now)

-- Verificar si hay tokens disponibles para la solicitud actual
if current_tokens <= 0 then
    return -1 -- Excedido el límite de tasa
else
    redis.hincrbyfloat(key, 'tokens', -1)
    return 1 -- Token concedido
end
```

---

## Conclusión: Rate Limiting como Fundamento de Resiliencia

El rate limiting no es solo una medida de seguridad: es un mecanismo de resiliencia que garantiza la disponibilidad de la plataforma MACH para todos los clientes, incluso cuando algunos de ellos se comportan de forma anómala. Implementado en múltiples capas, el rate limiting crea un sistema de defensa en profundidad que puede absorber picos de tráfico inesperados, ataques de denegación de servicio y errores de configuración de los clientes sin impactar al resto de los usuarios de la plataforma.
