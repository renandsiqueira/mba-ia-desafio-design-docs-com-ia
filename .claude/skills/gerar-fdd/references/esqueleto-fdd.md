# Esqueleto de FDD

Estrutura baseada no modelo de FDD do curso (`docs/exemplos/FDD/`), com as
seções extras exigidas no desafio. Use estes títulos, nesta ordem.

```markdown
# Feature Design Doc: [Nome da feature]

| Campo | Valor |
| --- | --- |
| Autor | [nome e papel] |
| Status | [Rascunho | Em revisão | Aprovado] |
| Data | [YYYY-MM-DD] |
| Documentos relacionados | [PRD, RFC e ADRs, com links] |

**Como ler este documento:** [explique as marcações: origem `[hh:mm] Nome`, caminhos de código e *(proposta do FDD)*.]

## 1. Contexto e motivação técnica
[Situação técnica atual, com caminhos de código, e por que a feature exige mudança. Linke o RFC em vez de repetir.]

## 2. Objetivos técnicos
[Bullets verificáveis, com números quando houver.]

## 3. Escopo e exclusões
Incluído:
- [...]

Excluído:
- [...]

## 4. Fluxos detalhados e diagramas
### 4.N [Nome do fluxo]
[Passo a passo numerado e, quando ajudar, um diagrama Mermaid. Indique onde o comportamento depende de um ponto em aberto.]

## 5. Contratos públicos
### 5.1 Endpoints HTTP
#### [MÉTODO] [caminho]
[Semântica, autenticação, request de exemplo, response de exemplo e tabela de status codes.]

### 5.2 [Contratos de saída, eventos, headers, assinaturas]

## 6. Modelo de dados e configuração
[Tabelas ou models novos, índices, variáveis de ambiente e scripts.]

## 7. Matriz de erros previstos
| Código | HTTP | Quando ocorre | Onde | Origem |
| --- | --- | --- | --- | --- |

## 8. Estratégias de resiliência
[Timeouts, retries, backoff, fallback, recuperação de falhas do processo.]

## 9. Observabilidade
### 9.1 Logs
### 9.2 Métricas
### 9.3 Tracing

## 10. Dependências e compatibilidade
| Componente | Versão | Uso |
| --- | --- | --- |

## 11. Integração com o sistema existente
### `[caminho/do/arquivo]`
[O que muda nesse arquivo e por quê.]

## 12. Critérios de aceite técnicos
[Checklist verificável por teste.]

## 13. Riscos e mitigação
| Risco | Impacto | Mitigação |
| --- | --- | --- |

## 14. Pontos em aberto
### [Tema]
- **Alternativa A:** [...] **Impacto:** [...]
- **Alternativa B:** [...] **Impacto:** [...]
```
