# ADR-003: Retry com backoff exponencial e dead letter queue em tabela separada

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos), Marcos (Product Manager), Sofia (Engenheira de Segurança)
- **Relacionados:** [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md), [ADR-005](ADR-005-entrega-at-least-once-com-x-event-id.md)

## Status

Aceito. Decidida na reunião técnica ([09:17] Larissa: "Decidido: 5 tentativas, backoff 1m/5m/30m/2h/12h").

## Contexto

O endpoint do cliente pode estar fora do ar quando o worker tenta entregar ([09:14] Larissa). Já houve cliente com duas horas de indisponibilidade por manutenção planejada ([09:16] Diego). A política precisa cobrir esse tipo de janela sem deixar eventos pendurados para sempre.

## Decisão

- Falhas de entrega são retentadas com backoff exponencial ([09:15] Diego).
- São 5 tentativas, nos intervalos de 1 minuto, 5 minutos, 30 minutos, 2 horas e 12 horas, somando quase 15 horas entre a primeira falha e a última tentativa ([09:17] Diego, [09:17] Larissa).
- O cliente que não responde em 10 segundos é tratado como falha e entra no retry ([09:42] Diego).
- Esgotadas as tentativas, o evento vai para uma tabela separada `webhook_dead_letter`, com payload, motivo da falha e timestamp ([09:18] Diego).
- O reprocessamento é manual, pelo endpoint `POST /admin/webhooks/dead-letter/:id/replay`, que recoloca o evento na outbox como pendente ([09:18] Diego).
- O replay exige role ADMIN, com o `requireRole` já existente, e registra em log quem o executou ([09:36] Sofia, [09:36] Larissa).

## Alternativas Consideradas

### Retry indefinido com backoff
- **Descrição:** continuar tentando para sempre, com intervalos crescentes.
- **Por que foi descartada:** o evento fica pendurado para sempre se o cliente sumir ([09:15] Diego).

### 3 tentativas
- **Descrição:** política mais agressiva, com menos tentativas ([09:16] Bruno).
- **Por que foi descartada:** cobriria só cerca de 30 minutos, menos do que indisponibilidades reais já vistas, como a de duas horas ([09:16] Diego).

### Marcar como falha na própria outbox
- **Descrição:** manter os eventos esgotados na `webhook_outbox` com status de falha, em vez de uma tabela separada ([09:17] Larissa).
- **Por que foi descartada:** a tabela separada deixa a leitura da outbox mais limpa e funciona como evidência para debug e reprocessamento ([09:18] Diego).

## Consequências

### Positivas
- Cobre indisponibilidades de até quase 15 horas sem intervenção, prazo considerado aceitável pelo produto ([09:17] Marcos).
- Nenhum evento se perde em silêncio: termina entregue ou registrado na DLQ com o motivo da falha ([09:18] Diego).
- O replay manual permite recuperar eventos depois que o cliente volta ao ar ([09:18] Diego).
- O replay fica auditável e restrito a administradores ([09:36] Sofia).

### Negativas
- Uma falha definitiva só é declarada perto de 15 horas depois da primeira falha ([09:17] Diego).
- Recuperar eventos da DLQ exige ação manual de um administrador ([09:18] Diego).
- O cliente não é avisado proativamente quando o webhook dele falha, porque o alerta por email ficou para uma fase futura ([09:37] Larissa).
- O retry afeta a ordem de entrega dos eventos de um mesmo pedido, como discutido no [ADR-008](ADR-008-worker-unico-com-ordering-por-order-id.md).

### Trade-off
Ganha-se tolerância a indisponibilidades longas e rastro completo das falhas; paga-se com detecção tardia de falha definitiva e com recuperação manual.

### Pontos em aberto
- A reunião não deixou explícito se a tentativa original conta entre as 5 tentativas. A progressão tem 5 intervalos depois da primeira falha, o que sugere 5 retentativas além do envio inicial. As alternativas estão no ponto em aberto [14.1 do FDD](../FDD.md#141-contagem-das-tentativas), para decisão na revisão.
- A reunião não definiu se um evento reprocessado pela DLQ mantém o mesmo `X-Event-Id` do envio original, o que afeta a deduplicação do [ADR-005](ADR-005-entrega-at-least-once-com-x-event-id.md). As alternativas estão no ponto em aberto [14.2 do FDD](../FDD.md#142-x-event-id-no-replay).

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Necessidade de tratar cliente offline | TRANSCRICAO | [09:14] Larissa |
| Backoff exponencial com teto e DLQ | TRANSCRICAO | [09:15] Diego |
| Retry indefinido descartado | TRANSCRICAO | [09:15] Diego |
| Proposta de 3 tentativas | TRANSCRICAO | [09:16] Bruno |
| 3 tentativas insuficientes; caso real de 2h de indisponibilidade | TRANSCRICAO | [09:16] Diego |
| Progressão 1m/5m/30m/2h/12h, quase 15 horas | TRANSCRICAO | [09:17] Diego |
| 15 horas aceitável para o produto | TRANSCRICAO | [09:17] Marcos |
| Decisão de 5 tentativas; pergunta sobre DLQ separada | TRANSCRICAO | [09:17] Larissa |
| Tabela webhook_dead_letter com payload, motivo e timestamp | TRANSCRICAO | [09:18] Diego |
| Replay manual via POST /admin/webhooks/dead-letter/:id/replay | TRANSCRICAO | [09:18] Diego |
| Replay exige ADMIN e registra quem executou | TRANSCRICAO | [09:36] Sofia |
| Reuso do requireRole | TRANSCRICAO | [09:36] Larissa |
| requireRole existente | CODIGO | src/middlewares/auth.middleware.ts |
| Email de alerta adiado | TRANSCRICAO | [09:37] Larissa |
| Timeout de 10 segundos conta como falha | TRANSCRICAO | [09:42] Diego |
