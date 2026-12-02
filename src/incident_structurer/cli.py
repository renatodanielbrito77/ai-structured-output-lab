"""Interface de linha de comando do MVP."""

import argparse
import os
import sys
from pathlib import Path

from .ollama_adapter import OllamaIncidentExtractor
from .openai_adapter import OpenAIIncidentExtractor
from .service import IncidentStructurer


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Transforma um relato livre em JSON estruturado."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Relato textual do incidente.")
    source.add_argument("--file", type=Path, help="Arquivo contendo o relato.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    report = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
    try:
        provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        if provider == "ollama":
            model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
            base_url = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434/v1")
            extractor = OllamaIncidentExtractor(model=model, base_url=base_url)
        elif provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                print("Erro: defina OPENAI_API_KEY para usar o provedor OpenAI.", file=sys.stderr)
                return 2
            extractor = OpenAIIncidentExtractor(
                api_key,
                os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            )
        else:
            print(f"Erro: provedor desconhecido: {provider}", file=sys.stderr)
            return 2
        result = IncidentStructurer(extractor).structure(report)
    except Exception as error:  # CLI boundary: present a concise user-facing error.
        print(f"Erro ao estruturar o relato: {error}", file=sys.stderr)
        return 1

    print(result.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
