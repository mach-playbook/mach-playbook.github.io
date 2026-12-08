#!/usr/bin/env python3
"""
Limpiador seguro de artefactos NTFS `*:Zone.Identifier` (Python 3.8+ puro).

Evita comandos `find` inline con quoting frágil entre PowerShell 5.1 y WSL.
Excluye `.git`, `node_modules`, `vendor` y `.metrics`.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {".git", "node_modules", "vendor", ".metrics"}
ZONE_SUFFIX = ":Zone.Identifier"


def scan_zone_files(root: Path) -> List[Path]:
    """Recorre `root` podando directorios excluidos y retorna rutas `*:Zone.Identifier`."""
    matches: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(str(root)):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for name in sorted(filenames):
            if name.endswith(ZONE_SUFFIX):
                matches.append(Path(dirpath) / name)
    return matches


def clean_zone_files(root: Path, dry_run: bool = False) -> Tuple[int, int]:
    """Elimina (o lista en modo --dry-run) los archivos `*:Zone.Identifier`."""
    targets = scan_zone_files(root)
    mode = "[DRY-RUN]" if dry_run else "[CLEAN]"
    removed = 0
    errors = 0

    for target in targets:
        try:
            rel = target.relative_to(root)
        except ValueError:
            rel = target

        if dry_run:
            print(f"{mode} {rel}")
            continue

        try:
            os.remove(str(target))
            print(f"{mode} Eliminado: {rel}")
            removed += 1
        except OSError as exc:
            print(f"{mode} Error al eliminar {rel}: {exc}", file=sys.stderr)
            errors += 1

    if dry_run:
        print(f"{mode} Total detectados: {len(targets)}")
    else:
        print(f"{mode} Eliminados: {removed}, errores: {errors}, detectados: {len(targets)}")
    return len(targets), errors


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Elimina archivos NTFS *:Zone.Identifier de forma segura."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Lista los archivos que se eliminarían sin borrarlos.",
    )
    parser.add_argument(
        "--root",
        default=str(REPO_ROOT),
        help="Directorio raíz a limpiar (por defecto la raíz del repositorio).",
    )
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if not root.exists() or not root.is_dir():
        print(f"Error: directorio raíz inválido: {root}", file=sys.stderr)
        return 1

    _, errors = clean_zone_files(root, dry_run=args.dry_run)
    return 1 if errors > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
