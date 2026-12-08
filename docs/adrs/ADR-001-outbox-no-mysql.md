# ADR-001: Padrão outbox no MySQL para registrar eventos de webhook

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos)
- **Relacionados:** [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md), [ADR-007](ADR-007-payload-como-snapshot-na-insercao.md)

## Status

Aceito. Decidida na reunião técnica ([09:08] Larissa: "Tá decidido então: outbox em MySQL").

## Contexto

Três clientes B2B pediram para ser notificados quando o status dos seus pedidos muda, em menos de 10 segundos ([09:00] Marcos, [09:02] Marcos). O ponto onde o status muda é o método `changeStatus` de `src/modules/orders/order.service.ts`, que roda tudo dentro de uma transação Prisma: valida a transição, debita ou repõe estoque, atualiza `orders` e insere em `order_status_history`.

Disparar o HTTP para o cliente dentro dessa transação não funciona:

- A transação já é pesada, e um cliente lento travaria a mudança de status de outros pedidos ([09:04] Bruno).
- Se o cliente estiver fora do ar, não há como desfazer a mudança de status por causa disso ([09:04] Bruno).

A aplicação também não tem hoje nenhuma fila ou mecanismo de eventos: as dependências do `package.json` não incluem broker, e o `docker-compose.yml` sobe apenas o MySQL.

## Decisão

Usar o padrão outbox no MySQL já usado pela aplicação ([09:06] Diego, [09:08] Larissa):

- Dentro da mesma transação de `changeStatus`, inserir o evento numa tabela `webhook_outbox` ([09:06] Diego). Se a inserção falhar, a transação inteira sofre rollback ([09:40] Bruno).
- A inserção é feita por uma função `publishWebhookEvent(tx, order, fromStatus, toStatus)` que recebe o client da transação atual, em vez de injetar um repositório no `OrderService` ([09:41] Bruno, [09:41] Diego).
- Só entram na outbox eventos de status que algum webhook ativo do customer quer receber ([09:34] Bruno).
- A tabela tem status (pendente, processando, falhou, entregue) e índices em status e `created_at` ([09:08] Diego).
- Um worker separado lê a outbox e faz as chamadas HTTP, conforme o [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md).

## Alternativas Consideradas

### Disparo síncrono dentro de changeStatus
- **Descrição:** fazer a chamada HTTP ao cliente no próprio `changeStatus`, durante a transação.
- **Por que foi descartada:** acopla a mudança de status à latência e à disponibilidade de sistemas externos; cliente lento trava outros pedidos e cliente fora do ar não justifica rollback ([09:04] Bruno, [09:06] Diego).

### Fila dedicada (Redis Streams ou similar)
- **Descrição:** publicar o evento num broker externo e consumir dele.
- **Por que foi descartada:** exigiria subir infraestrutura nova para um time pequeno, o que foi considerado overengineering ([09:07] Larissa, [09:07] Diego). Além disso, publicar num broker fora da transação do MySQL não garante a mesma atomicidade. Consequência analisada a partir de [09:06] Diego.

### Injetar o repositório de webhooks no OrderService
- **Descrição:** passar um repositório completo de webhooks como dependência do `OrderService`.
- **Por que foi descartada:** uma função pura que recebe o `tx` resolve com menos acoplamento ([09:41] Diego).

## Consequências

### Positivas
- Atomicidade: se a mudança de status commitou, o evento existe; se sofreu rollback, o evento some junto ([09:06] Diego).
- Nenhuma infraestrutura nova: reaproveita o MySQL e o Prisma já usados ([09:07] Diego).
- A transação de `changeStatus` continua sem I/O externo.

### Negativas
- A transação de `changeStatus` ganha mais escritas (uma linha por webhook interessado). Consequência analisada a partir de [09:34] Bruno e do código de `order.service.ts`.
- A entrega passa a depender de polling da tabela, com latência mínima de até 2 segundos ([09:10] Larissa).
- A tabela cresce no banco principal e precisará de arquivamento de eventos entregues, que ficou fora do escopo desta feature ([09:08] Diego).

### Trade-off
Ganha-se consistência entre status e evento sem infraestrutura nova; paga-se com latência de polling e com o crescimento de uma tabela no banco transacional.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Clientes querem notificação abaixo de 10 segundos | TRANSCRICAO | [09:02] Marcos |
| Transação de mudança de status já é pesada; HTTP síncrono travaria outros pedidos | TRANSCRICAO | [09:04] Bruno |
| Cliente fora do ar não justifica rollback | TRANSCRICAO | [09:04] Bruno |
| changeStatus roda numa transação com estoque, orders e order_status_history | CODIGO | src/modules/orders/order.service.ts |
| Aplicação não tem broker nem fila | CODIGO | package.json |
| Padrão outbox na mesma transação SQL | TRANSCRICAO | [09:06] Diego |
| Redis Streams descartado por exigir infraestrutura nova | TRANSCRICAO | [09:07] Larissa |
| Overengineering para time pequeno | TRANSCRICAO | [09:07] Diego |
| Índices em status e created_at; arquivamento fora do escopo | TRANSCRICAO | [09:08] Diego |
| Decisão: outbox em MySQL | TRANSCRICAO | [09:08] Larissa |
| Filtro de status na inserção da outbox | TRANSCRICAO | [09:34] Bruno |
| Falha na outbox faz rollback da mudança de status | TRANSCRICAO | [09:40] Bruno |
| Função publishWebhookEvent recebendo o tx | TRANSCRICAO | [09:41] Bruno |
| Função pura em vez de injetar repositório | TRANSCRICAO | [09:41] Diego |
