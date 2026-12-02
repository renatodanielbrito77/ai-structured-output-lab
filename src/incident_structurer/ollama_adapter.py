"""Adaptador Ollama usando sua API compatível com OpenAI."""

from .compatible_adapter import OpenAICompatibleIncidentExtractor


class OllamaIncidentExtractor(OpenAICompatibleIncidentExtractor):
    """Executa uma chamada local ao Ollama com saída estruturada."""

    def __init__(
        self,
        model: str = "llama3.2:3b",
        base_url: str = "http://ollama:11434/v1",
    ) -> None:
        super().__init__(api_key="ollama", model=model, base_url=base_url)
