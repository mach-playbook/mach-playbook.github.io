#!/usr/bin/env python3
"""
Wrapper local de delegación a disco (P0 + P1):
- Antepone tools/llm-context.md al prompt.
- Ejecuta cascada automática según --task-type (architecture, boilerplate, offline).
- Maneja HTTP 429/529 con backoff corto (2s), 1 reintento y registro de 1 línea en wiki/log.md.
- Limpia bloques de pensamiento, fences markdown y preámbulos.
- Escribe a ruta_destino, valida según perfil (.py / .js) y devuelve solo
  'OK <líneas> <bytes>' o el error truncado a máximo 10 líneas.
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTEXT_PATH = REPO_ROOT / "tools" / "llm-context.md"
LOG_PATH = REPO_ROOT / "wiki" / "log.md"
DEFAULT_TIMEOUT = 10
RETRY_BACKOFF_SECONDS = 2
EXIT_FALLBACK_COORDINATOR = 2

MODEL_MAP = {
    "nvidia:kimi": ("nvidia", "moonshotai/kimi-k3.1-pro"),
    "nvidia:lightning": ("nvidia", "nvidia/nemotron-3.5-lightning-30b"),
    "groq:gpt-oss-120b": ("groq", "openai/gpt-oss-120b"),
    "groq:qwen": ("groq", "qwen/qwen3.8-27b"),
    "ollama-local": ("ollama", "qwen3:8b-agent"),
}

CASCADES = {
    "architecture": ["nvidia:kimi", "nvidia:lightning", "groq:gpt-oss-120b"],
    "boilerplate": ["groq:gpt-oss-120b", "groq:qwen", "ollama-local"],
    "offline": ["ollama-local"],
}


def load_env_key(key_name: str) -> str:
    """Lee una clave desde entorno o .env local sin exponerla."""
    val = os.environ.get(key_name, "").strip()
    if val:
        return val
    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith(key_name + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def load_context() -> str:
    """Carga tools/llm-context.md si existe."""
    if CONTEXT_PATH.exists():
        return CONTEXT_PATH.read_text(encoding="utf-8").strip()
    return ""


def append_fallback_log(model_alias: str, short_err: str) -> None:
    """Registra exactamente 1 línea en wiki/log.md ante fallo o 429/529."""
    if not LOG_PATH.exists():
        return
    today = datetime.date.today().isoformat()
    clean_err = re.sub(r"\s+", " ", short_err).strip()[:100]
    entry = f"- [{today}] fallback | `{model_alias}` -> {clean_err}\n"
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(entry)


def check_ollama_health(timeout: int = 3) -> bool:
    """Healthcheck previo a http://localhost:11434/api/tags (timeout <=3s)."""
    try:
        req = urllib.request.Request("http://localhost:11434/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except Exception:
        return False


def clean_model_output(raw: str) -> str:
    """Elimina bloques de razonamiento, fences markdown y preámbulos."""
    text = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(
        r"\[Pensamiento generado\].*?(?=\n\n|\Z)",
        "",
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )
    text = text.strip()
    fence_match = re.search(r"```[a-zA-Z0-9_-]*\n(.*?)```", text, flags=re.DOTALL)
    if fence_match:
        text = fence_match.group(1).strip()
    return text + "\n" if text else ""


def call_provider(model_alias: str, system_prompt: str, user_prompt: str, timeout: int) -> str:
    """Ejecuta la llamada HTTP al proveedor correspondiente."""
    if model_alias not in MODEL_MAP:
        raise ValueError(f"Modelo no soportado: {model_alias}")
    provider, model_id = MODEL_MAP[model_alias]

    if provider == "nvidia":
        api_key = load_env_key("NVIDIA_API_KEY")
        if not api_key:
            raise RuntimeError("Falta NVIDIA_API_KEY")
        url = "https://integrate.api.nvidia.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    elif provider == "groq":
        api_key = load_env_key("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError("Falta GROQ_API_KEY")
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
    else:
        if not check_ollama_health(timeout=3):
            raise RuntimeError("Ollama offline en localhost:11434")
        url = "http://localhost:11434/v1/chat/completions"
        headers = {"Content-Type": "application/json"}

    effective_system = system_prompt
    if model_alias == "nvidia:lightning":
        effective_system += "\nResponde directo con el artefacto final, sin razonamiento."

    payload = {
        "model": model_id,
        "messages": [
            {"role": "system", "content": effective_system},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0.2,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def call_with_cascade(
    cascade: List[str], system_prompt: str, user_prompt: str, timeout: int
) -> Optional[str]:
    """Ejecuta la cascada con 1 reintento en 429/529 y backoff de 2s."""
    for model_alias in cascade:
        for attempt in range(2):
            try:
                return call_provider(model_alias, system_prompt, user_prompt, timeout)
            except urllib.error.HTTPError as exc:
                if exc.code in (429, 529) and attempt == 0:
                    time.sleep(RETRY_BACKOFF_SECONDS)
                    continue
                append_fallback_log(model_alias, f"HTTP {exc.code}")
                break
            except Exception as exc:
                append_fallback_log(model_alias, str(exc))
                break
    return None


def validate_file(dest_path: Path) -> Tuple[bool, str]:
    """Valida sintaxis según extensión (.py o .js CommonJS)."""
    suffix = dest_path.suffix.lower()
    if suffix == ".py":
        proc = subprocess.run(
            [sys.executable, "-m", "py_compile", str(dest_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout).strip().splitlines()[:10]
            return False, "\n".join(err)
        return True, ""

    if suffix == ".js":
        content = dest_path.read_text(encoding="utf-8")
        if re.search(r"^\s*(import\s+|export\s+)", content, flags=re.MULTILINE):
            return False, "Error: sintaxis ESM (import/export) rechazada en proyecto CommonJS."
        proc = subprocess.run(
            ["node", "--check", str(dest_path)],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0:
            err = (proc.stderr or proc.stdout).strip().splitlines()[:10]
            return False, "\n".join(err)
        return True, ""

    return True, ""


def main() -> int:
    parser = argparse.ArgumentParser(description="Wrapper local de delegación a disco (P0+P1)")
    parser.add_argument("--prompt", default="", help="Prompt directo")
    parser.add_argument("--prompt-file", default="", help="Ruta a archivo de prompt")
    parser.add_argument("--out", required=True, help="Ruta de destino del archivo")
    parser.add_argument(
        "--model",
        default="",
        choices=[""] + sorted(MODEL_MAP.keys()),
        help="Alias explícito (si se omite, usa la cascada de --task-type)",
    )
    parser.add_argument(
        "--task-type",
        default="boilerplate",
        choices=sorted(CASCADES.keys()),
        help="Tipo de tarea para seleccionar cascada automática",
    )
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="Timeout HTTP en segundos")
    parser.add_argument("--dry-run", action="store_true", help="Valida contexto, cascada y py_compile sin llamar APIs")
    args = parser.parse_args()

    context = load_context()
    cascade = [args.model] if args.model else list(CASCADES[args.task_type])

    if args.dry_run:
        sample = '"""Dry-run OK."""\nprint("ok")\n'
        dest = Path(args.out)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(sample, encoding="utf-8")
        ok, err = validate_file(dest)
        if not ok:
            print(err, file=sys.stderr)
            return 1
        print(f"OK {len(sample.splitlines())} {len(sample.encode('utf-8'))} dry_run={','.join(cascade)}")
        return 0

    user_prompt = args.prompt
    if args.prompt_file:
        user_prompt = Path(args.prompt_file).read_text(encoding="utf-8")
    if not user_prompt.strip():
        print("Error: --prompt o --prompt-file es obligatorio.", file=sys.stderr)
        return 1

    system_prompt = f"{context}\n\nTipo de tarea: {args.task_type}." if context else f"Tipo de tarea: {args.task_type}."
    raw = call_with_cascade(cascade, system_prompt, user_prompt, args.timeout)
    if raw is None:
        print("FALLBACK_TO_COORDINATOR", file=sys.stderr)
        return EXIT_FALLBACK_COORDINATOR

    cleaned = clean_model_output(raw)
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(cleaned, encoding="utf-8")

    ok, err = validate_file(dest)
    if not ok:
        print(err, file=sys.stderr)
        return 1

    line_count = len(cleaned.splitlines())
    byte_count = len(cleaned.encode("utf-8"))
    print(f"OK {line_count} {byte_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
