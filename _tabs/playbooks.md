---
title: Playbooks
icon: fas fa-route
order: 6
mermaid: false
---

<div class="lang-block lang-es" markdown="1">

# Rutas de Aprendizaje de Arquitectura MACH y Seguridad IA

Sigue estas **4 rutas curadas de ingeniería** para dominar la arquitectura MACH, el blindaje de sistemas agénticos en la era de la IA, la consistencia distribuida y las operaciones FinOps. Tu progreso se guarda localmente en tu navegador (`localStorage`).

</div>

<div class="lang-block lang-en d-none" markdown="1">

# Curated MACH Architecture & AI Security Learning Playbooks

Follow these **4 structured engineering tracks** to master composable MACH systems, AI-era Zero-Trust defense, distributed event resilience, and cloud FinOps governance. Progress checkboxes persist locally in your browser (`localStorage`).

</div>

<div class="card p-3 mb-4 border shadow-sm">
  <div class="d-flex justify-content-between align-items-center mb-2">
    <strong data-i18n-es="Progreso Global en Todas las Rutas" data-i18n-en="Overall Progress Across All Tracks">Progreso Global en Todas las Rutas</strong>
    <span class="badge bg-primary" id="playbooks-overall-badge">0 / 25</span>
  </div>
  <div class="progress" style="height: 10px;">
    <div class="progress-bar bg-success" id="playbooks-overall-bar" role="progressbar" style="width: 0%;"></div>
  </div>
</div>

<!-- TRACK 1 -->
<section class="card p-4 mb-4 border shadow-sm playbook-track" id="track-ai-security">
  <div class="d-flex justify-content-between align-items-center border-bottom pb-2 mb-3 flex-wrap gap-2">
    <h2 class="h4 mb-0">
      <i class="fas fa-shield-alt text-danger me-2"></i>
      <span data-i18n-es="Ruta 1: Seguridad MACH en la Era de la IA (Insignia)" data-i18n-en="Track 1: MACH Security in the AI Era (Flagship)">Ruta 1: Seguridad MACH en la Era de la IA (Insignia)</span>
    </h2>
    <span class="badge bg-danger-subtle text-emphasis border track-progress-badge" data-track="track-ai-security">0 / 7</span>
  </div>
  <p class="small text-muted" data-i18n-es="Defensa arquitectónica ante incidentes 2025–2026: EchoLeak (CVE-2025-32711), Salesforce ForcedLeak, MCP Tool Poisoning, CurXecute/MCPoison, fugas ClickHouse y vishing vocal con IA." data-i18n-en="Architectural defense against 2025–2026 AI incidents: EchoLeak (CVE-2025-32711), Salesforce ForcedLeak, MCP Tool Poisoning, CurXecute/MCPoison, ClickHouse exposure, and AI voice vishing.">Defensa arquitectónica ante incidentes 2025–2026: EchoLeak (CVE-2025-32711), Salesforce ForcedLeak, MCP Tool Poisoning, CurXecute/MCPoison, fugas ClickHouse y vishing vocal con IA.</p>
  <ul class="list-group list-group-flush">
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-1" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-1">
        <a href="{{ '/posts/seguridad-zero-trust-y-autenticacion-mtls-entre-microservicios-con-spiffe-y/' | relative_url }}">1. Zero Trust mTLS &amp; Identidades No Humanas (SPIFFE/SPIRE + OPA para Agentes IA)</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-2" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-2">
        <a href="{{ '/posts/habilidades-sistema-ia-ides-modernos/' | relative_url }}">2. Seguridad en Habilidades de IA, MCP Tool Poisoning, CurXecute &amp; Rule-File Backdoors</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-3" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-3">
        <a href="{{ '/posts/the-role-of-openapi-in-contract-driven-development/' | relative_url }}">3. OpenAPI 3.1 Security Contracts for AI Agents &amp; MCP Tool Gateways</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-4" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-4">
        <a href="{{ '/posts/integracion-salesforce-data-cloud-headless/' | relative_url }}">4. Salesforce Data Cloud / Agentforce Headless: Blindaje Anti-ForcedLeak y CSP</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-5" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-5">
        <a href="{{ '/posts/gestion-segura-certificados-cfdi-cloud-native/' | relative_url }}">5. Custodia de Llaves Fiscales CFDI en Cloud KMS / HSM frente a Exfiltración Agéntica</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-6" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-6">
        <a href="{{ '/posts/mitigacion-fraude-voip-opensips/' | relative_url }}">6. Mitigación de Fraude VoIP y Vishing con Clonación de Voz IA en OpenSIPS</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-1-7" data-track="track-ai-security">
      <label class="form-check-label flex-grow-1" for="pb-1-7">
        <a href="{{ '/posts/sistemas-sql-distribuidos-yugabytedb/' | relative_url }}">7. Hardening Zero-Trust en SQL Distribuido (YugabyteDB) y Lecciones DeepSeek ClickHouse</a>
      </label>
    </li>
  </ul>
  <div class="mt-3 text-end">
    <a href="{{ '/tools/#mcp-openapi-linter-app' | relative_url }}" class="btn btn-sm btn-outline-danger">
      <i class="fas fa-flask me-1"></i><span data-i18n-es="Practicar con el Linter OpenAPI / MCP" data-i18n-en="Practice with OpenAPI / MCP Security Linter">Practicar con el Linter OpenAPI / MCP</span>
    </a>
  </div>
