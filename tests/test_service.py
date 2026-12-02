from incident_structurer.models import IncidentRecord, StructuredIncident
from incident_structurer.service import IncidentStructurer


def test_service_makes_one_model_call_and_returns_validated_result() -> None:
    calls: list[list[dict[str, str]]] = []

    def fake_model(messages: list[dict[str, str]]) -> StructuredIncident:
        calls.append(messages)
        return StructuredIncident(
            incident=IncidentRecord(
                description="Alguns clientes relataram lentidão no aplicativo.",
                symptoms=["lentidão no aplicativo"],
            )
        )

    result = IncidentStructurer(fake_model).structure(
        "Alguns clientes relataram lentidão no aplicativo."
    )

    assert len(calls) == 1
    assert len(calls[0]) == 2
    assert result.incident.description == "Alguns clientes relataram lentidão no aplicativo."
    assert result.incident.occurred_at is None
    assert result.incident.affected_location is None


def test_service_rejects_adapter_returning_unvalidated_data() -> None:
    def fake_model(_: list[dict[str, str]]) -> dict[str, object]:
        return {"incident": {"summary": "inventado"}}

    try:
        IncidentStructurer(fake_model).structure("Relato")
    except TypeError as error:
        assert "StructuredIncident" in str(error)
    else:
        raise AssertionError("A resposta inválida deveria ser rejeitada.")
