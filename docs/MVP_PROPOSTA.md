# Proposta de MVP — Estruturação de relatos de incidente

## 1. Visão

Construir uma aplicação que receba um relato livre de incidente e produza um JSON estruturado, preservando apenas as informações presentes no texto de entrada.

O MVP deve ser pequeno, auditável e adequado para demonstrar integração com LLM, saída estruturada e validação de dados.

## 2. Objetivo

Transformar um relato em linguagem natural em um registro estruturado de incidente, deixando explícito quando uma informação não foi fornecida.

Exemplo de entrada:

> Desde 14h20, usuários do portal financeiro de São Paulo recebem erro 502 ao tentar consultar faturas. A equipe de suporte identificou o problema às 14h35.

Exemplo de saída esperada:

```json
{
  "incident": {
    "summary": "Usuários do portal financeiro recebem erro 502 ao consultar faturas.",
    "description": "Desde 14h20, usuários do portal financeiro de São Paulo recebem erro 502 ao tentar consultar faturas.",
    "occurred_at": "14:20",
    "detected_at": "14:35",
    "affected_service": "portal financeiro",
    "affected_location": "São Paulo",
    "symptoms": ["erro 502 ao consultar faturas"],
    "reported_by": null,
    "status": null
  },
  "extraction_notes": []
}
```

`null` significa que o relato não forneceu a informação. O modelo não deve preencher o campo por suposição.

## 3. Escopo do MVP

### Incluído

- Uma entrada textual por execução.
- Uma chamada a um LLM.
- Um prompt com instruções de extração fiel.
- Uma saída JSON conforme schema definido.
- Validação sintática e estrutural da resposta.
- Mensagem clara para respostas inválidas ou incompletas.
- Exemplos de uso, casos-limite e limitações documentadas.

### Fora do escopo

- Diagnóstico ou identificação de causa raiz.
- Cálculo ou classificação de severidade, prioridade ou impacto.
- Recomendações de ação ou remediação.
- RAG, busca em documentos ou consulta a sistemas externos.
- Agentes, ferramentas, memória ou múltiplas etapas autônomas.
- Persistência, autenticação, dashboard ou workflow de incidentes.
- Correção automática de fatos não presentes no relato.

## 4. Contrato de dados proposto

```json
{
  "incident": {
    "summary": "string | null",
    "description": "string | null",
    "occurred_at": "string | null",
    "detected_at": "string | null",
    "affected_service": "string | null",
    "affected_location": "string | null",
    "symptoms": ["string"],
    "reported_by": "string | null",
    "status": "string | null"
  },
  "extraction_notes": ["string"]
}
```

### Regras do contrato

1. Os campos desconhecidos devem ser `null`; não usar strings como `"não informado"` para representar ausência.
2. `symptoms` deve ser uma lista vazia quando nenhum sintoma for descrito.
3. `description` deve preservar o relato factual relevante, sem acrescentar explicações.
4. `summary` pode condensar o texto, mas não pode introduzir entidades, horários, causas ou impactos ausentes.
5. `extraction_notes` deve registrar ambiguidades observáveis no texto, sem resolvê-las por inferência.
6. O modelo não deve gerar diagnóstico, severidade, recomendação ou causa raiz.
7. Datas e horários devem ser mantidos como aparecem no relato no MVP; normalização temporal fica fora do escopo.

## 5. Exemplos essenciais

### Informação completa o suficiente

Entrada:

> Às 09:10, a API de pagamentos ficou indisponível para clientes do Brasil. O time de operações detectou a falha às 09:15. O serviço foi normalizado às 09:42.

Comportamento esperado: extrair horários, serviço, público afetado e status descrito. Não inferir a causa nem a severidade.

### Informação ausente

Entrada:

> Alguns clientes relataram lentidão no aplicativo.

Comportamento esperado: preencher apenas a descrição e o sintoma. Horário, serviço específico, local, responsável e status devem permanecer como `null`.

### Ambiguidade

Entrada:

> O problema começou depois da mudança de ontem e afetou parte dos usuários.

Comportamento esperado: preservar “depois da mudança de ontem” como texto, sem converter para uma data exata; registrar a ambiguidade em `extraction_notes` se necessário.

### Texto sem incidente identificável

Entrada:

> A equipe fará uma reunião amanhã para revisar os alertas.

Comportamento esperado: não inventar um incidente. Retornar campos sem evidência como `null` ou vazios e registrar que não foi identificado um relato factual de incidente.

## 6. Plano de implementação

### Fase 1 — Contrato e exemplos

- Definir o schema formal.
- Criar exemplos positivos, incompletos, ambíguos e negativos.
- Definir regras para ausência de informação e não-inferência.
- Criar uma matriz de casos esperados.

### Fase 2 — Integração com LLM

- Implementar uma função que receba o texto e execute uma única chamada.
- Centralizar o prompt e a versão do schema.
- Configurar o modelo por variável de ambiente.
- Não registrar chaves ou conteúdo sensível em logs.

### Fase 3 — Validação

- Validar JSON parseável.
- Validar conformidade com o schema.
- Rejeitar campos desconhecidos ou tipos incorretos.
- Executar testes de conteúdo contra os exemplos definidos.
- Verificar especificamente que fatos ausentes continuam ausentes.

### Fase 4 — Documentação

- Documentar instalação e configuração.
- Documentar entrada, saída e exemplos.
- Explicar limites do MVP e riscos de uso.
- Registrar que a validação estrutural não garante, sozinha, correção semântica.

## 7. Critérios de aceite

O MVP será considerado concluído quando:

- uma entrada textual produzir uma saída JSON válida;
- a saída atender integralmente ao schema;
- informações não fornecidas permanecerem como `null` ou lista vazia;
- nenhum teste de conteúdo demonstrar fatos inventados nos casos definidos;
- o sistema não produzir diagnóstico, severidade ou recomendação;
- respostas inválidas forem identificadas de forma explícita;
- outra pessoa conseguir executar o projeto seguindo a documentação;
- as limitações estiverem documentadas junto dos exemplos.

## 8. Riscos e limites conhecidos

- Um JSON válido pode conter uma extração semanticamente incorreta.
- Horários relativos, pronomes e referências ambíguas podem exigir revisão humana.
- O LLM pode resumir demais ou incluir uma inferência; os testes devem observar esses comportamentos.
- O MVP não deve ser usado como fonte única para decisões de resposta a incidentes.
- Dados reais de incidentes podem conter informação sensível; os exemplos iniciais devem ser fictícios ou anonimizados.

## 9. Resultado de portfólio

O projeto demonstrará, de forma isolada e reproduzível:

- definição de escopo e limites de IA;
- desenho de contrato JSON;
- prompting orientado a schema;
- validação estrutural e semântica baseada em exemplos;
- tratamento explícito de incerteza e ausência de dados;
- documentação de uso, riscos e limitações.

