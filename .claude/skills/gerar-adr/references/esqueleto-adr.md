# Esqueleto de ADR (variante MADR em português)

Use exatamente estes títulos de seção. A seção "Rastreabilidade" não é
exigida pelo MADR, mas é o que permite montar o tracker sem reler a
transcrição.

```markdown
# ADR-NNN: [Título da decisão]

- **Data:** [YYYY-MM-DD]
- **Decisores:** [quem decidiu, com papel]
- **Relacionados:** [links para ADRs acoplados, ou "nenhum"]

## Status

[Aceito | Proposto | Substituído por ADR-NNN | Descontinuado]. [Uma frase dizendo onde a decisão foi fechada, ex: "Decidida na reunião técnica ([09:08] Larissa)."]

## Contexto

[O problema e as forças que tornaram a decisão necessária: requisitos, restrições do código atual, riscos. Cada fato com origem entre parênteses.]

## Decisão

[O que foi decidido, em frases afirmativas. Inclua os parâmetros fechados na reunião (valores, nomes, limites), sem detalhe de implementação.]

## Alternativas Consideradas

### [Alternativa 1]
- **Descrição:** [o que seria]
- **Por que foi descartada:** [motivo dito na reunião, com origem]

### [Alternativa 2]
- **Descrição:** [...]
- **Por que foi descartada:** [...]

## Consequências

### Positivas
- [benefício]

### Negativas
- [custo, limitação ou risco]

### Trade-off
[Uma ou duas frases dizendo o que se ganha e o que se paga.]

### Pontos em aberto
- [o que a reunião não definiu e precisa ser fechado no RFC ou no FDD; omita a subseção se não houver]

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| [afirmação resumida] | TRANSCRICAO | [hh:mm] Nome |
| [afirmação resumida] | CODIGO | src/caminho/arquivo.ts |
```
