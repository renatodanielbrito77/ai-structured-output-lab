"""Adaptador Ollama usando sua API compatível com OpenAI."""

from .compatible_adapter import OpenAICompatibleIncidentExtractor


class OllamaIncidentExtractor(OpenAICompatibleIncidentExtractor):
    """Executa uma chamada local ao Ollama com saída estruturada."""

    def __init__(
        self,
        model: str = "qwen2.5:1.5b",
        base_url: str = "http://ollama:11434/v1",
        timeout: float = 120.0,
    ) -> None:
        super().__init__(
            api_key="ollama",
            model=model,
            base_url=base_url,
            timeout=timeout,
        )
