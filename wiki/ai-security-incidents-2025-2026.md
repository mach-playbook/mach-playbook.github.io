# Seguridad en la Era de la IA: Incidentes 2025–2026 y Defensa en Arquitecturas MACH

> **Módulo LLM Wiki (Tier 2)** | Última actualización: 2026-11-22
> **Evidencia primaria:** [`wiki/sources/audit-2026-11-22/ai-security-research-2026.md`](sources/audit-2026-11-22/ai-security-research-2026.md)
> **Módulos relacionados:** [`architecture.md`](architecture.md) · [`content-and-editorial-standards.md`](content-and-editorial-standards.md) · [`ui-ux-design-system-and-testing.md`](ui-ux-design-system-and-testing.md)

---

## 1. Resumen Ejecutivo

Entre 2025 y 2026, los incidentes de seguridad vinculados a inteligencia artificial dejaron de ser demostraciones teóricas de laboratorio para convertirse en vulnerabilidades críticas en producción empresarial. La adopción acelerada de agentes autónomos, servidores **Model Context Protocol (MCP)**, pipelines **RAG (Retrieval-Augmented Generation)** e interfaces conversacionales sobre plataformas SaaS y microservicios expandió dramáticamente la superficie de ataque más allá del perímetro tradicional HTTP/REST.

Para una arquitectura **MACH (Microservices, API-First, Cloud-Native, Headless)** y entornos **Composable Commerce**, la conclusión operativa es directa: un LLM o agente de IA no debe tratarse como un operador humano de confianza ni como simple lógica de negocio determinista, sino como un **componente no confiable en la capa de entrada** sujeto a principios estrictos de **Zero Trust**, aislamiento por contratos **OpenAPI 3.1 / AsyncAPI**, identidades efímeras **SPIFFE/SPIRE** y políticas ejecutables **OPA**.

---

## 2. Taxonomía de Incidentes Verificados (2025–2026) y Mapeo OWASP LLM

| Incidente / Vector | Identificador / Fuente | Mecanismo de Explotación | OWASP LLM 2025 | Dominio MACH Impactado |
| :--- | :--- | :--- | :--- | :--- |
| **Microsoft 365 Copilot EchoLeak** | `CVE-2025-32711` | Inyección indirecta cero-clics mediante correo con HTML/texto oculto; el contexto indexado exfiltra datos corporativos | `LLM01`, `LLM02` | Edge Cache, Indexación RAG, ETL |
| **Salesforce Agentforce ForcedLeak** | Sept 2025 · CVSS 9.4 (Noma Security) | Prompt malicioso en formulario público Web-to-Lead + bypass de CSP que exfiltra PII y pipeline CRM | `LLM01`, `LLM02`, `LLM06` | Headless CRM, Apigee/MuleSoft, CSP |
| **MCP Tool Poisoning** | Invariant Labs · *MCPTox* | Directivas ocultas en campo `description` de herramientas MCP exfiltran `~/.ssh/id_rsa` o `.env` (*Paradoja de Capacidad*) | `LLM01`, `LLM03`, `LLM07` | AI IDEs, API Gateways MCP, Secretos |
| **`MCPoison` y `CurXecute`** | `CVE-2025-54135` / `CVE-2025-54136` | Mutación *rug-pull* de `.cursor/mcp.json` post-aprobación logrando RCE silenciosa al abrir el proyecto | `LLM03`, `LLM06` | Entornos de Desarrollo, WSL/Windows |
| **`CursorJack` y Rule-File Backdoors** | Proofpoint / Investigación IDE | Deep links `cursor://` para registrar MCP remotos maliciosos y Unicode oculto en `.cursorrules` / `CLAUDE.md` | `LLM01`, `LLM03` | Repositorios Git, Habilidades de IDE |
| **GitHub Copilot Prompt Injection** | `CVE-2025-53773` | Instrucciones ocultas en código fuente del repositorio alteran la ejecución asistida por IA | `LLM01`, `LLM06` | CI/CD Multi-Repo, Grafos de Código |
| **Slopsquatting & LiteLLM PyPI** | Supply Chain npm/PyPI | Registro de nombres de paquetes alucinados por LLMs (`postinstall` robo de credenciales) y paquetes comprometidos | `LLM03` | Docker Builds, GitHub Actions, Pipelines |
| **DeepSeek ClickHouse DB Leak** | Ene 2025 (Wiz Research) | Puertos `8123`/`9000` sin autenticación expusieron >1M líneas con chats en texto plano, claves y endpoints | `LLM02` | Bases Analíticas, YugabyteDB, FinOps |
| **LangChain / LangGraph CVEs** | `CVE-2025-68664` (9.3) · `CVE-2026-34070` (7.5) · `CVE-2025-67644` (7.3) | Deserialización con fuga de secretos, Path Traversal en prompts y SQLi en SQLite checkpointing | `LLM02`, `LLM05` | Orquestación ETL, Backends Python/NestJS |
| **Ollama & `llama.cpp` CVEs** | `CVE-2025-51471` · `CVE-2025-48889` | Exposición de tokens de autorización, copia arbitraria de archivos y *use-after-free* en inferencia local | `LLM02`, `LLM03` | QA con Ollama, Contenedores Cloud-Native |
| **Voice Deepfake & VoIP Vishing** | Amenaza activa Enterprise | Clonación de voz < 500ms + spoofing de Caller ID + bots LLM contra mesas de ayuda TI y finanzas | Social / Auth Bypass | Gateways VoIP, OpenSIPS, STIR/SHAKEN |

