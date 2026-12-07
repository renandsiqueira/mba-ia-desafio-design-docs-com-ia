# ADR-008: Worker único, com ordering garantida apenas por order_id

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos), Marcos (Product Manager)
- **Relacionados:** [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md), [ADR-003](ADR-003-retry-com-backoff-exponencial-e-dlq.md)

## Status

Aceito. Decidida na reunião técnica ([09:13] Larissa: "Documentamos como limitação conhecida").

## Contexto

Um pedido pode mudar de status várias vezes em sequência rápida, como PAID, PROCESSING e SHIPPED ([09:12] Larissa). A máquina de estados em `src/modules/orders/order.status.ts` permite exatamente esse caminho (PENDING, PAID, PROCESSING, SHIPPED, DELIVERED). Era preciso decidir se o cliente recebe esses eventos na ordem certa e com que garantia.

## Decisão

- Rodar um único worker, que processa a outbox em ordem de `created_at` ([09:12] Diego).
- A ordem de entrega é garantida apenas por `order_id` e apenas enquanto houver um único worker; não há garantia de ordering global ([09:12] Diego, [09:13] Larissa).
- Essa restrição é registrada como limitação conhecida ([09:13] Larissa). Os clientes não pediram ordering global, só querem saber quando cada pedido mudou ([09:14] Marcos).

## Alternativas Consideradas

### Múltiplos workers com particionamento por order_id
- **Descrição:** escalar com vários workers em paralelo, distribuindo os eventos por `order_id` ([09:13] Diego).
- **Por que foi descartada:** resolve um problema de escala que ainda não existe; ficou para o futuro ([09:13] Diego).

### Múltiplos workers com lock pessimista
- **Descrição:** vários workers coordenados por lock no banco para preservar a ordem ([09:13] Diego).
- **Por que foi descartada:** mesma razão: complexidade antecipada para uma escala futura ([09:13] Diego).

## Consequências

### Positivas
- Implementação simples, sem coordenação entre workers ([09:13] Diego).
- Atende ao que os clientes pediram, que é saber das mudanças de cada pedido ([09:14] Marcos).

### Negativas
- A vazão de entrega fica limitada a um único processo. Consequência analisada da decisão.
- Escalar para mais workers exige antes implementar particionamento ou lock, senão a ordem se perde ([09:12] Diego).
- O retry do [ADR-003](ADR-003-retry-com-backoff-exponencial-e-dlq.md) pode quebrar a ordem mesmo com um único worker: se o evento PAID de um pedido falha e é reagendado para 1 minuto depois, o evento PROCESSING do mesmo pedido pode ser entregue antes. A reunião não tratou dessa interação. Consequência analisada a partir de [09:12] Diego e [09:17] Diego.

### Trade-off
Ganha-se simplicidade operacional; paga-se com escala limitada e com uma garantia de ordem que vale só para entregas bem-sucedidas na primeira tentativa.

### Pontos em aberto
- Definir se eventos posteriores de um mesmo `order_id` devem esperar um evento anterior que está em retry, ou se a ordem pode ser quebrada nesse caso, com o cliente usando o `timestamp` e o `to_status` do payload para reconciliar.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Pergunta sobre ordem em mudanças rápidas de status | TRANSCRICAO | [09:12] Larissa |
| Máquina de estados PENDING, PAID, PROCESSING, SHIPPED, DELIVERED | CODIGO | src/modules/orders/order.status.ts |
| Worker único processa em ordem de created_at | TRANSCRICAO | [09:12] Diego |
| Múltiplos workers perdem a garantia | TRANSCRICAO | [09:12] Diego |
| Particionamento por order_id ou lock pessimista no futuro | TRANSCRICAO | [09:13] Diego |
| Limitação conhecida, ordering só por order_id | TRANSCRICAO | [09:13] Larissa |
| Clientes não pediram ordering global | TRANSCRICAO | [09:14] Marcos |
| Backoff do primeiro retry de 1 minuto | TRANSCRICAO | [09:17] Diego |
