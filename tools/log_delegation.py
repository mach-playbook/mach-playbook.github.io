#!/usr/bin/env python3
"""
Telemetría de eficiencia de delegaciones (P2):
Registra eventos en .delegation_log.jsonl y calcula:
- Tasa de éxito
- Tasa de corrección posterior por el coordinador (objetivo < 20%)
- Porcentaje de delegaciones sobre el umbral de tamaño (>= 150 líneas)
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_FILE = REPO_ROOT / ".delegation_log.jsonl"
SIZE_THRESHOLD_LINES = 150


def record_event(
    model: str,
    task_type: str,
    status: str,
    lines_returned: int,
    corrected: bool,
    target_file: str,
) -> None:
    """Agrega un evento JSONL al registro local."""
    entry = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model": model,
        "task_type": task_type,
        "status": status,
        "lines_returned": lines_returned,
        "corrected_by_coordinator": corrected,
        "target_file": target_file,
    }
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"OK recorded {model} ({status}, {lines_returned} lines)")


def print_summary() -> None:
    """Imprime métricas agregadas de eficiencia de delegación."""
    if not LOG_FILE.exists():
        print("Total: 0 | Success: 0.0% | CorrectionRate: 0.0% (target <20%) | Above150Lines: 0.0%")
        return
    rows = [
        json.loads(line)
        for line in LOG_FILE.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    total = len(rows)
    if total == 0:
        print("Total: 0 | Success: 0.0% | CorrectionRate: 0.0% (target <20%) | Above150Lines: 0.0%")
        return
    ok_count = sum(1 for r in rows if r.get("status") == "ok")
    corr_count = sum(1 for r in rows if r.get("corrected_by_coordinator"))
    large_count = sum(1 for r in rows if int(r.get("lines_returned", 0)) >= SIZE_THRESHOLD_LINES)
    print(
        f"Total: {total} | "
        f"Success: {ok_count / total * 100:.1f}% | "
        f"CorrectionRate: {corr_count / total * 100:.1f}% (target <20%) | "
        f"Above150Lines: {large_count / total * 100:.1f}%"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Delegation efficiency telemetry (P2)")
    parser.add_argument("--record", action="store_true", help="Registrar un evento")
    parser.add_argument("--summary", action="store_true", help="Mostrar resumen")
    parser.add_argument("--model", default="")
    parser.add_argument("--task-type", default="boilerplate")
    parser.add_argument("--status", default="ok", choices=["ok", "fail"])
    parser.add_argument("--lines", type=int, default=0)
    parser.add_argument("--corrected", action="store_true")
    parser.add_argument("--target", default="")
    args = parser.parse_args()

    if args.record:
        if not args.model:
            print("Error: --model requerido con --record", file=sys.stderr)
            return 1
        record_event(args.model, args.task_type, args.status, args.lines, args.corrected, args.target)
        return 0

    print_summary()
    return 0


if __name__ == "__main__":
    sys.exit(main())
