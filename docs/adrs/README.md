# Architectural Decision Records

Este diretório armazena os ADRs (Architectural Decision Records) do projeto.
Cada decisão arquitetural relevante deve ser registrada aqui em arquivos individuais,
nomeados sequencialmente no formato `ADR-NNN-titulo-em-kebab-case.md`
(por exemplo `ADR-001-outbox-no-mysql.md`).

## Índice

Decisões da feature Sistema de Webhooks de Notificação de Pedidos:

| ADR | Decisão | Status |
| --- | --- | --- |
| [ADR-001](ADR-001-outbox-no-mysql.md) | Padrão outbox no MySQL para registrar eventos de webhook | Aceito |
| [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md) | Worker em processo separado lendo a outbox por polling de 2 segundos | Aceito |
| [ADR-003](ADR-003-retry-com-backoff-exponencial-e-dlq.md) | Retry com backoff exponencial e dead letter queue em tabela separada | Aceito |
| [ADR-004](ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md) | Assinatura HMAC-SHA256 com secret por endpoint e rotação com grace period | Aceito |
| [ADR-005](ADR-005-entrega-at-least-once-com-x-event-id.md) | Garantia de entrega at-least-once com deduplicação por X-Event-Id | Aceito |
| [ADR-006](ADR-006-reuso-dos-padroes-existentes-do-projeto.md) | Reuso dos padrões existentes do projeto no módulo de webhooks | Aceito |
| [ADR-007](ADR-007-payload-como-snapshot-na-insercao.md) | Payload do evento gravado como snapshot na inserção da outbox | Aceito |
| [ADR-008](ADR-008-worker-unico-com-ordering-por-order-id.md) | Worker único, com ordering garantida apenas por order_id | Aceito |
