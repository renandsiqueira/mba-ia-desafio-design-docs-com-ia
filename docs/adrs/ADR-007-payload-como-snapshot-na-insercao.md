# ADR-007: Payload do evento gravado como snapshot na inserção da outbox

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos)
- **Relacionados:** [ADR-001](ADR-001-outbox-no-mysql.md)

## Status

Aceito. Decidida na reunião técnica ([09:52] Bruno: "Beleza, snapshot. Decidido.").

## Contexto

O evento entra na outbox no momento da mudança de status ([ADR-001](ADR-001-outbox-no-mysql.md)), mas só é enviado depois, pelo worker, e pode ser reenviado por retry ao longo de horas. Era preciso decidir se a linha da outbox guarda o payload já renderizado ou só o `order_id`, renderizando na hora do envio ([09:51] Bruno).

O payload foi definido como um JSON enxuto, com `event_id`, `event_type` (`order.status_changed`), timestamp ISO 8601, `order_id`, `order_number`, `from_status`, `to_status`, `customer_id` e campos básicos do pedido como `total_cents`, sem os itens ([09:43] Diego). Esses dados existem no model `Order` de `prisma/schema.prisma` (`orderNumber`, `customerId`, `status`, `totalCents`).

## Decisão

- Renderizar o payload no momento da inserção na outbox e gravá-lo pronto, como um snapshot do estado do pedido naquela mudança de status ([09:52] Larissa, [09:52] Diego).
- Manter o payload enxuto: quem precisar de detalhes, como os itens, consulta `GET /orders/:id` ([09:43] Diego, [09:44] Bruno), rota que já existe em `src/modules/orders/order.routes.ts`.

## Alternativas Consideradas

### Guardar só o order_id e renderizar no envio
- **Descrição:** a outbox guarda apenas a referência ao pedido, e o worker monta o payload na hora de enviar.
- **Por que foi descartada:** se o pedido mudar depois, o evento deixaria de refletir o estado do momento da mudança de status, gerando casos inconsistentes ([09:52] Larissa).

## Consequências

### Positivas
- O evento reflete exatamente o estado do pedido quando o status mudou, inclusive em retries e replays horas depois ([09:52] Larissa).
- O worker não precisa consultar a tabela de pedidos para enviar. Consequência analisada da decisão.

### Negativas
- Cada linha da outbox armazena o payload completo, ocupando mais espaço que uma referência. Consequência analisada da decisão, atenuada pelo payload enxuto ([09:44] Bruno).
- Uma mudança futura no formato do payload não alcança eventos já gravados, que continuam com o formato antigo. Consequência analisada da decisão.

### Trade-off
Ganha-se fidelidade ao momento da mudança de status; paga-se com mais dados por evento e com payloads congelados no formato da época da inserção.

### Pontos em aberto
- Como o payload é renderizado dentro da transação de `changeStatus`, a reunião não definiu o que acontece se ele passar do limite de 64KB ([09:24] Larissa): recusar o evento derrubaria a mudança de status junto, pelo rollback do [ADR-001](ADR-001-outbox-no-mysql.md). O limite foi considerado muito acima do tamanho real dos eventos ([09:24] Diego), mas o comportamento precisa ser decidido. As alternativas estão no ponto em aberto [14.4 do FDD](../FDD.md#144-payload-acima-de-64kb).

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Formato e campos do payload, sem itens | TRANSCRICAO | [09:43] Diego |
| Payload enxuto; detalhes via GET /orders/:id | TRANSCRICAO | [09:44] Bruno |
| Campos do pedido disponíveis no model Order | CODIGO | prisma/schema.prisma |
| Rota GET /orders/:id existente | CODIGO | src/modules/orders/order.routes.ts |
| Limite de 64KB com erro | TRANSCRICAO | [09:24] Larissa |
| 64KB muito acima do tamanho dos eventos | TRANSCRICAO | [09:24] Diego |
| Pergunta: payload renderizado ou só order_id | TRANSCRICAO | [09:51] Bruno |
| Preferência por renderizar na inserção | TRANSCRICAO | [09:52] Larissa |
| Concordância com snapshot | TRANSCRICAO | [09:52] Diego |
| Decisão do snapshot | TRANSCRICAO | [09:52] Bruno |
