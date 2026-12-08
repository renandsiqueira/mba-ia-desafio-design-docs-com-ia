# Feature Design Doc: Sistema de Webhooks de Notificação de Pedidos

| Campo | Valor |
| --- | --- |
| Autor | Larissa (Tech Lead) |
| Status | Em revisão |
| Data | 2026-12-07 |
| Documentos relacionados | [PRD](PRD.md), [RFC](RFC.md), [ADRs](adrs/README.md) |

**Como ler este documento:** cada detalhe tem uma de três origens. Falas da reunião aparecem como `[hh:mm] Nome`. Padrões herdados do código citam o arquivo de onde vêm. Detalhes que não têm origem nem na reunião nem no código estão marcados com *(proposta do FDD)* e precisam ser validados na revisão. Pontos que a reunião deixou sem decisão não foram decididos aqui: estão na [seção 14](#14-pontos-em-aberto), e os fluxos indicam onde dependem deles.

## 1. Contexto e motivação técnica

O OMS muda o status de um pedido em `OrderService.changeStatus` (`src/modules/orders/order.service.ts`), dentro de uma transação Prisma que valida a transição pela máquina de estados (`src/modules/orders/order.status.ts`), debita ou repõe estoque, atualiza `orders` e grava `order_status_history`. A aplicação não tem filas, eventos nem chamadas HTTP de saída: o `package.json` não traz broker nem cliente HTTP, e o `docker-compose.yml` sobe apenas o MySQL.

A feature precisa notificar clientes B2B em menos de 10 segundos a cada mudança de status ([09:02] Marcos) sem colocar I/O externo dentro daquela transação ([09:04] Bruno). A proposta de arquitetura está no [RFC](RFC.md), e cada decisão tem seu ADR. Este documento detalha como implementar: um módulo novo, `src/modules/webhooks` (a criar), uma outbox gravada na transação de `changeStatus` ([ADR-001](adrs/ADR-001-outbox-no-mysql.md)) e um worker em processo separado, `src/worker.ts` (a criar), que entrega os eventos ([ADR-002](adrs/ADR-002-worker-em-processo-separado-com-polling.md)).

## 2. Objetivos técnicos

- Entregar o webhook em menos de 10 segundos após o commit da mudança de status, em condições normais ([09:02] Marcos), com polling de 2 segundos ([09:09] Diego).
- Garantir atomicidade entre mudança de status e registro do evento: se um commita, o outro existe ([09:06] Diego, [09:40] Bruno).
- Não perder eventos em silêncio: todo evento termina entregue ou registrado na DLQ ([09:18] Diego).
- Assinar toda entrega com HMAC-SHA256, com secret por endpoint ([09:20] Sofia, [09:21] Sofia).
- Isolar a API de clientes lentos ou fora do ar: nenhuma chamada HTTP de saída no processo da API ([09:11] Diego).
- Não introduzir dependências novas no `package.json` ([09:29] Bruno, [ADR-006](adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md)).

## 3. Escopo e exclusões

Incluído:

- CRUD de configuração de webhooks por customer, com filtro de status ([09:31] Marcos, [09:33] Bruno).
- Rotação de secret com 24 horas de convivência ([09:21] Sofia).
- Histórico de entregas por webhook ([09:34] Marcos).
- Publicação do evento na outbox dentro de `changeStatus` ([09:40] Bruno).
- Worker com polling, assinatura, retry com backoff, DLQ e replay manual por ADMIN ([09:09] Diego, [09:20] Sofia, [09:17] Diego, [09:18] Diego, [09:36] Sofia).
- Migração do banco, logs estruturados e testes automatizados.

Excluído:

- Email de alerta ao cliente quando o webhook falha: próxima fase ([09:37] Larissa).
- Dashboard visual: projeto separado do frontend ([09:40] Larissa).
- Rate limiting de envio: observar e decidir depois ([09:39] Larissa).
- Múltiplos workers e ordering global ([09:13] Diego, [ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md)).
- Arquivamento de eventos entregues ([09:08] Diego).
- Webhooks de entrada ([09:02] Marcos).
- Evento para o status inicial PENDING: a criação do pedido acontece em `OrderService.create`, fora de `changeStatus`, e não gera webhook (`src/modules/orders/order.service.ts`).
- Endurecimento da autorização do CRUD: nesta fase vale qualquer role autenticada ([09:37] Sofia).
- Prometheus e OpenTelemetry: ficam como evolução, por não haver dependências novas nesta fase (ver [seção 9](#9-observabilidade)).

## 4. Fluxos detalhados e diagramas

### 4.1 Cadastro de webhook

1. `POST /api/v1/webhooks` passa por `authenticate` e pelo `validate` com o schema de criação.
2. O service confirma que o customer existe; se não existir, lança `NotFoundError('Customer')`, como `OrderService.create` já faz.
3. O service aplica o schema Zod `webhookUrlSchema` (`webhook.schemas.ts`, a criar: URL válida e esquema `https`, [09:23] Sofia) com `safeParse` e, se falhar, lança `WEBHOOK_INVALID_URL`. A regra continua no schema Zod, como decidido na reunião, mas é aplicada no service porque o `validate` middleware converteria a falha em `VALIDATION_ERROR` ([ADR-006](adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md)) *(proposta do FDD para o ponto de aplicação)*.
4. O service gera a secret com `crypto.randomBytes(32).toString('hex')` *(proposta do FDD)* e grava o endpoint ativo.
5. A resposta 201 devolve a configuração com a secret, que só volta a ser exibida numa rotação *(proposta do FDD)* ([09:31] Marcos).

### 4.2 Criação do evento na outbox

```mermaid
sequenceDiagram
    participant API as OrderController
    participant S as OrderService.changeStatus
    participant P as publishWebhookEvent
    participant DB as MySQL (transação)
    API->>S: changeStatus(id, toStatus)
    S->>DB: valida transição, estoque, update orders, insert order_status_history
    S->>P: publishWebhookEvent(tx, order, from, to)
    P->>DB: busca endpoints ativos do customer
    P->>P: filtra quem quer o status "to" e renderiza o payload
    P->>DB: insert webhook_outbox (um por endpoint, status PENDING)
    S->>DB: commit (ou rollback de tudo)
```

1. Em `changeStatus`, depois de `tx.orderStatusHistory.create(...)` e antes da releitura do pedido, chamar `publishWebhookEvent(tx, order, from, to)` com o client da transação ([09:41] Bruno).
2. A função busca os endpoints ativos do `order.customerId` e filtra, em memória, os que têm `to` na lista de status *(proposta do FDD: filtrar em memória, já que cada customer tem poucos endpoints)* ([09:34] Bruno).
3. Se nenhum endpoint quer aquele status, a função retorna sem gravar nada ([09:34] Bruno).
4. Para cada endpoint interessado, renderiza o payload da [seção 5.2](#52-requisição-enviada-ao-cliente) como snapshot do pedido naquele momento ([09:52] Larissa) e gera um `eventId` UUID ([09:25] Diego). Cada linha da outbox tem seu próprio `eventId` *(proposta do FDD)*.
5. Se o payload passar de 64KB ([09:24] Larissa), o comportamento depende do [ponto em aberto 14.4](#144-payload-acima-de-64kb).
6. Insere a linha em `webhook_outbox` com status `PENDING`, `attempts = 0` e `nextAttemptAt = agora`.
7. Qualquer erro nessa função propaga e desfaz a transação inteira, inclusive a mudança de status ([09:40] Bruno). Uma transição recusada antes desse ponto (`InvalidStatusTransitionError`, `ConflictError` ou `InsufficientStockError`) também desfaz tudo, sem evento.

### 4.3 Processamento pelo worker

```mermaid
sequenceDiagram
    participant W as Worker (a criar)
    participant DB as MySQL
    participant C as Endpoint do cliente
    loop a cada 2 segundos
        W->>DB: busca lote de eventos PENDING ou FAILED com nextAttemptAt vencido
        W->>DB: marca o lote como PROCESSING
        W->>C: POST assinado (timeout 10s)
        alt resposta 2xx
            W->>DB: status DELIVERED e registro em webhook_deliveries
        else falha
            W->>DB: registro em webhook_deliveries e agenda retry ou move para DLQ
        end
    end
```

1. A cada `WEBHOOK_WORKER_POLL_INTERVAL_MS` (2000, [09:09] Diego) o worker busca até `WEBHOOK_WORKER_BATCH_SIZE` eventos ([09:08] Diego: "batch pequeno"; valor padrão 10 *(proposta do FDD)*) com status `PENDING` ou `FAILED` e `nextAttemptAt <= agora`, em ordem de `createdAt` ([09:12] Diego). A regra de seleção pode mudar conforme o [ponto em aberto 14.5](#145-retry-e-ordem-de-entrega).
2. Marca os eventos do lote como `PROCESSING`. Com um único worker não há disputa por linha ([ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md)).
3. Para cada evento, carrega o endpoint. Se ele não tiver secret válida, registra falha `WEBHOOK_SECRET_REQUIRED` sem enviar *(proposta do FDD para o uso do código citado em [09:28] Bruno)*.
4. Envia `POST` para a URL com o corpo gravado na outbox e os headers da [seção 5.2](#52-requisição-enviada-ao-cliente), usando o `fetch` nativo do Node 20 com `AbortSignal.timeout(10000)` ([09:42] Diego).
5. Resposta 2xx é sucesso *(proposta do FDD)*: status `DELIVERED`, linha em `webhook_deliveries` com `success = true`.
6. Timeout, erro de rede ou resposta fora de 2xx é falha: linha em `webhook_deliveries` com o código da [seção 7](#7-matriz-de-erros-previstos) e o fluxo 4.4.

### 4.4 Retry com backoff

1. Incrementa `attempts`.
2. Se ainda há retentativas, status `FAILED` e `nextAttemptAt = agora + intervalo`, com a progressão 1 minuto, 5 minutos, 30 minutos, 2 horas e 12 horas ([09:17] Diego).
3. O número de envios até a DLQ depende do [ponto em aberto 14.1](#141-contagem-das-tentativas).
4. Esgotadas as tentativas, segue o fluxo 4.5.

```mermaid
stateDiagram-v2
    [*] --> PENDING: publishWebhookEvent
    PENDING --> PROCESSING: worker seleciona
    FAILED --> PROCESSING: nextAttemptAt vencido
    PROCESSING --> DELIVERED: resposta 2xx
    PROCESSING --> FAILED: falha com retentativa restante
    PROCESSING --> DLQ: tentativas esgotadas
    DELIVERED --> [*]
    DLQ --> PENDING: replay por ADMIN
```

### 4.5 Envio para a DLQ

1. Numa transação, o worker insere em `webhook_dead_letter` o payload, o motivo da falha, o código de erro, o número de tentativas e o timestamp ([09:18] Diego), e remove a linha da outbox, para manter a leitura da outbox limpa ([09:18] Diego) *(proposta do FDD: remover em vez de manter com status final)*.
2. Registra o log `webhook_event_dead_lettered` ([seção 9.1](#91-logs)).

### 4.6 Replay da DLQ

1. `POST /api/v1/admin/webhooks/dead-letter/:id/replay` passa por `authenticate` e `requireRole('ADMIN')` ([09:36] Larissa).
2. Se o item não existe, `WEBHOOK_NOT_FOUND`, como define o PRD (FR-008); se já foi reprocessado, `WEBHOOK_DEAD_LETTER_ALREADY_REPLAYED` *(proposta do FDD)*.
3. Numa transação, insere uma linha nova na outbox com o payload guardado, status `PENDING` e `attempts = 0` ([09:18] Diego). O `eventId` dessa linha depende do [ponto em aberto 14.2](#142-x-event-id-no-replay).
4. Marca o item da DLQ com `replayedAt` e `replayedById` e o mantém como histórico *(proposta do FDD)*.
5. Registra o log de auditoria `webhook_dead_letter_replayed` com o id do usuário ([09:36] Sofia).

### 4.7 Rotação de secret

1. `POST /api/v1/webhooks/:id/secret/rotate` *(proposta do FDD para o caminho)* gera uma nova secret ([09:21] Sofia).
2. A secret anterior continua válida por 24 horas ([09:21] Sofia). Como as entregas usam a secret durante esse período depende do [ponto em aberto 14.3](#143-assinatura-durante-a-rotação).
3. Responde 200 com a nova secret.

## 5. Contratos públicos

Todas as rotas ficam sob `/api/v1` (`src/app.ts`) e exigem `Authorization: Bearer <token>` (`src/middlewares/auth.middleware.ts`). Os erros seguem o formato do `errorMiddleware` (`src/middlewares/error.middleware.ts`):

```json
{ "error": { "code": "WEBHOOK_NOT_FOUND", "message": "Webhook not found" } }
```

Respostas de erro comuns a todas as rotas, herdadas do código: 400 `VALIDATION_ERROR` (schema Zod), 401 `UNAUTHORIZED` (token ausente ou inválido).

### 5.1 Endpoints HTTP

#### POST /api/v1/webhooks

Cadastra um webhook para um customer ([09:31] Marcos). O `customerId` vai no body ([09:32] Larissa), como em `createOrderSchema` (`src/modules/orders/order.schemas.ts`).

Request:

```http
POST /api/v1/webhooks
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{
  "customerId": "6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b",
  "url": "https://integracao.atlascomercial.example/webhooks/pedidos",
  "statuses": ["SHIPPED", "DELIVERED"]
}
```

Validação no schema Zod: `customerId` UUID; `url` string obrigatória (ausente gera `VALIDATION_ERROR`); `statuses` com ao menos um valor *(proposta do FDD)* do enum `OrderStatus` (`prisma/schema.prisma`). O formato da URL e o esquema `https` são validados pelo `webhookUrlSchema`, aplicado no service, e geram `WEBHOOK_INVALID_URL` ([seção 4.1](#41-cadastro-de-webhook)).

Response 201:

```json
{
  "id": "0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d",
  "customerId": "6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b",
  "url": "https://integracao.atlascomercial.example/webhooks/pedidos",
  "statuses": ["SHIPPED", "DELIVERED"],
  "active": true,
  "secret": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
  "createdAt": "2026-12-07T13:00:00.000Z",
  "updatedAt": "2026-12-07T13:00:00.000Z"
}
```

| Status | Quando |
| --- | --- |
| 201 | Webhook criado |
| 400 | `VALIDATION_ERROR` no schema ou `WEBHOOK_INVALID_URL` |
| 401 | `UNAUTHORIZED` |
| 404 | `NOT_FOUND`: customer inexistente |

#### GET /api/v1/webhooks?customerId={id}&page=1&pageSize=20

Lista os webhooks de um customer ([09:33] Bruno), no formato paginado de `src/shared/http/response.ts`, com `pageSize` máximo de 100 como nas listagens atuais. A secret não é exibida *(proposta do FDD)*.

Request (sem body):

```http
GET /api/v1/webhooks?customerId=6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b&page=1&pageSize=20
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Response 200:

```json
{
  "data": [
    {
      "id": "0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d",
      "customerId": "6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b",
      "url": "https://integracao.atlascomercial.example/webhooks/pedidos",
      "statuses": ["SHIPPED", "DELIVERED"],
      "active": true,
      "createdAt": "2026-12-07T13:00:00.000Z",
      "updatedAt": "2026-12-07T13:00:00.000Z"
    }
  ],
  "pagination": { "page": 1, "pageSize": 20, "total": 1, "totalPages": 1 }
}
```

| Status | Quando |
| --- | --- |
| 200 | Lista, possivelmente vazia |
| 400 | `VALIDATION_ERROR`: `customerId` ausente ou inválido |
| 401 | `UNAUTHORIZED` |
| 404 | `NOT_FOUND`: customer inexistente |

#### PATCH /api/v1/webhooks/{id}

Altera URL, status filtrados ou estado ativo ([09:33] Bruno). Todos os campos são opcionais.

Request:

```http
PATCH /api/v1/webhooks/0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json

{ "statuses": ["PROCESSING", "SHIPPED", "DELIVERED"], "active": true }
```

Response 200: a configuração atualizada, no mesmo formato da listagem, sem a secret.

```json
{
  "id": "0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d",
  "customerId": "6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b",
  "url": "https://integracao.atlascomercial.example/webhooks/pedidos",
  "statuses": ["PROCESSING", "SHIPPED", "DELIVERED"],
  "active": true,
  "createdAt": "2026-12-07T13:00:00.000Z",
  "updatedAt": "2026-12-07T15:30:00.000Z"
}
```

| Status | Quando |
| --- | --- |
| 200 | Atualizado |
| 400 | `VALIDATION_ERROR` ou `WEBHOOK_INVALID_URL` |
| 401 | `UNAUTHORIZED` |
| 404 | `WEBHOOK_NOT_FOUND` |

#### DELETE /api/v1/webhooks/{id}

Remove o webhook ([09:33] Bruno). O que acontece com eventos pendentes e histórico depende do [ponto em aberto 14.6](#146-remoção-de-webhook-com-eventos-e-histórico).

Request (sem body):

```http
DELETE /api/v1/webhooks/0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Response 204, sem corpo.

| Status | Quando |
| --- | --- |
| 204 | Removido |
| 401 | `UNAUTHORIZED` |
| 404 | `WEBHOOK_NOT_FOUND` |

#### POST /api/v1/webhooks/{id}/secret/rotate

Gera uma nova secret ([09:21] Sofia). Caminho *(proposta do FDD)*.

Request (sem body):

```http
POST /api/v1/webhooks/0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d/secret/rotate
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Response 200:

```json
{
  "id": "0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d",
  "secret": "2c26b46b68ffc68ff99b453c1d30413413422d706483bfa0f98a5e886266e7ae",
  "previousSecretExpiresAt": "2026-12-08T13:00:00.000Z"
}
```

`previousSecretExpiresAt` só existe se o [ponto em aberto 14.3](#143-assinatura-durante-a-rotação) for decidido pela alternativa B.

| Status | Quando |
| --- | --- |
| 200 | Secret rotacionada |
| 401 | `UNAUTHORIZED` |
| 404 | `WEBHOOK_NOT_FOUND` |

#### GET /api/v1/webhooks/{id}/deliveries?page=1&pageSize=100

Histórico das últimas entregas, com resultado, payload, resposta e tempo de resposta ([09:34] Marcos), da mais recente para a mais antiga, paginado com `pageSize` máximo de 100.

Request (sem body):

```http
GET /api/v1/webhooks/0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d/deliveries?page=1&pageSize=100
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Response 200:

```json
{
  "data": [
    {
      "id": "7c1e2d3f-4a5b-4c6d-8e7f-9a0b1c2d3e4f",
      "eventId": "3a5f7c9e-1b2d-4e6f-8a0b-2c4d6e8f0a1b",
      "attempt": 1,
      "success": true,
      "requestPayload": {
        "event_id": "3a5f7c9e-1b2d-4e6f-8a0b-2c4d6e8f0a1b",
        "event_type": "order.status_changed",
        "timestamp": "2026-12-07T14:22:05.120Z",
        "order_id": "9d8c7b6a-5f4e-4d3c-2b1a-0f9e8d7c6b5a",
        "order_number": "ORD-000123",
        "from_status": "PROCESSING",
        "to_status": "SHIPPED",
        "customer_id": "6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b",
        "total_cents": 18990
      },
      "responseStatus": 200,
      "responseBody": "{\"received\":true}",
      "durationMs": 184,
      "errorCode": null,
      "createdAt": "2026-12-07T14:22:06.010Z"
    }
  ],
  "pagination": { "page": 1, "pageSize": 100, "total": 1, "totalPages": 1 }
}
```

| Status | Quando |
| --- | --- |
| 200 | Histórico, possivelmente vazio |
| 401 | `UNAUTHORIZED` |
| 404 | `WEBHOOK_NOT_FOUND` |

#### POST /api/v1/admin/webhooks/dead-letter/{id}/replay

Recoloca um evento da DLQ na outbox como pendente ([09:18] Diego). Exige role ADMIN ([09:36] Sofia). Status 200 *(proposta do FDD)*.

Request (sem body, token de usuário com role ADMIN):

```http
POST /api/v1/admin/webhooks/dead-letter/4e5f6a7b-8c9d-4e0f-a1b2-c3d4e5f6a7b8/replay
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

Response 200:

```json
{
  "deadLetterId": "4e5f6a7b-8c9d-4e0f-a1b2-c3d4e5f6a7b8",
  "outboxId": "5f6a7b8c-9d0e-4f1a-b2c3-d4e5f6a7b8c9",
  "eventId": "3a5f7c9e-1b2d-4e6f-8a0b-2c4d6e8f0a1b",
  "status": "PENDING",
  "replayedAt": "2026-12-08T09:10:00.000Z",
  "replayedById": "1a2b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"
}
```

| Status | Quando |
| --- | --- |
| 200 | Evento recolocado na outbox |
| 401 | `UNAUTHORIZED` |
| 403 | `FORBIDDEN`: usuário sem role ADMIN |
| 404 | `WEBHOOK_NOT_FOUND`: id inexistente na DLQ |
| 409 | `WEBHOOK_DEAD_LETTER_ALREADY_REPLAYED` |

### 5.2 Requisição enviada ao cliente

```http
POST https://integracao.atlascomercial.example/webhooks/pedidos
Content-Type: application/json
X-Event-Id: 3a5f7c9e-1b2d-4e6f-8a0b-2c4d6e8f0a1b
X-Signature: 5d41402abc4b2a76b9719d911017c592a1f0e3b8c6d5e4f3a2b1c0d9e8f7a6b5
X-Timestamp: 2026-12-07T14:22:05.300Z
X-Webhook-Id: 0b8e6a1c-2d3f-4a5b-8c9d-0e1f2a3b4c5d

{"event_id":"3a5f7c9e-1b2d-4e6f-8a0b-2c4d6e8f0a1b","event_type":"order.status_changed","timestamp":"2026-12-07T14:22:05.120Z","order_id":"9d8c7b6a-5f4e-4d3c-2b1a-0f9e8d7c6b5a","order_number":"ORD-000123","from_status":"PROCESSING","to_status":"SHIPPED","customer_id":"6f1d2c3a-8b7e-4c1d-9a2b-3c4d5e6f7a8b","total_cents":18990}
```

| Elemento | Semântica | Origem |
| --- | --- | --- |
| `X-Event-Id` | UUID do evento, gerado na entrada da outbox; chave de deduplicação do cliente | [09:25] Diego |
| `X-Signature` | HMAC-SHA256 do corpo bruto com a secret do endpoint, em hexadecimal *(proposta do FDD para a codificação)* | [09:20] Sofia |
| `X-Timestamp` | Momento do envio, em ISO 8601 *(proposta do FDD para o formato)* | [09:44] Diego |
| `X-Webhook-Id` | Id do cadastro que gerou o envio | [09:44] Sofia |
| Corpo | `event_id`, `event_type` (`order.status_changed`), `timestamp` ISO 8601 da mudança, `order_id`, `order_number`, `from_status`, `to_status`, `customer_id`, `total_cents`; sem itens | [09:43] Diego |
| Resposta esperada | Qualquer 2xx em até 10 segundos é sucesso *(proposta do FDD para "qualquer 2xx")* | [09:42] Diego |

O `order_number` segue o formato `ORD-000123` de `reserveOrderNumber` (`src/modules/orders/order.service.ts`), e `total_cents` vem de `Order.totalCents` (`prisma/schema.prisma`).

Assinatura no worker, só com `node:crypto`:

```ts
import { createHmac } from 'node:crypto';

export function signPayload(rawBody: string, secret: string): string {
  return createHmac('sha256', secret).update(rawBody).digest('hex');
}
```

O corpo é serializado uma única vez e o mesmo texto é assinado e enviado, para que o cliente verifique sobre os bytes recebidos.

## 6. Modelo de dados e configuração

### 6.1 Models no Prisma

Acréscimos em `prisma/schema.prisma`, seguindo o padrão do arquivo: ids UUID em `Char(36)`, campos camelCase e tabelas snake_case via `@@map`. Os nomes `webhook_outbox` ([09:06] Diego) e `webhook_dead_letter` ([09:18] Diego) vêm da reunião; os demais nomes, tamanhos de coluna e índices além de status e `created_at` são *(proposta do FDD)*.

```prisma
enum WebhookOutboxStatus {
  PENDING
  PROCESSING
  FAILED
  DELIVERED
}

model WebhookEndpoint {
  id                      String    @id @default(uuid()) @db.Char(36)
  customerId              String    @db.Char(36)
  url                     String    @db.VarChar(2048)
  secret                  String    @db.VarChar(128)
  previousSecret          String?   @db.VarChar(128)
  previousSecretExpiresAt DateTime?
  statuses                Json
  active                  Boolean   @default(true)
  createdAt               DateTime  @default(now())
  updatedAt               DateTime  @updatedAt

  customer Customer @relation(fields: [customerId], references: [id])

  @@index([customerId, active])
  @@map("webhook_endpoints")
}

model WebhookOutbox {
  id                String              @id @default(uuid()) @db.Char(36)
  eventId           String              @db.Char(36)
  webhookEndpointId String              @db.Char(36)
  orderId           String              @db.Char(36)
  eventType         String              @db.VarChar(64)
  payload           Json
  status            WebhookOutboxStatus @default(PENDING)
  attempts          Int                 @default(0)
  nextAttemptAt     DateTime            @default(now())
  lastError         String?             @db.VarChar(500)
  createdAt         DateTime            @default(now())
  updatedAt         DateTime            @updatedAt

  @@index([status, nextAttemptAt])
  @@index([createdAt])
  @@index([orderId])
  @@map("webhook_outbox")
}

model WebhookDeadLetter {
  id                String    @id @default(uuid()) @db.Char(36)
  eventId           String    @db.Char(36)
  webhookEndpointId String    @db.Char(36)
  orderId           String    @db.Char(36)
  payload           Json
  failureCode       String    @db.VarChar(64)
  failureReason     String    @db.VarChar(500)
  attempts          Int
  failedAt          DateTime  @default(now())
  replayedAt        DateTime?
  replayedById      String?   @db.Char(36)

  @@index([failedAt])
  @@map("webhook_dead_letter")
}

model WebhookDelivery {
  id                String   @id @default(uuid()) @db.Char(36)
  webhookEndpointId String   @db.Char(36)
  eventId           String   @db.Char(36)
  attempt           Int
  success           Boolean
  requestPayload    Json
  responseStatus    Int?
  responseBody      String?  @db.Text
  durationMs        Int
  errorCode         String?  @db.VarChar(64)
  createdAt         DateTime @default(now())

  @@index([webhookEndpointId, createdAt])
  @@map("webhook_deliveries")
}
```

Notas de modelagem:

- `statuses` é `Json` com a lista de valores de `OrderStatus`, como `Customer.address` já usa `Json` no mesmo arquivo.
- Outbox, DLQ e deliveries guardam `orderId` sem chave estrangeira para `orders`. `OrderService.delete` permite apagar pedidos CANCELLED, que normalmente terão eventos; uma FK sem cascade faria o delete falhar com erro P2003, que o `errorMiddleware` não trata e devolveria 500 (`src/middlewares/error.middleware.ts`).
- As relações entre essas tabelas e `webhook_endpoints` (FK e comportamento no delete) dependem do [ponto em aberto 14.6](#146-remoção-de-webhook-com-eventos-e-histórico) e foram omitidas acima.
- `previousSecret` e `previousSecretExpiresAt` só são necessários na alternativa B do [ponto em aberto 14.3](#143-assinatura-durante-a-rotação).
- `Customer` ganha o campo de relação `webhookEndpoints WebhookEndpoint[]`.
- A migração é gerada com o script existente `npm run db:migrate` (`package.json`).

### 6.2 Variáveis de ambiente

Acrescentadas ao `envSchema` de `src/config/env.ts`, com `z.coerce.number()` e default, como `PORT`. Os nomes são *(proposta do FDD)*; os valores vêm da reunião.

| Variável | Default | Origem do valor |
| --- | --- | --- |
| `WEBHOOK_WORKER_POLL_INTERVAL_MS` | 2000 | [09:09] Diego |
| `WEBHOOK_WORKER_BATCH_SIZE` | 10 | *(proposta do FDD)*; "batch pequeno" em [09:08] Diego |
| `WEBHOOK_HTTP_TIMEOUT_MS` | 10000 | [09:42] Diego |
| `WEBHOOK_MAX_PAYLOAD_BYTES` | 65536 | [09:24] Larissa |

A progressão de backoff (1m, 5m, 30m, 2h, 12h) fica como constante no módulo, por ser regra de negócio decidida ([09:17] Larissa) *(proposta do FDD: constante e não variável de ambiente)*.

### 6.3 Scripts

No `package.json`, ao lado de `dev` e `start`:

| Script | Comando | Origem |
| --- | --- | --- |
| `worker` | `node --env-file=.env dist/worker.js` | nome em [09:11] Larissa; comando espelha `start` |
| `worker:dev` | `tsx watch --env-file=.env src/worker.ts` | *(proposta do FDD)*; espelha `dev`; `src/worker.ts` a criar |

O `tsconfig.build.json` já compila `src/**/*.ts`, então `src/worker.ts` (a criar) gera `dist/worker.js` sem mudança de configuração.

## 7. Matriz de erros previstos

Os erros de API estendem `AppError` (`src/shared/errors/app-error.ts`). Como `NotFoundError` sempre usa o código `NOT_FOUND`, os códigos `WEBHOOK_` precisam de classes próprias, no padrão de `InsufficientStockError` (`src/shared/errors/http-errors.ts`). Os erros internos não viram resposta HTTP: ficam em `webhook_deliveries.errorCode`, `webhook_dead_letter.failureCode` e nos logs.

| Código | HTTP | Quando ocorre | Onde | Origem |
| --- | --- | --- | --- | --- |
| `WEBHOOK_NOT_FOUND` | 404 | Webhook inexistente em PATCH, DELETE, rotação ou deliveries; id inexistente na DLQ no replay | API e API admin | [09:28] Bruno |
| `WEBHOOK_INVALID_URL` | 400 | URL malformada ou sem `https` no cadastro ou edição (URL ausente é `VALIDATION_ERROR` do schema) | API | [09:23] Sofia, [09:28] Bruno |
| `WEBHOOK_DEAD_LETTER_ALREADY_REPLAYED` | 409 | Replay repetido do mesmo item da DLQ | API admin | *(proposta do FDD)* |
| `WEBHOOK_SECRET_REQUIRED` | Interno | Endpoint sem secret válida no momento da assinatura | Worker | Código em [09:28] Bruno; uso *(proposta do FDD)* |
| `WEBHOOK_PAYLOAD_TOO_LARGE` | Interno | Payload acima de 64KB | `publishWebhookEvent` | Regra em [09:24] Larissa; nome *(proposta do FDD)*; tratamento no ponto 14.4 |
| `WEBHOOK_DELIVERY_TIMEOUT` | Interno | Cliente não respondeu em 10 segundos | Worker | Regra em [09:42] Diego; nome *(proposta do FDD)* |
| `WEBHOOK_DELIVERY_HTTP_ERROR` | Interno | Cliente respondeu fora de 2xx | Worker | *(proposta do FDD)* |
| `WEBHOOK_DELIVERY_NETWORK_ERROR` | Interno | Falha de DNS, conexão ou TLS | Worker | *(proposta do FDD)* |
| `WEBHOOK_RETRIES_EXHAUSTED` | Interno | Tentativas esgotadas, evento movido para a DLQ | Worker | Regra em [09:15] Diego; nome *(proposta do FDD)* |

Erros já existentes que as rotas de webhook reaproveitam: `VALIDATION_ERROR` (400, `src/middlewares/validate.middleware.ts`), `UNAUTHORIZED` (401) e `FORBIDDEN` (403, `src/middlewares/auth.middleware.ts`) e `NOT_FOUND` (404, `NotFoundError('Customer')`).

## 8. Estratégias de resiliência

| Estratégia | Comportamento | Origem |
| --- | --- | --- |
| Timeout | 10 segundos por chamada, via `AbortSignal.timeout`; estouro conta como falha | [09:42] Diego |
| Retry com backoff | 1m, 5m, 30m, 2h, 12h, controlado por `nextAttemptAt` | [09:17] Diego |
| Fallback de entrega | Evento esgotado vai para a DLQ e pode ser reenviado por ADMIN | [09:18] Diego |
| Fallback do cliente | Enquanto um evento não chega, o cliente pode consultar `GET /api/v1/orders/{id}`, que já existe | [09:43] Diego, `src/modules/orders/order.routes.ts` |
| Isolamento | Nenhuma chamada de saída na API; lentidão de cliente afeta só o worker | [09:11] Diego |
| Atomicidade | Evento gravado na transação de `changeStatus` | [09:06] Diego |
| Recuperação de queda do worker | Ao iniciar, o worker devolve para `PENDING` os eventos que ficaram em `PROCESSING`; a garantia at-least-once aceita o reenvio | [09:24] Diego; mecanismo *(proposta do FDD)* |
| Banco indisponível no worker | O ciclo captura o erro, registra log e tenta de novo no próximo intervalo, sem derrubar o processo | *(proposta do FDD)* |
| Encerramento gracioso | Em SIGINT e SIGTERM, o worker termina o lote atual, chama `prisma.$disconnect()` e sai, como `src/server.ts` | `src/server.ts` |

## 9. Observabilidade

Sem dependências novas ([ADR-006](adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md)): logs com o Pino já configurado em `src/shared/logger/index.ts`, métricas derivadas desses logs e tracing por correlação de identificadores. Prometheus e OpenTelemetry ficam como evolução futura.

### 9.1 Logs

O worker usa um logger filho com `component: 'webhook-worker'` *(proposta do FDD)*. Eventos de log, todos *(proposta do FDD)* nos nomes:

| Evento | Nível | Campos |
| --- | --- | --- |
| `webhook_event_enqueued` | info | `eventId`, `orderId`, `webhookId`, `customerId`, `toStatus` |
| `webhook_delivery_succeeded` | info | `eventId`, `webhookId`, `attempt`, `httpStatus`, `durationMs`, `endToEndMs` |
| `webhook_delivery_failed` | warn | `eventId`, `webhookId`, `attempt`, `errorCode`, `httpStatus`, `durationMs`, `nextAttemptAt` |
| `webhook_event_dead_lettered` | error | `eventId`, `webhookId`, `attempts`, `failureCode` |
| `webhook_dead_letter_replayed` | info | `deadLetterId`, `eventId`, `userId` (auditoria, [09:36] Sofia) |
| `webhook_worker_cycle` | debug | `batchSize`, `pendingCount`, `cycleMs` |

Proteção de dados: incluir `*.secret` e `*.previousSecret` nos `redactPaths` do logger, que hoje cobrem `authorization`, `cookie`, `password`, `passwordHash`, `token` e `accessToken` ([ADR-004](adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md)). Nunca registrar a secret nem a assinatura.

### 9.2 Métricas

Calculadas a partir dos campos dos logs acima *(proposta do FDD)*:

| Métrica | Como obter | Uso |
| --- | --- | --- |
| Eventos enfileirados por minuto | Contagem de `webhook_event_enqueued` | Volume |
| Entregas por resultado | Contagem de `webhook_delivery_succeeded` e `webhook_delivery_failed` | Taxa de falha |
| Latência ponta a ponta | `endToEndMs` em `webhook_delivery_succeeded`, da gravação na outbox à resposta 2xx | Meta abaixo de 10 segundos ([09:02] Marcos) |
| Latência do cliente | `durationMs` | Clientes lentos |
| Backlog da outbox | `pendingCount` em `webhook_worker_cycle` | Saturação do worker único |
| Eventos na DLQ | Contagem de `webhook_event_dead_lettered` | Alerta operacional |

### 9.3 Tracing

O tracing é feito por correlação de identificadores:

- **Requisição para evento:** o request logger já registra `requestId`, caminho e `userId` de cada chamada (`src/middlewares/request-logger.middleware.ts`), mas o `requestId` não chega ao `OrderService`. A ligação entre a requisição de mudança de status e o evento é feita por `orderId` e horário em `webhook_event_enqueued`.
- **Evento até o cliente:** do enfileiramento em diante, todos os logs, entregas e a DLQ carregam o `eventId`. Como o mesmo valor vai no header `X-Event-Id`, o cliente consegue citar o identificador exato num chamado de suporte.

## 10. Dependências e compatibilidade

| Componente | Versão | Uso |
| --- | --- | --- |
| Node.js | 20 ou superior (`engines` no `package.json`) | `fetch` nativo, `AbortSignal.timeout`, `node:crypto` (`createHmac`, `randomBytes`) |
| TypeScript | 5.6.3 | Código do módulo e do worker |
| Express | 4.21.1 | Rotas do módulo |
| Prisma | 5.22.0 | Models novos, transação de `changeStatus`, client do worker |
| MySQL | 8.0 (`docker-compose.yml`) | Outbox, DLQ, configuração e histórico |
| Zod | 3.23.8 | Schemas de entrada |
| Pino | 9.5.0 | Logs |
| tsx | 4.19.2 | `worker:dev` |
| Vitest e Supertest | 2.1.4 e 7.0.0 | Testes de integração |

Compatibilidade:

- Nenhuma dependência nova.
- A resposta de `PATCH /api/v1/orders/{id}/status` não muda.
- A migração só acrescenta tabelas e a relação em `Customer`; nada é alterado nas tabelas existentes.
- Os clientes precisam implementar a verificação da assinatura e a deduplicação por `X-Event-Id`, documentadas no portal de desenvolvedor ([09:26] Marcos).

## 11. Integração com o sistema existente

### `src/modules/orders/order.service.ts`
Em `changeStatus`, dentro do `this.prisma.$transaction`, chamar `publishWebhookEvent(tx, order, from, to)` logo depois de `tx.orderStatusHistory.create(...)`. O objeto `order` já carregado tem `customerId`, `orderNumber` e `totalCents`; o payload usa `to` como status novo, já que `order.status` ainda tem o valor anterior. O construtor do `OrderService` não muda, porque a função é importada e recebe o `tx` ([09:41] Diego). `OrderService.create` não muda e não emite evento.

### `src/modules/orders/order.status.ts`
Sem alteração. Os valores aceitos no filtro de status são os do enum `OrderStatus`, e as transições dessa máquina de estados determinam quais eventos podem ocorrer (DELIVERED e CANCELLED são terminais).

### `src/shared/errors/http-errors.ts` e `src/shared/errors/index.ts`
Novas classes estendendo `AppError`: `WebhookNotFoundError` (404, usada para webhook e para item da DLQ), `WebhookInvalidUrlError` (400) e `WebhookDeadLetterAlreadyReplayedError` (409, estendendo `ConflictError` com código próprio). Exportadas pelo `index.ts`, como as classes atuais.

### `src/middlewares/error.middleware.ts`
Sem alteração: já converte qualquer `AppError` no formato JSON padrão ([09:29] Bruno). Como não trata o erro P2003 do Prisma, a modelagem evita FK para `orders` (seção 6.1).

### `src/middlewares/validate.middleware.ts`
Usado com os schemas novos de `webhook.schemas.ts` (a criar). Como ele converte falhas de Zod em `VALIDATION_ERROR`, o `webhookUrlSchema` (regra de `https`) é aplicado no service, e não pelo `validate`, para emitir `WEBHOOK_INVALID_URL`.

### `src/middlewares/auth.middleware.ts`
`authenticate` em todas as rotas do módulo; `requireRole('ADMIN')` no replay da DLQ, como já é feito em `src/modules/users/user.routes.ts`.

### `src/routes/index.ts`
Acrescentar o controller de webhooks ao tipo `Controllers` e registrar `router.use('/webhooks', ...)` e `router.use('/admin/webhooks', ...)`.

### `src/app.ts`
Em `buildControllers`, instanciar repository, service e controller de webhooks com o mesmo `prisma`, como os demais módulos.

### `src/config/env.ts`
Acrescentar as variáveis da seção 6.2 ao `envSchema`.

### `src/config/database.ts`
O worker importa o `prisma` deste arquivo. Por rodar em outro processo, ganha sua própria instância de `PrismaClient`, com a mesma `DATABASE_URL` ([09:30] Bruno).

### `src/shared/logger/index.ts`
Acrescentar `*.secret` e `*.previousSecret` em `redactPaths`.

### `src/server.ts`
Modelo para `src/worker.ts` (a criar): bootstrap com tratamento de SIGINT e SIGTERM, `prisma.$disconnect()` no encerramento e `logger.fatal` em falha de inicialização.

### `prisma/schema.prisma`
Models, enum e relação da seção 6.1.

### `package.json`
Scripts `worker` e `worker:dev` da seção 6.3.

### `tests/setup.ts` e `tests/helpers/factories.ts`
Em `tests/setup.ts`, limpar `webhook_deliveries`, `webhook_dead_letter`, `webhook_outbox` e `webhook_endpoints` antes de `customer`, por causa da FK de `webhook_endpoints`. Em `tests/helpers/factories.ts`, acrescentar uma factory de webhook *(proposta do FDD)*.

### Arquivos novos (a criar)
Todos a criar: `src/worker.ts` e, em `src/modules/webhooks/`: `webhook.controller.ts`, `webhook.service.ts`, `webhook.repository.ts`, `webhook.routes.ts`, `webhook.schemas.ts`, `webhook.publisher.ts` (com `publishWebhookEvent`), `webhook.worker.ts` ([09:28] Bruno) e `webhook.signature.ts`. Os nomes além dos citados na reunião são *(proposta do FDD)*.

## 12. Critérios de aceite técnicos

Outbox e transação:
- Mudança de status para um status filtrado por webhook ativo insere uma linha `PENDING` por endpoint interessado, na mesma transação.
- Falha forçada em `publishWebhookEvent` desfaz a mudança de status, o histórico e o estoque.
- Status que nenhum endpoint ativo filtra não insere linha.
- A criação do pedido não insere linha.

Entrega:
- Com o worker rodando e o cliente respondendo 200, a entrega acontece em menos de 10 segundos após o commit.
- Toda requisição tem os headers `X-Event-Id`, `X-Signature`, `X-Timestamp`, `X-Webhook-Id` e `Content-Type: application/json`, e a `X-Signature` confere com o HMAC-SHA256 do corpo recebido.
- O corpo contém exatamente os campos da seção 5.2 e não contém itens do pedido.

Falhas:
- Cliente que demora mais de 10 segundos gera `WEBHOOK_DELIVERY_TIMEOUT` e um retry agendado.
- Os retries respeitam a progressão 1m, 5m, 30m, 2h, 12h.
- Esgotadas as tentativas, o evento sai da outbox e aparece em `webhook_dead_letter` com payload, código e motivo.
- O replay por ADMIN recoloca o evento como `PENDING`; usuário OPERATOR recebe 403; um segundo replay do mesmo item recebe 409.

API:
- Os 7 endpoints da seção 5.1 respondem com os status e formatos descritos.
- URL `http` recebe 400 `WEBHOOK_INVALID_URL`.
- A secret aparece apenas nas respostas de criação e rotação.

Operação e segurança:
- Logs não contêm secret nem assinatura.
- O worker reinicia sem perder eventos em `PROCESSING`.
- Os testes novos seguem o padrão de `tests/orders.test.ts` (Vitest e Supertest contra MySQL real).
- A revisão de segurança da Sofia, com pelo menos dois dias úteis, é concluída antes do deploy ([09:46] Sofia).

## 13. Riscos e mitigação

| Risco | Impacto | Mitigação |
| --- | --- | --- |
| Secret guardada de forma recuperável no banco | Vazamento do banco expõe as secrets | Avaliar cifragem em repouso na revisão de segurança ([09:46] Sofia); acesso restrito à tabela |
| Secret ou assinatura em log | Vazamento como o já ocorrido com um cliente ([09:22] Diego) | Redaction de `*.secret` e `*.previousSecret`; nunca logar a assinatura |
| `X-Timestamp` fora da assinatura | Um atacante que capture uma requisição pode reenviá-la com outro timestamp, e a assinatura continua válida | Ponto em aberto 14.8 para a revisão de segurança |
| Worker fica parado | Eventos acumulam e a meta de 10 segundos é perdida | Backlog em `webhook_worker_cycle`; supervisão do processo pelo ambiente de deploy |
| Outbox cresce sem arquivamento | Consultas do worker ficam lentas | Índices `status, nextAttemptAt` e `createdAt`; arquivamento fora do escopo ([09:08] Diego) |
| Ordem de entrega quebrada por retry | Cliente recebe SHIPPED antes de PROCESSING | Ponto em aberto 14.5 |
| Qualquer operador gerencia webhooks de qualquer customer | Alteração indevida e leitura de payloads | Endurecer autorização numa próxima fase ([09:37] Sofia) |
| Cliente não deduplica | Processamento repetido | `X-Event-Id` em toda entrega e documentação no portal ([09:26] Marcos) |

## 14. Pontos em aberto

Os pontos 14.1 a 14.5 vêm dos ADRs e do RFC. Os pontos 14.6 a 14.8 surgiram ao detalhar a implementação. Nenhum deles foi decidido neste documento.

### 14.1 Contagem das tentativas
- **Alternativa A:** o envio inicial conta entre as 5 tentativas. **Impacto:** só os 4 primeiros intervalos são usados e a janela cai para cerca de 2h36min, o que não bate com "quase 15 horas" ([09:17] Diego).
- **Alternativa B:** envio inicial mais 5 retentativas. **Impacto:** usa os 5 intervalos e soma 14h36min, coerente com [09:17] Diego; são 6 envios no total.

### 14.2 X-Event-Id no replay
- **Alternativa A:** o replay reutiliza o `eventId` original. **Impacto:** o cliente que já tinha processado o evento o descarta pela deduplicação.
- **Alternativa B:** o replay gera um `eventId` novo. **Impacto:** o cliente trata como evento novo e pode processar a mesma mudança duas vezes.

### 14.3 Assinatura durante a rotação
- **Alternativa A:** a plataforma assina só com a secret nova. **Impacto:** cliente que ainda não migrou falha na verificação logo após a rotação, e as 24 horas de validade da antiga perdem efeito nas entregas. Dispensa `previousSecret` no modelo.
- **Alternativa B:** durante 24 horas, `X-Signature` leva as duas assinaturas (nova e antiga), e o cliente aceita se uma delas conferir. **Impacto:** exige `previousSecret` e `previousSecretExpiresAt` e um formato de header com mais de um valor.

### 14.4 Payload acima de 64KB
- **Alternativa A:** `publishWebhookEvent` lança erro e a mudança de status inteira sofre rollback, seguindo [09:40] Bruno. **Impacto:** uma notificação bloqueia uma operação de negócio.
- **Alternativa B:** o evento não entra na outbox e é gravado direto na DLQ com `WEBHOOK_PAYLOAD_TOO_LARGE`, mantendo a mudança de status. **Impacto:** a regra de [09:40] Bruno ganha uma exceção, mas o erro fica visível ([09:24] Larissa).

### 14.5 Retry e ordem de entrega
- **Alternativa A:** aceitar a quebra de ordem durante retries; o cliente reconcilia por `timestamp` e `to_status`. **Impacto:** seleção simples, garantia de ordem mais fraca que a descrita no [ADR-008](adrs/ADR-008-worker-unico-com-ordering-por-order-id.md).
- **Alternativa B:** o worker não envia um evento de um `orderId` para um endpoint enquanto houver evento anterior do mesmo par em retry. **Impacto:** preserva a ordem por pedido; um evento travado atrasa os seguintes do mesmo pedido até ir para a DLQ, e a consulta de seleção fica mais complexa.

### 14.6 Remoção de webhook com eventos e histórico
A reunião não definiu o que acontece com eventos pendentes, DLQ e histórico quando um webhook é removido.
- **Alternativa A:** remoção física com cascade. **Impacto:** apaga a evidência de entregas e falhas.
- **Alternativa B:** remoção lógica (desativar e marcar como removido). **Impacto:** preserva o histórico, mas a listagem e o PATCH precisam ignorar removidos.

### 14.7 Como o administrador encontra o id da DLQ
O replay exige o id do item da DLQ, mas nenhum endpoint de consulta da DLQ foi discutido. **Alternativas:** criar `GET /api/v1/admin/webhooks/dead-letter`; ou incluir o id da DLQ no histórico de entregas; ou consultar o banco diretamente nesta fase.

### 14.8 X-Timestamp fora da assinatura
A assinatura cobre só o corpo ([09:22] Sofia), e o `X-Timestamp` foi pensado para o cliente detectar replay attack ([09:44] Diego). Como o header não é assinado, ele pode ser trocado sem invalidar a assinatura. **Alternativas:** assinar `timestamp` mais corpo; ou o cliente usar o `timestamp` do corpo, que é assinado, e deduplicar por `X-Event-Id`. Decisão para a revisão de segurança.
