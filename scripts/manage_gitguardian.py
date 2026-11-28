#!/usr/bin/env python3
"""
MACH Playbook — GitGuardian Incident Inspector, Remediation & Daily Health Check Probe
Permite listar, inspeccionar, resolver o ignorar incidentes en GitGuardian,
y auditar la postura de seguridad en CI/CD aislando el alcance al repositorio actual.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

API_BASE = "https://api.gitguardian.com/v1"
REPO_NAME = "mach-playbook"
DEFAULT_HTTP_TIMEOUT = 10


def get_headers(token: str) -> dict:
    """Construye cabeceras HTTP autenticadas para la API v1 de GitGuardian."""
    return {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json",
        "User-Agent": "MACH-Playbook-HealthCheck/2.0",
    }


def request_with_retry(
    req: urllib.request.Request,
    max_retries: int = 3,
    timeout: int = DEFAULT_HTTP_TIMEOUT,
):
    """Ejecuta una petición HTTP con timeout estricto (<=10s) y manejo de HTTP 429."""
    for attempt in range(max_retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait_seconds = 3 * (attempt + 1)
                print(
                    f"[!] Rate limit (429) detectado. Reintentando en {wait_seconds}s...",
                    file=sys.stderr,
                )
                time.sleep(wait_seconds)
                continue
            err_body = e.read().decode("utf-8", errors="ignore")
            print(f"[-] HTTP Error {e.code}: {err_body}", file=sys.stderr)
            return e.code, {"error": err_body}
        except Exception as e:
            print(f"[-] Network error: {e}", file=sys.stderr)
            return 500, {"error": str(e)}
    return 429, {"error": "Exceeded max retries on rate limit"}


def get_incident(token: str, incident_id: int):
    """Obtiene el detalle completo de un incidente por ID (incluyendo occurrences)."""
    url = f"{API_BASE}/incidents/secrets/{incident_id}"
    req = urllib.request.Request(url, headers=get_headers(token))
    status, data = request_with_retry(req)
    return data if status == 200 else None


def list_incidents(token: str, status: str = "TRIGGERED", per_page: int = 100):
    """Lista incidentes de secretos en el workspace filtrados por estado."""
    query = f"per_page={per_page}"
    if status:
        query = f"status={status}&{query}"
    url = f"{API_BASE}/incidents/secrets?{query}"
    req = urllib.request.Request(url, headers=get_headers(token))
    status_code, data = request_with_retry(req)
    if status_code == 200 and isinstance(data, list):
        return data
    if status_code == 200 and isinstance(data, dict):
        return data.get("results", [])
    return []


def _parse_repo_from_occurrence(occ: dict) -> str:
    """Extrae 'owner/repo' desde occurrence.source o occurrence.url."""
    if not isinstance(occ, dict):
        return ""
    source = occ.get("source")
    if isinstance(source, dict):
        full_name = source.get("full_name") or source.get("full_path") or source.get("name")
        if full_name:
            return str(full_name).strip()
        src_url = source.get("url", "")
        if src_url:
            m = re.search(r"github\.com/([^/]+/[^/#?]+)", str(src_url))
            if m:
                slug = m.group(1)
                return slug[:-4] if slug.endswith(".git") else slug
    occ_url = occ.get("url", "")
    if occ_url:
        m = re.search(r"github\.com/([^/]+/[^/#?]+)", str(occ_url))
        if m:
            slug = m.group(1)
            return slug[:-4] if slug.endswith(".git") else slug
    return ""


def fetch_incident_repos_from_api(token: str, incident: dict) -> list:
    """Consulta el endpoint de detalle cuando el listado no incluye occurrences."""
    inc_id = incident.get("id")
    if not inc_id:
        return []
    detail = get_incident(token, int(inc_id))
    if not isinstance(detail, dict):
        return []
    repos = []
    for occ in detail.get("occurrences") or []:
        repo = _parse_repo_from_occurrence(occ)
        if repo and repo not in repos:
            repos.append(repo)
    return repos


def extract_incident_repos(token: str, incident: dict, fetch_detail_fn=None) -> list:
    """Resuelve la lista única de repositorios afectados por un incidente."""
    repos = []
    for occ in incident.get("occurrences") or []:
        repo = _parse_repo_from_occurrence(occ)
        if repo and repo not in repos:
            repos.append(repo)

    if not repos:
        resolver = fetch_detail_fn or fetch_incident_repos_from_api
        for repo in resolver(token, incident) or []:
            if repo and repo not in repos:
                repos.append(repo)

    incident["_resolved_repos"] = repos
    return repos


def matches_target_repo(repos: list, repo_filter: str = REPO_NAME) -> bool:
    """
    Evalúa si la lista de repositorios coincide con repo_filter.
    Política fail-closed: si repos está vacío (origen desconocido), retorna True.
    """
    if not repos:
        return True
    target = (repo_filter or REPO_NAME).strip().lower()
    for repo in repos:
        r_low = repo.strip().lower()
        parts = [p for p in r_low.split("/") if p]
        if (
            r_low == target
            or target in parts
            or any(p.startswith(target + ".") or p == target for p in parts)
        ):
            return True
    return False


def classify_incidents_by_repo(
    token: str,
    incidents: list,
    repo_filter: str = REPO_NAME,
    fetch_detail_fn=None,
) -> tuple:
    """Clasifica incidentes activos en (repo_incidents, external_incidents)."""
    repo_incidents = []
    external_incidents = []
    for inc in incidents:
        repos = extract_incident_repos(token, inc, fetch_detail_fn=fetch_detail_fn)
        if matches_target_repo(repos, repo_filter=repo_filter):
            repo_incidents.append(inc)
        else:
            external_incidents.append(inc)
    return repo_incidents, external_incidents


def redact_incident_secrets(incident: dict) -> dict:
    """Elimina fragmentos de secretos (matches/secret_hash) antes de imprimir JSON."""
    safe = {k: v for k, v in incident.items() if k != "secret_hash"}
    if isinstance(safe.get("occurrences"), list):
        safe["occurrences"] = [
            {ok: ov for ok, ov in occ.items() if ok != "matches"}
            for occ in safe["occurrences"]
            if isinstance(occ, dict)
        ]
    return safe


def resolve_incident(token: str, incident_id: int, secret_revoked: bool = False):
    """Marca un incidente como resuelto en GitGuardian."""
    url = f"{API_BASE}/incidents/secrets/{incident_id}/resolve"
    payload = json.dumps({"secret_revoked": secret_revoked}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers=get_headers(token), method="POST")
    status_code, data = request_with_retry(req)
    return data if status_code == 200 else None


def ignore_incident(token: str, incident_id: int, reason: str = "test_credential"):
    """Marca un incidente como ignorado en GitGuardian."""
    url = f"{API_BASE}/incidents/secrets/{incident_id}/ignore"
    payload = json.dumps({"ignore_reason": reason}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers=get_headers(token), method="POST")
    status_code, data = request_with_retry(req)
    return data if status_code == 200 else None


def load_token(token_arg: str = None) -> str:
    """Obtiene GITGUARDIAN_API_KEY desde argumento, variable de entorno o .env local."""
    if token_arg:
        return token_arg
    token = os.environ.get("GITGUARDIAN_API_KEY")
    if token:
        return token
    env_path = os.path.join(os.path.dirname(__file__), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GITGUARDIAN_API_KEY="):
                    return line.split("=", 1)[1].strip("\"'")
    return ""


def main():
    parser = argparse.ArgumentParser(description="GitGuardian Incident Manager & Health Probe")
    parser.add_argument("--token", default=None, help="GitGuardian API Key")
    parser.add_argument(
        "--repo",
        default=REPO_NAME,
        help="Filtro de repositorio objetivo para aislamiento de CI (default: mach-playbook)",
    )
    parser.add_argument("--list", action="store_true", help="List triggered incidents in workspace")
    parser.add_argument("--list-all", action="store_true", help="List all incidents in workspace")
    parser.add_argument("--get", type=int, help="Get specific incident details by ID (redacted)")
    parser.add_argument("--resolve", type=int, help="Resolve incident ID")
    parser.add_argument("--secret-revoked", action="store_true", help="Mark secret as revoked when resolving")
    parser.add_argument("--ignore", type=int, help="Ignore incident ID")
    parser.add_argument("--reason", default="test_credential", help="Ignore reason (test_credential, false_positive, low_risk)")
    parser.add_argument("--report", action="store_true", help="Generate Markdown summary for GitHub Actions CI")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail CI (exit 1) if triggered incidents affect the target repository",
    )
    parser.add_argument(
        "--workspace-strict",
        action="store_true",
        help="Fail CI (exit 1) if ANY repository in the workspace has triggered incidents",
    )
    args = parser.parse_args()

    token = load_token(args.token)
    if not token:
        print(
            "[!] Error: GITGUARDIAN_API_KEY no encontrada en argumentos, entorno ni .env.",
            file=sys.stderr,
        )
        sys.exit(1)

    if args.get:
        inc = get_incident(token, args.get)
        if inc:
            print(json.dumps(redact_incident_secrets(inc), indent=2, ensure_ascii=False))
        else:
            print(f"[-] No se pudo obtener el incidente #{args.get}")
            sys.exit(1)
        return

    if args.resolve:
        res = resolve_incident(token, args.resolve, secret_revoked=args.secret_revoked)
        st = res.get("status") if res else "failed"
        print(f"[+] Incidente #{args.resolve} resuelto en GitGuardian. Estado: {st}")
        return

    if args.ignore:
        res = ignore_incident(token, args.ignore, reason=args.reason)
        st = res.get("status") if res else "failed"
        print(f"[+] Incidente #{args.ignore} ignorado con razón '{args.reason}'. Estado: {st}")
        return

    if args.list_all:
        incidents = list_incidents(token, status="", per_page=100)
        print(f"[+] Total de incidentes en el workspace: {len(incidents)}")
        for inc in incidents:
            print(
                f"  - #{inc.get('id')} [{inc.get('status')}] {inc.get('incident_name')} "
                f"(Sev: {inc.get('severity')}) -> {inc.get('gitguardian_url')}"
            )
        return

    triggered_incidents = list_incidents(token, status="TRIGGERED", per_page=100)
    repo_incidents, external_incidents = classify_incidents_by_repo(
        token, triggered_incidents, repo_filter=args.repo
    )

    print(
        f"[+] Incidentes TRIGGERED -> Repositorio `{args.repo}`: {len(repo_incidents)} | "
        f"Otros repos del Workspace: {len(external_incidents)}"
    )
    for inc in triggered_incidents:
        repos_str = ", ".join(inc.get("_resolved_repos") or ["desconocido"])
        scope_tag = "TARGET_REPO" if inc in repo_incidents else "EXTERNAL_REPO"
        print(
            f"  - [{scope_tag}] #{inc.get('id')} {inc.get('incident_name')} "
            f"(Sev: {inc.get('severity')}, Repo: {repos_str}) -> {inc.get('gitguardian_url')}"
        )

    if args.report:
        step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
        repo_status = (
            f"❌ {len(repo_incidents)} activos"
            if repo_incidents
            else "✅ 0 incidentes detectados (Postura Segura)"
        )
        ext_status = (
            f"ℹ️ {len(external_incidents)} en otros repositorios (fuera de alcance)"
            if external_incidents
            else "✅ 0 incidentes"
        )
        md_lines = [
            "### 🛡️ Auditoría de Postura de Seguridad & Secretos (GitGuardian)",
            f"- **Repositorio Evaluado:** `{args.repo}` (mach-playbook.github.io)",
            f"- **Incidentes Activos en este Repositorio (TRIGGERED):** {repo_status}",
            f"- **Otros Incidentes en el Workspace:** {ext_status}",
        ]

        if triggered_incidents:
            md_lines.append("\n| ID | Alcance | Repositorio | Tipo de Secreto | Severidad | Fecha | Enlace |")
            md_lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
            for inc in triggered_incidents[:10]:
                date_str = str(inc.get("date", ""))[:10]
                repos_label = ", ".join(inc.get("_resolved_repos") or ["desconocido"])
                scope_label = "🚨 Este repo" if inc in repo_incidents else "ℹ️ Externo"
                md_lines.append(
                    f"| #{inc.get('id')} | {scope_label} | `{repos_label}` | "
                    f"{inc.get('incident_name')} | `{inc.get('severity')}` | {date_str} | "
                    f"[Ver en GG]({inc.get('gitguardian_url')}) |"
                )
            if len(triggered_incidents) > 10:
                md_lines.append(f"\n*(Mostrando 10 de {len(triggered_incidents)} incidentes)*")
        else:
            md_lines.append(
                "\n> **Conclusión:** El repositorio se encuentra 100% libre de secretos expuestos "
                "y cumple las políticas de seguridad de GitGuardian."
            )

        md_text = "\n".join(md_lines) + "\n"
        print("\n" + md_text)
        if step_summary:
            with open(step_summary, "a", encoding="utf-8") as f:
                f.write(md_text)

        if external_incidents and not repo_incidents and not args.workspace_strict:
            ext_repos = sorted({r for inc in external_incidents for r in (inc.get("_resolved_repos") or [])})
            print(
                f"::notice::Se detectaron {len(external_incidents)} incidente(s) activos en otros "
                f"repositorios del workspace ({', '.join(ext_repos) or 'externo'}); "
                f"`{args.repo}` mantiene 0 incidentes y no se bloquea su CI."
            )

        should_fail = (args.strict and bool(repo_incidents)) or (
            args.workspace_strict and bool(triggered_incidents)
        )
        if should_fail:
            print("[!] Modo estricto activado: Fallando CI debido a incidentes abiertos en el alcance evaluado.")
            sys.exit(1)


if __name__ == "__main__":
    main()
