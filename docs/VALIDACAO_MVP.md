# Validação do MVP

Data da execução: 2026-12-02

> Este documento registra um exercício de avaliação para um projeto de portfólio. Os resultados não qualificam o sistema para uso real em operações, resposta a incidentes ou tomada de decisão.

## Comando operacional

Os cenários foram executados com o caminho documentado no README:

```bash
docker compose run --rm app --text "..."
```

O modelo `qwen2.5:1.5b` foi baixado pelo serviço `ollama-model`, a aplicação iniciou e as quatro chamadas terminaram com código `0`. Todas as respostas foram JSON válidos e passaram pela validação Pydantic.

## Cenários observados

| Cenário | Resultado observado | Critério semântico |
| --- | --- | --- |
| Relato completo | Extraídos serviço, local, horários e status. | Falhou parcialmente: `09:10` e `09:15` foram normalizados para uma data `2023-04-01`, que não estava no relato. |
| Informações ausentes | Campos desconhecidos permaneceram `null`. | Falhou parcialmente: o sintoma de lentidão não foi colocado em `symptoms`. |
| Texto ambíguo | A referência “depois da mudança de ontem” foi preservada sem data exata. | Falhou parcialmente: não foi registrada a ambiguidade em `extraction_notes`. |
| Sem incidente identificável | Retorno JSON válido, sem horário, local, serviço ou status. | Falhou: o modelo classificou a reunião como incidente e criou resumo/descrição de incidente. |

Conclusão: a integração operacional está comprovada, mas o critério de não-inferência não foi aprovado. O modelo pequeno produz respostas estruturadas, porém ainda exige revisão humana e avaliação adicional. As falhas observadas ficam registradas como backlog da próxima versão; não são consideradas parte de uma capacidade entregue para uso real.

## Backlog da próxima versão

1. Adicionar validações semânticas que rejeitem ou neutralizem datas, entidades e classificações sem evidência no texto.
2. Melhorar o prompt e comparar modelos locais com foco em preservação de ausências e ambiguidades.
3. Criar uma suíte de avaliação semântica repetível para os quatro cenários, com critérios objetivos de aprovação.
4. Reexecutar a validação da alternativa OpenAI usando uma credencial válida.
5. Reavaliar segurança, privacidade, observabilidade e revisão humana antes de qualquer uso operacional.

## Testes unitários

Execução local:

```text
16 passed
Cobertura total: 82%
```

## Alternativa OpenAI

Foi tentada uma chamada real usando a variável `OPENAI_API_KEY` disponível no ambiente. A API respondeu `401 Unauthorized`. A chave não foi registrada nem exibida. Portanto, a alternativa OpenAI permanece implementada e documentada, mas não validada com sucesso neste ambiente.

## Limpeza do repositório

Arquivos `.DS_Store` não versionados foram removidos e o padrão `.DS_Store` foi adicionado ao `.gitignore`.
