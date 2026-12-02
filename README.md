# AI Structured Output Lab

MVP em Python para transformar um relato livre de incidente em JSON estruturado, usando uma única chamada a um LLM e um contrato validado por Pydantic. A execução padrão usa Ollama localmente via Docker com `qwen2.5:1.5b`; OpenAI permanece disponível como alternativa.

## Escopo

O projeto extrai fatos explicitamente presentes no relato. Informações ausentes ficam como `null` ou listas vazias. O MVP não faz diagnóstico, severidade, recomendação, RAG ou agente.

A proposta aprovada está em [docs/MVP_PROPOSTA.md](docs/MVP_PROPOSTA.md).

## Requisitos

- Python 3.11 ou superior;
- Docker e Docker Compose para execução padrão com Ollama;
- uma chave de API da OpenAI somente quando `LLM_PROVIDER=openai`.

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Configure as variáveis de ambiente para Ollama:

```bash
cp .env.example .env
```

Para usar OpenAI fora do Docker, defina `LLM_PROVIDER=openai` e configure `OPENAI_API_KEY`.
`LLM_TIMEOUT_SECONDS` controla o tempo máximo de espera por chamada e tem padrão de 120 segundos. As imagens Docker são fixadas por digest para evitar mudanças silenciosas de ambiente.

## Uso

Com texto direto:

```bash
docker compose run --rm app --text "Desde 14h20, usuários do portal financeiro recebem erro 502 ao consultar faturas."
```

Com arquivo:

```bash
docker compose run --rm -v "$PWD/relato.txt:/app/relato.txt:ro" app --file /app/relato.txt
```

Também é possível executar sem instalar o entrypoint:

```bash
LLM_PROVIDER=openai OPENAI_API_KEY="sua-chave" PYTHONPATH=src python -m incident_structurer.cli --text "Alguns clientes relataram lentidão no aplicativo."
```

## Testes

Os testes usam um adaptador falso e não fazem chamadas externas:

```bash
pytest
pytest --cov=incident_structurer --cov-report=term-missing
```

Eles verificam contrato, campos ausentes, rejeição de campos desconhecidos, prompt de não-inferência e o requisito de uma única chamada ao modelo.

Erros de arquivo, relato vazio, timeout, indisponibilidade e respostas HTTP do provedor são tratados explicitamente pela CLI.

## Limitações

JSON válido não garante extração semanticamente correta. Horários relativos, referências ambíguas e resumos podem exigir revisão humana. Não use este MVP como fonte única para decisões de resposta a incidentes. O Qdrant não é usado neste MVP porque RAG está fora do escopo aprovado.

Não envie dados sensíveis reais sem avaliar previamente os requisitos de privacidade e segurança aplicáveis.
