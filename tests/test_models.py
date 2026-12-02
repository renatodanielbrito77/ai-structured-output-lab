import pytest
from pydantic import ValidationError

from incident_structurer.models import IncidentRecord, StructuredIncident


def test_missing_information_is_explicitly_null_or_empty() -> None:
    result = StructuredIncident(incident=IncidentRecord(description="Alguns clientes relataram lentidão."))

    assert result.incident.occurred_at is None
    assert result.incident.affected_service is None
    assert result.incident.symptoms == []
    assert result.extraction_notes == []


def test_unknown_fields_are_rejected() -> None:
    with pytest.raises(ValidationError):
        StructuredIncident(
            incident={"invented_fact": "causa desconhecida"},
        )


def test_empty_symptom_is_rejected() -> None:
    with pytest.raises(ValidationError):
        IncidentRecord(symptoms=[" "])
