import sys

from incident_structurer.cli import main
from incident_structurer.models import IncidentRecord, StructuredIncident


def test_cli_rejects_unknown_provider(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["incident-structurer", "--text", "Relato"])
    monkeypatch.setenv("LLM_PROVIDER", "unknown")

    result = main()

    assert result == 2
    assert "provedor desconhecido" in capsys.readouterr().err


def test_cli_openai_requires_key(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["incident-structurer", "--text", "Relato"])
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result = main()

    assert result == 2
    assert "provedor OpenAI" in capsys.readouterr().err


def test_cli_structures_report_with_selected_provider(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["incident-structurer", "--text", "Relato"])
    monkeypatch.setenv("LLM_PROVIDER", "ollama")

    class FakeExtractor:
        def __call__(self, _messages):
            return StructuredIncident(
                incident=IncidentRecord(description="Relato estruturado.")
            )

    monkeypatch.setattr("incident_structurer.cli.OllamaIncidentExtractor", lambda **_: FakeExtractor())

    result = main()

    assert result == 0
    assert '"description": "Relato estruturado."' in capsys.readouterr().out
