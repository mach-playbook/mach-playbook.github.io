# Integración Bidireccional con Gemini Notebook (`notebooklm-mcp`)

## 1. Identificadores Canónicos

- **Nombre del Cuaderno:** `MACH Playbook: Arquitectura Composable & AdSense`
- **Notebook ID (UUID):** `77885330-843f-4314-924f-f7d95e52dc63`
- **Library ID en `notebooklm-mcp`:** `mach-playbook-arquitectura-com`
- **URL Canónica:** [https://notebook.google.com/notebook/77885330-843f-4314-924f-f7d95e52dc63](https://notebook.google.com/notebook/77885330-843f-4314-924f-f7d95e52dc63)
- **Fuente Maestra Sincronizada:** `MACH-PLAYBOOK-LLM-WIKI-KARPATHY-MASTER.md`
- **Archivo de Estado Local:** `.git/mach-playbook-wiki-sync-state.json` (SHA-256 del último bundle sincronizado)

---

## 2. Arquitectura Adoptada de `dqro.mx`

La integración replica el patrón probado en `dqro.mx` (`@arlinamid/notebooklm-mcp` sobre JSON-RPC 2.0 stdio):

| Componente | Propósito |
| :--- | :--- |
| [`scripts/sync-wiki-to-notebook.mjs`](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/scripts/sync-wiki-to-notebook.mjs) | Compila `.agents/AGENTS.md`, `wiki/SCHEMA.md`, `wiki/index.md`, todos los módulos `wiki/*.md` y las primeras 120 líneas de `wiki/log.md` en `MACH-PLAYBOOK-LLM-WIKI-KARPATHY-MASTER.md`, sube la versión nueva, elimina snapshots previos y guarda el SHA-256. |
| [`scripts/purge-notebook-sources.mjs`](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/scripts/purge-notebook-sources.mjs) | Purga en lotes de 40 cualquier fuente en estado `failed` o basura tokenizada mediante `delete_source`. |
| [`package.json`](file:///ubuntu-20.04/home/merolhack/fl/mach-playbook/package.json) | Expone `npm run wiki:sync-notebook`, `npm run wiki:sync-notebook:if-changed` y `npm run notebook:purge`. |

> ⚠️ **Regla Crítica (`type: "text"`)**: NUNCA invocar `add_source` omitiendo `type: "text"`. Sin ese parámetro, `notebooklm-mcp` tokeniza el Markdown por espacios en blanco y envía cada palabra como una URL web individual, saturando el cuaderno con cientos de fuentes en estado `failed`.

---

## 3. Saneamiento de Fuentes Ejecutado (2026-12-02)

El cuaderno había alcanzado el tope operativo (~298/300 fuentes), bloqueando nuevas cargas. Se ejecutó una auditoría y purga selectiva:

- **Fuentes iniciales:** `298` válidas (`0` failed).
- **Fuentes eliminadas (`140`):**
  - `53` snapshots `.md` antiguos de posts (`2024-*` y `2026-04-*` a `2026-08-*`) previos a los rewrites.
  - `5` snapshots obsoletos del repositorio (`AGENTS.md`, `llm-wiki.md`, `README.md`, `walkthrough.md`, `next-steps.md`).
  - `3` copias redundantes de libro/harness (`manuscript-ebook.md`, `manuscript-pdf.md`, `harness_antigravity_mach_book.md`).
  - `79` fuentes web y documentos puramente de **Amazon KDP / ACX / Kindle / Santander BIC KDP** sin relevancia para `mach-playbook.github.io`.
- **Fuentes conservadas (`158`):** Investigación de MACH Alliance, políticas y casos de Google AdSense, SEO / Search Console, Karpathy LLM Wiki, Vibe Coding, Mermaid, arquitectura cloud/API y Deep Research Reports relevantes.
- **Resultado:** Más de `140` slots liberados + `MACH-PLAYBOOK-LLM-WIKI-KARPATHY-MASTER.md` sincronizado.