</section>

<!-- TRACK 2 -->
<section class="card p-4 mb-4 border shadow-sm playbook-track" id="track-monolith-to-mach">
  <div class="d-flex justify-content-between align-items-center border-bottom pb-2 mb-3 flex-wrap gap-2">
    <h2 class="h4 mb-0">
      <i class="fas fa-project-diagram text-primary me-2"></i>
      <span data-i18n-es="Ruta 2: De Monolito Legado a Arquitectura Composable MACH" data-i18n-en="Track 2: Monolith to Composable MACH Architecture">Ruta 2: De Monolito Legado a Arquitectura Composable MACH</span>
    </h2>
    <span class="badge bg-primary-subtle text-emphasis border track-progress-badge" data-track="track-monolith-to-mach">0 / 6</span>
  </div>
  <p class="small text-muted" data-i18n-es="Desacoplamiento incremental con Strangler Fig, Domain-Driven Design, Bounded Contexts y gobernanza Contract-First." data-i18n-en="Incremental decoupling with Strangler Fig, Domain-Driven Design, Bounded Contexts, and Contract-First governance.">Desacoplamiento incremental con Strangler Fig, Domain-Driven Design, Bounded Contexts y gobernanza Contract-First.</p>
  <ul class="list-group list-group-flush">
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-1" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-1">
        <a href="{{ '/posts/patron-strangler-fig-como-desmantelar-un-monolito-sap-commerce-o-magento-paso-a-paso/' | relative_url }}">1. Patrón Strangler Fig: Cómo Desmantelar un Monolito Paso a Paso</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-2" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-2">
        <a href="{{ '/posts/ddd-bounded-contexts-mach-avanzado/' | relative_url }}">2. Domain-Driven Design y Delimitación de Bounded Contexts MACH</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-3" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-3">
        <a href="{{ '/posts/modelado-y-delimitacion-de-packaged-business-capabilities-pbcs-en-comercio-digital/' | relative_url }}">3. Modelado de Packaged Business Capabilities (PBCs) en Comercio Digital</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-4" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-4">
        <a href="{{ '/posts/diseno-de-contratos-api-con-openapi-v31-y-validacion-de-schemas-en-cicd/' | relative_url }}">4. Diseño de Contratos API con OpenAPI v3.1 y Validación en CI/CD</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-5" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-5">
        <a href="{{ '/posts/transicion-de-catalogos-monoliticos-a-motores-composable-pim-akeneo-pimcore/' | relative_url }}">5. Transición de Catálogos Monolíticos a Motores Composable PIM</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-2-6" data-track="track-monolith-to-mach">
      <label class="form-check-label flex-grow-1" for="pb-2-6">
        <a href="{{ '/posts/matriz-de-decision-construir-vs-comprar-build-vs-buy-en-ecosistemas-composable/' | relative_url }}">6. Matriz de Decisión: Build vs Buy en Ecosistemas Composable</a>
      </label>
    </li>
  </ul>
  <div class="mt-3 text-end">
    <a href="{{ '/tools/#mach-calculator-app' | relative_url }}" class="btn btn-sm btn-outline-primary">
      <i class="fas fa-chart-line me-1"></i><span data-i18n-es="Evaluar Madurez MACH" data-i18n-en="Assess MACH Maturity">Evaluar Madurez MACH</span>
    </a>
  </div>
