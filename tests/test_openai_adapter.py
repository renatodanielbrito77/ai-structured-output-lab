from types import SimpleNamespace

from incident_structurer.models import IncidentRecord, StructuredIncident
from incident_structurer.openai_adapter import OpenAIIncidentExtractor


def test_openai_adapter_requests_structured_response_once(monkeypatch) -> None:
    expected = StructuredIncident(
        incident=IncidentRecord(description="Relato recebido."),
    )
    calls: list[dict[str, object]] = []

    class FakeCompletions:
        def parse(self, **kwargs):
            calls.append(kwargs)
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(parsed=expected))]
            )

    class FakeClient:
        def __init__(self, api_key: str, **kwargs):
            assert api_key == "test-key"
            assert kwargs["timeout"] == 42.0
            self.chat = SimpleNamespace(completions=FakeCompletions())

    monkeypatch.setattr("incident_structurer.compatible_adapter.OpenAI", FakeClient)
    extractor = OpenAIIncidentExtractor("test-key", model="test-model", timeout=42.0)

    result = extractor([{"role": "user", "content": "Relato"}])

    assert result == expected
    assert len(calls) == 1
    assert calls[0]["model"] == "test-model"
    assert calls[0]["response_format"] is StructuredIncident
    assert calls[0]["temperature"] == 0
