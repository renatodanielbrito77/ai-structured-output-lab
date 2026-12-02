import sys

from incident_structurer.cli import main


def test_cli_requires_api_key(monkeypatch, capsys) -> None:
    monkeypatch.setattr(sys, "argv", ["incident-structurer", "--text", "Relato"])
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    result = main()

    captured = capsys.readouterr()
    assert result == 2
    assert "OPENAI_API_KEY" in captured.err
