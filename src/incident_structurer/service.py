"""Caso de uso principal do MVP."""

from collections.abc import Callable

from .models import StructuredIncident
from .prompt import build_messages

ModelCaller = Callable[[list[dict[str, str]]], StructuredIncident]


class IncidentStructurer:
    """Orquestra uma única chamada a um modelo e valida sua resposta."""

    def __init__(self, model_caller: ModelCaller) -> None:
        self._model_caller = model_caller

    def structure(self, report: str) -> StructuredIncident:
        messages = build_messages(report)
        result = self._model_caller(messages)
        if not isinstance(result, StructuredIncident):
            raise TypeError("O adaptador do modelo deve retornar StructuredIncident.")
        return result.normalized()