</section>

<!-- TRACK 3 -->
<section class="card p-4 mb-4 border shadow-sm playbook-track" id="track-resilience-data">
  <div class="d-flex justify-content-between align-items-center border-bottom pb-2 mb-3 flex-wrap gap-2">
    <h2 class="h4 mb-0">
      <i class="fas fa-database text-success me-2"></i>
      <span data-i18n-es="Ruta 3: Resiliencia, Eventos y Datos Distribuidos" data-i18n-en="Track 3: Resilience, Events & Distributed Data">Ruta 3: Resiliencia, Eventos y Datos Distribuidos</span>
    </h2>
    <span class="badge bg-success-subtle text-emphasis border track-progress-badge" data-track="track-resilience-data">0 / 6</span>
  </div>
  <p class="small text-muted" data-i18n-es="Consistencia eventual, Sagas, Transactional Outbox, Debezium CDC, Sharding SQL y SLAs agregados multi-SaaS." data-i18n-en="Eventual consistency, Sagas, Transactional Outbox, Debezium CDC, SQL Sharding, and compound multi-SaaS SLAs.">Consistencia eventual, Sagas, Transactional Outbox, Debezium CDC, Sharding SQL y SLAs agregados multi-SaaS.</p>
  <ul class="list-group list-group-flush">
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-1" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-1">
        <a href="{{ '/posts/patrones-avanzados-de-resiliencia-y-consistencia-en-arquitecturas-mach-edicion-20260818/' | relative_url }}">1. Resiliencia, Sagas y Consistencia MACH ante Clientes y Agentes de IA</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-2" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-2">
        <a href="{{ '/posts/patron-outbox-transaccional-y-debezium-en-arquitecturas-de-microservicios-distribuidas/' | relative_url }}">2. Patrón Transactional Outbox y Debezium para Cero Dual-Writes</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-3" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-3">
        <a href="{{ '/posts/change-data-capture-cdc-con-debezium-y-kafka-para-sincronizar-erps-legados-con-almacenes-de-lectura/' | relative_url }}">3. Change Data Capture (CDC) con Debezium y Kafka para ERPs Legados</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-4" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-4">
        <a href="{{ '/posts/estrategias-de-sharding-y-escalabilidad-horizontal-en-bases-de-datos-sql-distribuidas/' | relative_url }}">4. Sharding y Escalabilidad Horizontal en Bases de Datos SQL Distribuidas</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-5" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-5">
        <a href="{{ '/posts/resiliencia-y-circuit-breaking-avanzado-con-envoy-proxy-e-istio-service-mesh/' | relative_url }}">5. Circuit Breaking y Retry Budgets con Envoy Proxy e Istio</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-3-6" data-track="track-resilience-data">
      <label class="form-check-label flex-grow-1" for="pb-3-6">
        <a href="{{ '/posts/acuerdos-de-nivel-de-servicio-sla-agregados-en-cadenas-de-dependencias-multi-saas/' | relative_url }}">6. SLAs Agregados en Cadenas de Dependencias Multi-SaaS</a>
      </label>
    </li>
  </ul>
  <div class="mt-3 text-end">
    <a href="{{ '/tools/#outbox-cdc-sizer-app' | relative_url }}" class="btn btn-sm btn-outline-success">
      <i class="fas fa-server me-1"></i><span data-i18n-es="Dimensionar Outbox + CDC" data-i18n-en="Size Outbox + CDC Pipeline">Dimensionar Outbox + CDC</span>
    </a>
  </div>
</section>