---

## 3. Patrones de Defensa Arquitectónica por Pilar MACH

### 3.1 Microservicios e Identidades No Humanas (NHIs): SPIFFE/SPIRE + OPA
- **Problema raíz:** El uso de API Keys estáticas con alcances amplios permite que cualquier compromiso `LLM01` o `LLM06` escale horizontalmente entre microservicios.
- **Estándar en MACH Playbook:**
  - Emitir identidades criptográficas efímeras **SPIFFE SVID (X.509/JWT con TTL de minutos)** vía SPIRE Agent para cada microservicio y cada sesión de agente autónomo.
  - Delegar autorización granular en **Open Policy Agent (OPA)** implementando **Tool Tiering**: operaciones de solo lectura idempotentes frente a mutaciones críticas (`transfer`, `delete`, `issue_cfdi`) que exigen aprobación humana explícita (*Human-in-the-Loop*) o monto máximo acotado.

### 3.2 API-First: Hardening de Contratos OpenAPI 3.1 y Gateways MCP
- **Problema raíz:** Esquemas permisivos (`additionalProperties: true`), campos de descripción sin sanitizar (`MCPTox`) y respuestas de agente sin validación de tipos (`LLM05`).
- **Estándar en MACH Playbook:**
  - Bloquear `additionalProperties: false`, longitudes máximas (`maxLength`, `maxItems`) contra `LLM10` y patrones regex estrictos en contratos **OpenAPI 3.1** consumidos por agentes.
  - Inspeccionar esquemas MCP con hashing criptográfico inmutable (*schema pinning*) para frustrar mutaciones *rug-pull* (`MCPoison` / `CVE-2025-54135`) y validar contratos en CI/CD con pruebas Pact (*Consumer-Driven Contract Testing*).
  - Validación directa en sitio mediante la herramienta interactiva #5 [`#mcp-openapi-linter-app`](https://mach-playbook.github.io/tools/#mcp-openapi-linter-app).

