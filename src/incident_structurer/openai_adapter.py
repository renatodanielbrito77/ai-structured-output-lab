"""Adaptador OpenAI para o contrato do MVP."""

from .compatible_adapter import OpenAICompatibleIncidentExtractor


class OpenAIIncidentExtractor(OpenAICompatibleIncidentExtractor):
    """Executa uma chamada OpenAI com saída Pydantic estruturada."""

    def __init__(
        self,
        api_key: str,
        model: str = "gpt-4o-mini",
        timeout: float = 120.0,
    ) -> None:
        super().__init__(api_key=api_key, model=model, timeout=timeout)