<!-- TRACK 4 -->
<section class="card p-4 mb-4 border shadow-sm playbook-track" id="track-cloud-finops">
  <div class="d-flex justify-content-between align-items-center border-bottom pb-2 mb-3 flex-wrap gap-2">
    <h2 class="h4 mb-0">
      <i class="fas fa-cloud text-info me-2"></i>
      <span data-i18n-es="Ruta 4: Cloud-Native, FinOps y Observabilidad" data-i18n-en="Track 4: Cloud-Native, FinOps & Observability">Ruta 4: Cloud-Native, FinOps y Observabilidad</span>
    </h2>
    <span class="badge bg-info-subtle text-emphasis border track-progress-badge" data-track="track-cloud-finops">0 / 6</span>
  </div>
  <p class="small text-muted" data-i18n-es="Infraestructura inmutable, Service Mesh, trazabilidad OpenTelemetry, economía unitaria FinOps y Portales Internos (Backstage)." data-i18n-en="Immutable infrastructure, Service Mesh, OpenTelemetry tracing, FinOps unit economics, and Internal Developer Platforms (Backstage).">Infraestructura inmutable, Service Mesh, trazabilidad OpenTelemetry, economía unitaria FinOps y Portales Internos (Backstage).</p>
  <ul class="list-group list-group-flush">
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-1" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-1">
        <a href="{{ '/posts/infraestructura-inmutable-despliegues-blue-green-cloud-run/' | relative_url }}">1. Infraestructura Inmutable y Despliegues Blue/Green en Cloud Run</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-2" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-2">
        <a href="{{ '/posts/service-mesh-istio-mach-produccion/' | relative_url }}">2. Service Mesh Istio en Producción MACH</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-3" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-3">
        <a href="{{ '/posts/observability-opentelemetry-mach/' | relative_url }}">3. Observabilidad Cardinal y Trazabilidad Distribuida con OpenTelemetry</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-4" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-4">
        <a href="{{ '/posts/finops-mach-arquitecturas-produccion/' | relative_url }}">4. FinOps para Arquitecturas MACH: Reducción de Costos Cloud</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-5" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-5">
        <a href="{{ '/posts/estrategias-de-cache-edge-y-purgado-granular-con-cloudflare-workers-y-fastly-compute/' | relative_url }}">5. Caché Edge y Purgado Granular con Cloudflare Workers y Fastly Compute</a>
      </label>
    </li>
    <li class="list-group-item bg-transparent d-flex align-items-center gap-2">
      <input class="form-check-input playbook-check" type="checkbox" id="pb-4-6" data-track="track-cloud-finops">
      <label class="form-check-label flex-grow-1" for="pb-4-6">
        <a href="{{ '/posts/platform-engineering-backstage-idp-interno/' | relative_url }}">6. Platform Engineering con Backstage: IDP Seguro para Equipos MACH</a>
      </label>
    </li>
  </ul>
  <div class="mt-3 text-end">
    <a href="{{ '/tools/#sla-error-budget-app' | relative_url }}" class="btn btn-sm btn-outline-info">
      <i class="fas fa-heartbeat me-1"></i><span data-i18n-es="Calcular Error Budget y SLA" data-i18n-en="Calculate Error Budget & SLA">Calcular Error Budget y SLA</span>
    </a>
  </div>
</section>

<script>
document.addEventListener("DOMContentLoaded", function () {
  var STORAGE_KEY = "mach_playbook_progress";
  var checks = Array.from(document.querySelectorAll(".playbook-check"));
  var saved = {};
  try {
    saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");
  } catch (e) {}

  function refreshProgress() {
    var doneTotal = 0;
    var trackTotals = {};
    var trackDone = {};

    checks.forEach(function (cb) {
      var tr = cb.getAttribute("data-track");
      trackTotals[tr] = (trackTotals[tr] || 0) + 1;
      if (cb.checked) {
        doneTotal++;
        trackDone[tr] = (trackDone[tr] || 0) + 1;
      }
    });

    var overallBadge = document.getElementById("playbooks-overall-badge");
    var overallBar = document.getElementById("playbooks-overall-bar");
    var pct = checks.length ? Math.round((doneTotal / checks.length) * 100) : 0;
    if (overallBadge) overallBadge.textContent = doneTotal + " / " + checks.length;
    if (overallBar) overallBar.style.width = pct + "%";

    document.querySelectorAll(".track-progress-badge").forEach(function (badge) {
      var tr = badge.getAttribute("data-track");
      badge.textContent = (trackDone[tr] || 0) + " / " + (trackTotals[tr] || 0);
    });
  }

  checks.forEach(function (cb) {
    if (saved[cb.id]) cb.checked = true;
    cb.addEventListener("change", function () {
      saved[cb.id] = cb.checked;
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
      } catch (e) {}
      refreshProgress();
    });
  });

  refreshProgress();
});
</script>
