"""Interface de linha de comando do MVP."""

import argparse
import os
import sys
from pathlib import Path

from openai import APIConnectionError, APIStatusError, APITimeoutError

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
    try:
        report = args.text if args.text is not None else args.file.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Erro: arquivo não encontrado: {args.file}", file=sys.stderr)
        return 2
    except IsADirectoryError:
        print(f"Erro: o caminho informado é um diretório: {args.file}", file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print(f"Erro: o arquivo não está em UTF-8: {args.file}", file=sys.stderr)
        return 2

    if not report.strip():
        print("Erro: o relato não pode ser vazio.", file=sys.stderr)
        return 2

    try:
        try:
            timeout = float(os.getenv("LLM_TIMEOUT_SECONDS", "120"))
        except ValueError:
            print("Erro: LLM_TIMEOUT_SECONDS deve ser um número positivo.", file=sys.stderr)
            return 2
        if timeout <= 0:
            print("Erro: LLM_TIMEOUT_SECONDS deve ser maior que zero.", file=sys.stderr)
            return 2

        provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        if provider == "ollama":
            model = os.getenv("OLLAMA_MODEL", "qwen2.5:1.5b")
            base_url = os.getenv("OLLAMA_BASE_URL", "http://ollama:11434/v1")
            extractor = OllamaIncidentExtractor(
                model=model,
                base_url=base_url,
                timeout=timeout,
            )
        elif provider == "openai":
            api_key = os.getenv("OPENAI_API_KEY", "")
            if not api_key:
                print("Erro: defina OPENAI_API_KEY para usar o provedor OpenAI.", file=sys.stderr)
                return 2
            extractor = OpenAIIncidentExtractor(
                api_key,
                os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                timeout,
            )
        else:
            print(f"Erro: provedor desconhecido: {provider}", file=sys.stderr)
            return 2
        result = IncidentStructurer(extractor).structure(report)
    except APITimeoutError:
        print("Erro: tempo limite excedido ao aguardar o provedor LLM.", file=sys.stderr)
        return 1
    except APIConnectionError:
        print("Erro: não foi possível conectar ao provedor LLM.", file=sys.stderr)
        return 1
    except APIStatusError as error:
        print(
            f"Erro HTTP do provedor LLM ({error.status_code}).",
            file=sys.stderr,
        )
        return 1
    except Exception as error:  # CLI boundary: present a concise user-facing error.
        print(f"Erro ao estruturar o relato: {error}", file=sys.stderr)
        return 1

    print(result.model_dump_json(indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
