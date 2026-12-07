# Checklist dos ADRs

## Por ADR

- O nome do arquivo segue `ADR-NNN-titulo-em-kebab-case.md`.
- Tem as seções Status, Contexto, Decisão, Alternativas Consideradas e
  Consequências, com esses títulos.
- Tem pelo menos 1 alternativa real (discutida) ou plausível, marcada como
  "(não discutida na reunião)" quando for plausível.
- Cada alternativa diz por que foi descartada.
- Consequências têm lado positivo e negativo, e um trade-off explícito.
- Toda afirmação tem origem na transcrição ou no código, e aparece na tabela
  de rastreabilidade.
- Todo caminho de código citado existe no repositório, ou está marcado como
  "(a criar)" quando é um arquivo novo proposto na reunião.
- Nada contradiz a transcrição ou o código.
- Não descreve implementação em detalhe (contratos, payloads completos,
  algoritmos): isso fica no FDD.
- Sem travessões do tipo "—".

## Para o conjunto

- Entre 5 e 8 ADRs na pasta.
- Cobre as decisões principais pedidas pelo usuário ou pelo enunciado.
- Pelo menos 1 ADR referencia explicitamente arquivos, módulos ou classes
  do código existente.
- Decisões acopladas se referenciam por link relativo.
- Os pontos em aberto foram listados para o usuário no final.
