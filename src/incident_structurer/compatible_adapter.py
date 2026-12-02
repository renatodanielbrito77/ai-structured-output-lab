"""Adaptador para APIs compatíveis com o formato OpenAI."""

from openai import OpenAI

from .models import StructuredIncident


class OpenAICompatibleIncidentExtractor:
    """Executa uma chamada estruturada contra OpenAI ou Ollama."""

    def __init__(
        self,
        api_key: str,
        model: str,
        base_url: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        if not api_key.strip():
            raise ValueError("A chave da API compatível não pode ser vazia.")
        if not model.strip():
            raise ValueError("O nome do modelo não pode ser vazio.")
        if timeout <= 0:
            raise ValueError("O timeout deve ser maior que zero.")
        client_options: dict[str, object] = {"api_key": api_key, "timeout": timeout}
        if base_url is not None:
            client_options["base_url"] = base_url
        self._client = OpenAI(**client_options)
        self._model = model

    def __call__(self, messages: list[dict[str, str]]) -> StructuredIncident:
        completion = self._client.chat.completions.parse(
            model=self._model,
            messages=messages,
            response_format=StructuredIncident,
            temperature=0,
        )
        parsed = completion.choices[0].message.parsed
        if parsed is None:
            raise ValueError("O modelo não retornou uma resposta estruturada.")
        return parsed
