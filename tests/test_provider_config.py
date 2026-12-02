import sys

from incident_structurer.cli import main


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
