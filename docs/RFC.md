# RFC: Sistema de Webhooks de Notificação de Pedidos

| Campo | Valor |
| --- | --- |
| Autor | Larissa (Tech Lead) |
| Status | Em revisão |
| Data | 2026-12-07 |
| Revisores | Marcos (Product Manager), Bruno (Engenheiro Pleno, Pedidos), Diego (Engenheiro Sênior, Plataforma), Sofia (Engenheira de Segurança) |
| Documentos relacionados | [PRD](PRD.md), [ADRs](adrs/README.md), [FDD](FDD.md) |

## Resumo executivo (TL;DR)

Clientes B2B do Order Management System (OMS) descobrem mudanças de status dos seus pedidos fazendo polling no `GET /orders`, o que é lento e caro para eles. Propomos webhooks de saída: a mudança de status grava um evento numa outbox no próprio MySQL, na mesma transação, e um worker em processo separado entrega esse evento ao endpoint do cliente em menos de 10 segundos, assinado com HMAC-SHA256. Falhas são retentadas por quase 15 horas e depois vão para uma DLQ com reprocessamento manual. A entrega é at-least-once e tudo reaproveita os padrões atuais do projeto, sem infraestrutura nova. Pedimos aos revisores que validem a proposta e ajudem a fechar as questões em aberto antes do início da implementação.

## Contexto e problema

Três clientes B2B (Atlas Comercial, MaxDistribuição e Nova Cargo) pediram formalmente para ser notificados quando o status dos seus pedidos muda; hoje eles consultam o `GET /orders` periodicamente, e a Atlas sinalizou que pode migrar para um concorrente se a feature não sair até o fim do trimestre ([09:00] Marcos). Para eles, "tempo real" é qualquer coisa abaixo de 10 segundos ([09:02] Marcos). O fluxo é só de saída: a plataforma notifica, o cliente não envia eventos ([09:02] Marcos). O problema de negócio completo está no [PRD](PRD.md).

O OMS não tem hoje nenhum mecanismo de eventos, filas ou notificação externa: o `package.json` não traz broker e o `docker-compose.yml` sobe apenas o MySQL. O status de um pedido muda em `OrderService.changeStatus` (`src/modules/orders/order.service.ts`), numa transação Prisma que valida a transição pela máquina de estados de `src/modules/orders/order.status.ts`, debita ou repõe estoque, atualiza o pedido e grava o histórico. Essa é a restrição central da proposta: colocar uma chamada HTTP ao cliente dentro dessa transação travaria a mudança de status de outros pedidos quando um cliente estiver lento, e não há como desfazer uma mudança de status porque o cliente está fora do ar ([09:04] Bruno).

## Proposta técnica

### Visão geral

1. **Registro do evento.** `changeStatus` chama uma função `publishWebhookEvent` que recebe o client da transação atual e grava o evento numa tabela de outbox, só quando algum webhook ativo do cliente quer aquele status. O payload é gravado pronto, como retrato do pedido naquele momento. Se a gravação falhar, a mudança de status inteira é desfeita ([ADR-001](adrs/ADR-001-outbox-no-mysql.md), [ADR-007](adrs/ADR-007-payload-como-snapshot-na-insercao.md)).
2. **Entrega.** Um worker em processo próprio (`src/worker.ts`, a criar) lê a outbox a cada 2 segundos e envia o evento por HTTPS, com timeout de 10 segundos, assinatura HMAC-SHA256 e um identificador único de evento ([ADR-002](adrs/ADR-002-worker-em-processo-separado-com-polling.md), [ADR-004](adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md), [ADR-005](adrs/ADR-005-entrega-at-least-once-com-x-event-id.md)).
3. **Falhas.** Entregas que falham são retentadas com backoff exponencial; esgotadas as tentativas, o evento vai para uma DLQ, de onde um administrador pode reprocessá-lo, com auditoria ([ADR-003](adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md)).
4. **Configuração e consulta.** Um módulo novo, `src/modules/webhooks` (a criar), expõe na API o cadastro de webhooks por cliente (URL https, filtro de status, secret gerada pela plataforma e rotacionável), o histórico de entregas e o replay da DLQ ([ADR-006](adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md)).

### Fluxo

