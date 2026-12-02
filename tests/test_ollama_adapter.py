from types import SimpleNamespace

from incident_structurer.models import IncidentRecord, StructuredIncident
from incident_structurer.ollama_adapter import OllamaIncidentExtractor


def test_ollama_adapter_uses_local_openai_compatible_endpoint(monkeypatch) -> None:
    expected = StructuredIncident(incident=IncidentRecord(description="Relato local."))
    options: dict[str, str] = {}

    class FakeClient:
        def __init__(self, **kwargs):
            options.update(kwargs)
            self.chat = SimpleNamespace(
                completions=SimpleNamespace(
                    parse=lambda **_: SimpleNamespace(
                        choices=[SimpleNamespace(message=SimpleNamespace(parsed=expected))]
                    )
                )
            )

    monkeypatch.setattr("incident_structurer.compatible_adapter.OpenAI", FakeClient)
    result = OllamaIncidentExtractor(model="test-model", base_url="http://ollama:11434/v1")(
        [{"role": "user", "content": "Relato"}]
    )

    assert result == expected
    assert options == {
        "api_key": "ollama",
        "base_url": "http://ollama:11434/v1",
        "timeout": 120.0,
    }
