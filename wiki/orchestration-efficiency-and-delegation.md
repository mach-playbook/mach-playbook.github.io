# Orchestration Efficiency, Delegation & Tripartite MCP Governance

> Módulo canónico de eficiencia de tokens y delegación en `mach-playbook`. Evita repetir diagnósticos de stack o reescribir convenciones en cada sesión.

---

## 1. Perfil Mixto Verificado del Repositorio

- **Jekyll / Ruby 3.4**: Sitio estático (`_posts/`, `_layouts/`, `_includes/`, `_tabs/`).
- **Python**: `3.8.10` en WSL Ubuntu-20.04 / `3.12` en GitHub Actions; `requirements.txt` (`requests`, `PyYAML`, `Pillow`), sin `ruff`/`mypy`.
  - **Gotcha crítico Python 3.8**: Prohibido `str.removesuffix()` (Python 3.9+) o `match/case` (3.10+); validar siempre con `python3 -m py_compile`.
- **Node.js**: `v20.20.2` en **CommonJS** (`package.json` sin `"type": "module"`). Prohibido `import`/`export` ESM en scripts Node; validar con `node --check`.

---

## 2. Arquitectura P0 → P1 → P2

1. **Contexto inyectable (`tools/llm-context.md`)**: Resume en ≤ 30 líneas las reglas de Python 3.8, Node CommonJS, timeouts ≤ 10 s, cero secretos, cero LaTeX y allowlist OWASP LLM 2025 / CVEs verificados.
2. **Wrapper a disco (`tools/delegate_file.py`)**:
   - Antepone `tools/llm-context.md`, limpia `<think>`, `[Pensamiento generado]` y fences markdown, escribe a `ruta_destino` y valida sintaxis (`.py` / `.js` CommonJS).
   - Devuelve solo `OK <líneas> <bytes>` o el error truncado a ≤ 10 líneas.
   - **Cascadas P1 (`--task-type`)**:
     - `architecture`: `nvidia:kimi` → `nvidia:lightning` (salida directa) → `groq:gpt-oss-120b`
     - `boilerplate`: `groq:gpt-oss-120b` → `groq:qwen` → `ollama-local`
     - `offline`: solo `ollama-local` previo healthcheck `localhost:11434/api/tags` (`timeout=3s`)
   - Ante HTTP `429`/`529`: backoff `2s`, 1 reintento, avance en cascada y registro de 1 línea en `wiki/log.md`.
3. **Política de delegación (`wiki/SCHEMA.md` §4)**: Delegar solo si salida > ~150 líneas (o imagen), contrato estable en `tools/llm-context.md` y escritura a disco sin volver al contexto. Prohibido delegar archivos < 100 líneas, `.env`/secretos, monitoreo recurrente o fixes puntuales.
4. **Monitoreo determinista primero (P1.2)**: Auditorías recurrentes por scripts CLI (`fetch-telemetry-and-logs.py`, `audit-gsc-indexation.py`, `manage_gitguardian.py`, `test-e2e-browser.py`). Antes de lanzar `browser`, declarar en 1 línea por qué el script no alcanza.
5. **Telemetría (`tools/log_delegation.py`)**: Registra eventos en `.delegation_log.jsonl` (gitignored); meta: tasa de corrección `< 20%` y umbral `≥ 150` líneas.

---

## 3. Gobernanza MCP Vigente (`ai-router`), Control de Historial & Anti-Quoting

- **Punto de entrada único**: `ai-router` → `delegar_ia(prompt, task_type, sensitive)`. *(Los modelos `gemma4:cloud` [HTTP 402] y `qwen3:8b-8k` quedan retirados).*

| Proveedor MCP | Uso Estricto | Modelo / Fallback |
| :--- | :--- | :--- |
| **`groq-cloud`** | Sin secretos: copy, docs, wiki, resúmenes, diffs, boilerplate | `openai/gpt-oss-120b` (`gpt-oss-20b` formato simple); fallback `nvidia-nim` (`lightning`) |
| **`nvidia-nim`** | Arquitectura, priorización P0–P3, contexto largo, visión | `nvidia/nemotron-3.5-lightning-30b` / `nvidia/nemotron-3.5-super-vl-120b` |
| **`ollama-local`** | Secretos (`.env`, tokens, llaves SSH, PII) u offline (≤ 1.5 KB) | `qwen3:8b-agent` (`offline_only=True`, fail-closed vía `/api/chat` con `think: false`) |

- **Control de historial**: 1 sola fase por conversación; al cambiar de fase generar un handoff ≤ 2 KB y usar `/compact` o abrir conversación nueva.
- **PowerShell 5.1 → WSL**: Prohibido pasar comillas dobles anidadas o pipes `|` inline en `wsl.exe -- bash -c`; usar scripts `.py`/`.sh` dedicados con `timeout <N>s ... < /dev/null`.
- **Scripts operativos**: `scripts/mcp_budget_ledger.py --summary-md` (`npm run ops:ledger`) y `scripts/clean_ntfs_zones.py --dry-run` (`npm run ops:clean-ntfs`).
- **Acción fuera del repo (IDE)**: Desactivar servidores MCP no usados en `mach-playbook` (ej. `ffmpeg-avtool`, `filesystem-cadensa`, `wordpress`, `data-agent-kit`) para eliminar su costo fijo de esquemas por turno.