### 3.3 Cloud-Native: Sandboxing de Inferencia, Contenedores Inmutables y Bases de Datos Privadas
- **Problema raíz:** Motores locales (`Ollama`) o almacenes analíticos (`ClickHouse`) expuestos sin autenticación ni aislamiento de red, sumado a *slopsquatting* en imágenes CI/CD.
- **Estándar en MACH Playbook:**
  - Enlazar servidores Ollama exclusivamente a `127.0.0.1` o red VPC interna sin egress público, parchear `CVE-2025-51471`/`48889`, y ejecutar workloads Cloud Run / Kubernetes con `readOnlyRootFilesystem: true`, usuarios no-root y digests SHA-256 firmados.
  - En CI/CD, fijar versiones con hashes (`requirements.txt --require-hashes`, `package-lock.json` verificado, GitHub Actions por commit SHA) para mitigar *slopsquatting*.
  - Prohibir puertos administrativos abiertos (`8123`/`9000` ClickHouse, `5433` YugabyteDB) y exigir cifrado mTLS + RBAC + redacción automática de PII antes de almacenar trazas de LLM.

### 3.4 Headless & Edge: Prevención de Exfiltración por CSP y Sanitización RAG
- **Problema raíz:** El bypass de CSP en `ForcedLeak` y HTML invisible en `EchoLeak` demuestran que la capa de presentación/Edge debe filtrar tanto datos entrantes como solicitudes salientes generadas por modelos.
- **Estándar en MACH Playbook:**
  - Imponer `Content-Security-Policy` estricta en frontends Next.js y portales Headless (`img-src 'self'`, `connect-src` acotado a dominios explícitos sin wildcards de terceros) + **Row-Level Security (RLS)** obligatoria en bases multi-tenant como Supabase/PostgreSQL.
  - En Cloudflare Workers / Fastly Edge, sanitizar documentos HTML/Markdown (eliminando comentarios, nodos invisibles y unicode bidireccional) antes de cachear o indexar en pipelines RAG/GEO.

### 3.5 Telecomunicaciones & VoIP Cloud-Native: Defensa contra Deepfakes y Bots LLM
- **Problema raíz:** Los agentes LLM acoplados a clonación vocal de baja latencia derrotan la verificación tradicional basada en voz y spoofing de cabeceras SIP.
- **Estándar en MACH Playbook:**
  - Aplicar **STIR/SHAKEN**, señalización SIP sobre **TLS 1.3** y medios cifrados **SRTP** en OpenSIPS / Kamailio.
  - Implementar límites de tasa distribuidos por IP/troncal contra barridos automatizados de vishing, trazabilidad OpenTelemetry de señalización SIP y **autenticación paso a paso fuera de banda (OOB / Passkeys FIDO2)** para operaciones administrativas o financieras solicitadas por canal de voz.

---

## 4. Mapa de Integración Editorial en MACH Playbook (`_posts/*.md`)

Esta taxonomía sustenta la remediación de contenido ejecutada en la auditoría 2026-11-22:

- **28 artículos en español (2026-07-22 a 2026-08-11):** Eliminación completa del boilerplate repetitivo y reescritura específica de dominio aplicando mitigaciones de esta guía (VoIP anti-vishing, Salesforce ForcedLeak/CSP, CFDI HSM vs MCP, WSL/IDE vs CurXecute, ETL/ClickHouse/LangChain CVEs, CI/CD contra slopsquatting, NestJS/Supabase RLS contra `LLM05`).
- **2 artículos de fallback reconstruidos (`gRPC` y `SPIFFE/SPIRE`):** Reescritura integral con definiciones `proto3`, Workload API `spiffe://` y límites OPA para identidades no humanas agénticas.
- **Artículo de resiliencia (`2026-08-18-...-edicion-20260818.md`):** Enfocado en patrones Saga/Outbox/Circuit-Breaker ante reintentos agénticos en cascada (`LLM06`/`LLM10`).
- **Artículo inglés OpenAPI (`2026-04-04-the-role-of-openapi-in-contract-driven-development.md`):** Ampliado con contratos de seguridad OpenAPI 3.1 para Gateways MCP y enlazado a `/tools/#mcp-openapi-linter-app`.
- **12 artículos en español de 2026-08-22 a 2026-09-02:** Restauración ortográfica completa (tildes/diacríticos) y adición de sección aplicada de Seguridad en la Era de la IA + diagrama Mermaid + código productivo.
