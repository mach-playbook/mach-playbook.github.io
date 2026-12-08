#!/usr/bin/env python3
"""
MCP Budget & Telemetry Ledger (Python 3.8+ puro).

Agrega telemetría desde `.metrics/ai_telemetry.jsonl` (proyecto) y el log global
`agent-telemetry.jsonl` (Windows / WSL) para reportar consumo, latencia P95,
tasa de fallos, alertas de cuota (≤ 20%), ALERTA ESTABILIDAD y ALERTA ROUTING.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOCAL_LOG = REPO_ROOT / ".metrics" / "ai_telemetry.jsonl"
DEFAULT_GLOBAL_LOG_WIN = Path(
    r"C:\Users\lenin\AppData\Local\Xeon-Nexus-Sentinel\logs\agent-telemetry.jsonl"
)
DEFAULT_GLOBAL_LOG_WSL = Path(
    "/mnt/c/Users/lenin/AppData/Local/Xeon-Nexus-Sentinel/logs/agent-telemetry.jsonl"
)

PROVIDER_ALIASES = {
    "groq": "groq-cloud",
    "groq-cloud": "groq-cloud",
    "ollama": "ollama-local",
    "ollama-local": "ollama-local",
    "nvidia": "nvidia-nim",
    "nvidia-nim": "nvidia-nim",
}

SENSITIVE_CATEGORIES = {
    "secretos_offline",
    "secretos",
    "secrets",
    "offline",
    "sensitive",
}

FAIL_STATUSES = {"fail", "error", "timeout"}


def resolve_global_log(custom_path: Optional[str]) -> Path:
    """Resuelve la ruta al log global según Windows o WSL/Linux."""
    if custom_path:
        return Path(custom_path)
    if os.name == "nt":
        return DEFAULT_GLOBAL_LOG_WIN
    return DEFAULT_GLOBAL_LOG_WSL


def normalize_provider(raw_provider: Any) -> str:
    """Normaliza alias de proveedores MCP a nombres canónicos."""
    key = str(raw_provider or "unknown").strip().lower()
    return PROVIDER_ALIASES.get(key, key or "unknown")


def load_jsonl_records(path: Path) -> Tuple[List[Dict[str, Any]], int]:
    """Lee un archivo JSONL tolerando ausencias o líneas corruptas."""
    if not path.exists() or not path.is_file():
        return [], 0
    records: List[Dict[str, Any]] = []
    skipped = 0
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            text = line.strip()
            if not text:
                continue
            try:
                obj = json.loads(text)
            except ValueError:
                skipped += 1
                continue
            if isinstance(obj, dict):
                records.append(obj)
            else:
                skipped += 1
    return records, skipped


def percentile_95(values: List[float]) -> Optional[int]:
    """Calcula el percentil 95 (entero en ms) usando interpolación lineal."""
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return int(round(ordered[0]))
    rank = 0.95 * (len(ordered) - 1)
    low = int(math.floor(rank))
    high = int(math.ceil(rank))
    if low == high:
        return int(round(ordered[low]))
    weight = rank - low
    interp = ordered[low] * (1.0 - weight) + ordered[high] * weight
    return int(round(interp))


def aggregate_telemetry(records: List[Dict[str, Any]]) -> Tuple[Dict[str, Dict[str, Any]], List[str]]:
    """Agrega métricas por proveedor y evalúa alertas de cuota, estabilidad y routing."""
    stats: Dict[str, Dict[str, Any]] = {}
    non_sensitive_total = 0
    non_sensitive_ollama = 0

    for row in records:
        provider = normalize_provider(row.get("provider"))
        bucket = stats.setdefault(
            provider,
            {
                "calls": 0,
                "ok": 0,
                "fails": 0,
                "durations": [],
                "tokens_in": 0,
                "tokens_out": 0,
                "min_quota": None,
                "quota_alert_flag": False,
            },
        )

        calls = row.get("calls", 1)
        try:
            call_count = max(1, int(calls))
        except (TypeError, ValueError):
            call_count = 1
        bucket["calls"] += call_count

        status = str(row.get("status", "")).strip().lower()
        if status == "ok":
            bucket["ok"] += call_count
        elif status in FAIL_STATUSES:
            bucket["fails"] += call_count

        duration = row.get("duration_ms")
        if isinstance(duration, (int, float)) and duration >= 0:
            bucket["durations"].append(float(duration))

        in_tok = row.get("est_in_tokens", 0)
        out_tok = row.get("est_out_tokens", 0)
        if isinstance(in_tok, (int, float)):
            bucket["tokens_in"] += int(in_tok)
        if isinstance(out_tok, (int, float)):
            bucket["tokens_out"] += int(out_tok)

        quota_pct = row.get("quota_remaining_pct")
        if isinstance(quota_pct, (int, float)):
            q_val = float(quota_pct)
            if bucket["min_quota"] is None or q_val < bucket["min_quota"]:
                bucket["min_quota"] = q_val

        if bool(row.get("quota_alert", False)):
            bucket["quota_alert_flag"] = True

        category = str(row.get("category", "")).strip().lower()
        is_sensitive = bool(row.get("sensitive", False)) or (category in SENSITIVE_CATEGORIES)
        if not is_sensitive:
            non_sensitive_total += call_count
            if provider == "ollama-local":
                non_sensitive_ollama += call_count

    alerts: List[str] = []
    for provider in sorted(stats.keys()):
        b = stats[provider]
        calls = b["calls"]
        fail_pct = (b["fails"] / calls * 100.0) if calls > 0 else 0.0
        b["fail_pct"] = fail_pct
        b["p95_ms"] = percentile_95(b["durations"])

        if (b["min_quota"] is not None and b["min_quota"] <= 20.0) or b["quota_alert_flag"]:
            q_str = f"{b['min_quota']:.1f}%" if b["min_quota"] is not None else "flag=True"
            alerts.append(
                f"ALERTA CUOTA (≤ 20%): `{provider}` reporta cuota mínima {q_str}."
            )

        if calls >= 3 and fail_pct > 10.0:
            alerts.append(
                f"ALERTA ESTABILIDAD: `{provider}` tiene {fail_pct:.1f}% de fallos "
                f"({b['fails']}/{calls} llamadas ≥ 3)."
            )

    if non_sensitive_total > 0:
        ollama_pct = non_sensitive_ollama / non_sensitive_total * 100.0
        if ollama_pct > 25.0:
            alerts.append(
                f"ALERTA ROUTING: `ollama-local` atendió {ollama_pct:.1f}% "
                f"({non_sensitive_ollama}/{non_sensitive_total}) de tareas no-sensibles (> 25%)."
            )

    return stats, alerts


def format_markdown(
    stats: Dict[str, Dict[str, Any]],
    alerts: List[str],
    sources_info: List[str],
) -> str:
    """Renderiza el resumen del ledger MCP en Markdown legible."""
    lines = [
        "## MCP Budget & Telemetry Ledger",
        "",
        "Fuentes: " + " | ".join(sources_info),
        "",
        "| Proveedor | Llamadas | OK | Fallos | Fallo % | P95 | Tokens In | Tokens Out | Cuota Min % |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    if not stats:
        lines.append("| *(sin datos)* | 0 | 0 | 0 | 0.0% | N/A | 0 | 0 | N/A |")
    else:
        for provider in sorted(stats.keys()):
            b = stats[provider]
            p95_str = f"{b['p95_ms']} ms" if b["p95_ms"] is not None else "N/A"
            quota_str = f"{b['min_quota']:.1f}%" if b["min_quota"] is not None else "N/A"
            lines.append(
                f"| `{provider}` | {b['calls']} | {b['ok']} | {b['fails']} | "
                f"{b['fail_pct']:.1f}% | {p95_str} | {b['tokens_in']} | "
                f"{b['tokens_out']} | {quota_str} |"
            )

    lines.append("")
    lines.append("### Alertas")
    if alerts:
        for alert in alerts:
            lines.append(f"- {alert}")
    else:
        lines.append("- Sin alertas activas.")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Genera resumen de telemetría y alertas MCP."
    )
    parser.add_argument(
        "--summary-md",
        action="store_true",
        help="Imprime el resumen en formato tabla Markdown.",
    )
    parser.add_argument(
        "--local-log",
        default=str(DEFAULT_LOCAL_LOG),
        help="Ruta opcional al log JSONL local del proyecto.",
    )
    parser.add_argument(
        "--global-log",
        default=None,
        help="Ruta opcional al log JSONL global.",
    )
    args = parser.parse_args(argv)

    local_path = Path(args.local_log)
    global_path = resolve_global_log(args.global_log)

    local_rows, local_skip = load_jsonl_records(local_path)
    global_rows, global_skip = load_jsonl_records(global_path)
    all_rows = local_rows + global_rows

    sources_info = [
        f"local `{local_path}` ({len(local_rows)} eventos"
        + (f", {local_skip} omitidos)" if local_skip else ")"),
        f"global `{global_path}` ({len(global_rows)} eventos"
        + (f", {global_skip} omitidos)" if global_skip else ")"),
    ]

    stats, alerts = aggregate_telemetry(all_rows)
    if args.summary_md:
        print(format_markdown(stats, alerts, sources_info))
    else:
        payload = {
            "sources": sources_info,
            "providers": {
                k: {kk: vv for kk, vv in v.items() if kk != "durations"}
                for k, v in stats.items()
            },
            "alerts": alerts,
        }
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
