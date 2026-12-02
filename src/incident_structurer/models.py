"""Modelos do contrato de saída do MVP."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IncidentRecord(BaseModel):
    """Dados extraídos diretamente do relato, sem inferência."""

    model_config = ConfigDict(extra="forbid")

    summary: str | None = None
    description: str | None = None
    occurred_at: str | None = None
    detected_at: str | None = None
    affected_service: str | None = None
    affected_location: str | None = None
    symptoms: list[str] = Field(default_factory=list)
    reported_by: str | None = None
    status: str | None = None

    @field_validator("symptoms")
    @classmethod
    def symptoms_must_not_contain_empty_values(cls, value: list[str]) -> list[str]:
        if any(not symptom.strip() for symptom in value):
            raise ValueError("symptoms não pode conter valores vazios")
        return value


class StructuredIncident(BaseModel):
    """Resposta completa produzida pelo extrator."""

    model_config = ConfigDict(extra="forbid")

    incident: IncidentRecord
    extraction_notes: list[str] = Field(default_factory=list)

    @field_validator("extraction_notes")
    @classmethod
    def notes_must_not_contain_empty_values(cls, value: list[str]) -> list[str]:
        if any(not note.strip() for note in value):
            raise ValueError("extraction_notes não pode conter valores vazios")
        return value

    def normalized(self) -> Self:
        """Retorna uma cópia validada para serialização determinística."""

        return type(self).model_validate(self.model_dump())