```mermaid
flowchart LR
    A["PATCH /api/v1/orders/:id/status"] --> B["OrderService.changeStatus"]
    B -->|mesma transação| C[("pedido, histórico e outbox")]
    W["Worker (processo separado)"] -->|polling a cada 2s| C
    W -->|HTTPS assinado| D["Endpoint do cliente"]
    W -->|tentativas esgotadas| E[("DLQ")]
    F["Administrador"] -->|replay| E
    E -->|volta como pendente| C
```

O resumo de cada decisão, com o link para o ADR correspondente, está em [Decisões relacionadas](#decisões-relacionadas).

### Fora desta proposta

- Aviso por email ao cliente quando o webhook falha repetidamente: adiado para uma próxima fase ([09:37] Larissa).
- Dashboard visual para o cliente: projeto separado do time de frontend ([09:40] Larissa).
- Webhooks de entrada, do cliente para a plataforma ([09:02] Marcos).

## Alternativas consideradas

### Disparo síncrono dentro de changeStatus
- **O que era:** chamar o endpoint do cliente na própria transação de mudança de status.
- **Trade-off que levou ao descarte:** seria a solução mais simples, sem tabela nem processo novos, mas acopla a mudança de status à latência e à disponibilidade de sistemas externos; um cliente lento trava outros pedidos e um cliente fora do ar não justifica rollback ([09:04] Bruno, [09:06] Diego).

### Fila dedicada, como Redis Streams
- **O que era:** publicar o evento num broker externo em vez de uma tabela no MySQL.
- **Trade-off que levou ao descarte:** daria uma ferramenta própria para mensageria, mas exigiria subir infraestrutura nova para um time pequeno, o que foi considerado overengineering ([09:07] Larissa, [09:07] Diego).

### Trigger de banco para acordar o worker
- **O que era:** reagir a cada evento novo via trigger, em vez de polling ([09:09] Bruno).
- **Trade-off que levou ao descarte:** seria mais reativo, mas o MySQL não tem um mecanismo como o LISTEN/NOTIFY do Postgres; a trigger só executa SQL e avisar o worker exigiria improvisos. O polling de 2 segundos já atende a meta de 10 segundos ([09:09] Diego).

### Worker dentro do processo da API
- **O que era:** rodar o processamento no mesmo processo de `src/server.ts`.
- **Trade-off que levou ao descarte:** teria um processo a menos para operar, mas qualquer reinício da API derrubaria a entrega de webhooks ([09:11] Diego).

### Secret global da plataforma
- **O que era:** uma única secret para assinar os webhooks de todos os clientes.
- **Trade-off que levou ao descarte:** simplificaria a gestão de secrets, mas o vazamento de uma secret comprometeria todos os clientes ([09:21] Sofia).

### Garantia exactly-once
- **O que era:** garantir que cada evento seja entregue e processado uma única vez.
- **Trade-off que levou ao descarte:** pouparia o cliente de deduplicar, mas exigiria coordenação entre os dois lados e ficaria muito mais complexo; at-least-once com identificador de evento é o padrão adotado por Stripe e GitHub ([09:25] Diego).

## Questões em aberto

### Levantadas na reunião

1. **Rate limiting de envio por cliente.** Um cliente com dezenas de pedidos mudando de status por minuto receberia dezenas de chamadas; a decisão foi observar e decidir depois, se virar problema ([09:38] Diego, [09:39] Larissa). Falta definir o que vamos observar para tomar essa decisão.
2. **Escala para mais de um worker.** A ordem de entrega só vale com um worker único; para escalar será preciso particionar por pedido ou usar lock pessimista, o que ficou para o futuro ([09:13] Diego, [09:13] Larissa).
3. **Autorização do cadastro de webhooks.** Nesta fase, qualquer usuário autenticado gerencia webhooks, com endurecimento previsto para depois ([09:37] Sofia). Como o modelo de dados não liga usuário a cliente (`prisma/schema.prisma`), hoje qualquer operador pode mexer nos webhooks de qualquer cliente.
4. **Aviso proativo ao cliente sobre falhas.** O email foi adiado até medir o impacto da feature ([09:37] Larissa); falta definir qual medida orienta essa decisão.
5. **Arquivamento da outbox.** Eventos entregues seriam arquivados após cerca de 30 dias, mas isso ficou fora do escopo desta feature ([09:08] Diego), e a tabela cresce no banco transacional até lá.

### Identificadas na análise dos ADRs

Estes pontos não foram discutidos na reunião; surgiram ao registrar as decisões. O FDD os detalha com alternativas e impacto na [seção 14](FDD.md#14-pontos-em-aberto), sem decidi-los; a decisão fica para esta revisão.

6. Se o envio original conta entre as 5 tentativas de retry ([ADR-003](adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md)).
7. Se o replay da DLQ mantém o `X-Event-Id` original, o que preserva a deduplicação no cliente ([ADR-005](adrs/ADR-005-entrega-at-least-once-com-x-event-id.md)).
8. Como a plataforma assina durante as 24 horas de convivência de duas secrets ([ADR-004](adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md)).
9. O que acontece com um payload acima de 64KB, já que ele é montado dentro da transação de `changeStatus` e recusá-lo desfaria a mudança de status ([ADR-007](adrs/ADR-007-payload-como-snapshot-na-insercao.md)).
10. Se eventos de um pedido devem esperar um evento anterior que está em retry, já que o retry pode inverter a ordem de entrega ([ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md)).

## Impacto e riscos

### Impacto no sistema existente

- **Fluxo de pedidos:** `changeStatus` em `src/modules/orders/order.service.ts` passa a gravar o evento dentro da transação; uma falha nessa gravação desfaz a mudança de status. A criação do pedido, em `OrderService.create`, não passa por `changeStatus`, então o status inicial PENDING não gera webhook.
- **Operação:** um processo novo, o worker, com script próprio no `package.json` e instância própria de `PrismaClient`, que precisa ser executado e monitorado separado da API.
- **Banco:** tabelas novas no MySQL, definidas em `prisma/schema.prisma`, para configuração, outbox, DLQ e histórico de entregas.
- **API:** rotas novas sob `/api/v1`, registradas em `src/routes/index.ts` e montadas em `src/app.ts`.
- **Clientes:** precisam validar a assinatura e deduplicar pelo `X-Event-Id`; o produto documenta isso no portal de desenvolvedor ([09:26] Marcos).
- **Prazo:** estimativa de três sprints, incluindo pelo menos dois dias úteis de revisão de segurança antes do deploy ([09:46] Larissa, [09:46] Sofia).

### Riscos

| Risco | Mitigação proposta |
| --- | --- |
| Vazamento da secret de um cliente, como já aconteceu antes ([09:22] Diego) | Secret por endpoint, rotação com 24h de convivência, inclusão do campo de secret na redaction do logger (`src/shared/logger/index.ts`) e revisão de segurança ([ADR-004](adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md)) |
| Endpoint do cliente fora do ar por horas ([09:16] Diego) | Retry por quase 15 horas, DLQ e replay manual ([ADR-003](adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md)) |
| Cliente processa o mesmo evento duas vezes | `X-Event-Id` em toda entrega e documentação destacada ([ADR-005](adrs/ADR-005-entrega-at-least-once-com-x-event-id.md)) |
| Outbox cresce e deixa o worker lento ([09:07] Bruno) | Índices, leitura em lotes pequenos e filtro de status na gravação; arquivamento em aberto (questão 5) ([ADR-001](adrs/ADR-001-outbox-no-mysql.md)) |
| Ordem de entrega quebrada por retry ou por escala | Worker único nesta fase; questões 2 e 10 ([ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md)) |
| Operador altera webhooks de outro cliente | Endurecer a autorização numa próxima fase (questão 3) |

## Decisões relacionadas

| ADR | Decisão |
| --- | --- |
| [ADR-001](adrs/ADR-001-outbox-no-mysql.md) | Outbox no MySQL, gravada na mesma transação da mudança de status |
| [ADR-002](adrs/ADR-002-worker-em-processo-separado-com-polling.md) | Worker em processo separado, com polling de 2 segundos |
| [ADR-003](adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md) | 5 tentativas com backoff de 1m, 5m, 30m, 2h e 12h, depois DLQ |
| [ADR-004](adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md) | HMAC-SHA256 com secret por endpoint e rotação com 24h de convivência |
| [ADR-005](adrs/ADR-005-entrega-at-least-once-com-x-event-id.md) | Entrega at-least-once, com deduplicação pelo cliente via `X-Event-Id` |
| [ADR-006](adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md) | Reuso dos padrões do projeto (módulos, AppError, Pino, Zod, requireRole) |
| [ADR-007](adrs/ADR-007-payload-como-snapshot-na-insercao.md) | Payload gravado como snapshot no momento da mudança de status |
| [ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md) | Worker único, com ordem garantida só por pedido |
