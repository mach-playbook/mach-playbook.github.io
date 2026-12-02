# Contexto de Orquestación — mach-playbook
- **Perfil mixto:** Jekyll/Ruby 3.4 + Python 3.8.10 (WSL) / 3.12 (CI) + Node v20 CommonJS (`package.json` sin `"type":"module"`).
- **Python:** Usar solo stdlib + `requests`, `PyYAML`, `Pillow`. Compatible con Python 3.8 (prohibido `str.removesuffix`, `match/case`, `X | Y` sin `from __future__ import annotations`). Timeouts HTTP explícitos ≤10 s. Validar con `python3 -m py_compile`.
- **Node.js:** CommonJS (`require`/`module.exports`). Prohibido `import`/`export` ESM. Validar con `node --check`.
- **Seguridad y formato:** Cero secretos hardcodeados (leer `.env` / env vars). Cero sintaxis LaTeX/MathJax (`$...$`, `\rightarrow`, `\le`); usar Unicode (`→`, `≤`, `✅`).
- **Dominio AI Security:** Usar únicamente CVEs verificados (`CVE-2025-32711`, `CVE-2025-54135`, `CVE-2025-54136`, `CVE-2025-53773`, `CVE-2025-68664`, `CVE-2026-34070`, `CVE-2025-67644`, `CVE-2025-51471`, `CVE-2025-48889`) y OWASP LLM Top 10 2025.
- **Salida:** Entregar únicamente el código o artefacto solicitado, sin preámbulos ni bloques de pensamiento.
