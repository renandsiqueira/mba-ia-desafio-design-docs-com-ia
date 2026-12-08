# ADR-005: Garantia de entrega at-least-once com deduplicação por X-Event-Id

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Sofia (Engenheira de Segurança), Marcos (Product Manager)
- **Relacionados:** [ADR-001](ADR-001-outbox-no-mysql.md), [ADR-003](ADR-003-retry-com-backoff-exponencial-e-dlq.md)

## Status

Aceito. Decidida na reunião técnica ([09:26] Larissa: "At-least-once com X-Event-Id pra dedup do lado do cliente. Decisão.").

## Contexto

Com outbox, worker e retry ([ADR-001](ADR-001-outbox-no-mysql.md), [ADR-003](ADR-003-retry-com-backoff-exponencial-e-dlq.md)), um mesmo evento pode chegar mais de uma vez ao cliente ([09:24] Diego). Era preciso decidir qual garantia de entrega oferecer e como o cliente distingue uma repetição de um evento novo ([09:25] Bruno).

## Decisão

- A plataforma garante entrega at-least-once: o cliente pode receber o mesmo evento mais de uma vez e precisa estar preparado ([09:24] Diego).
- Cada evento recebe um UUID gerado no momento em que entra na outbox, enviado no header `X-Event-Id`, único por evento ([09:25] Diego).
- O cliente deduplica pelo `X-Event-Id` do lado dele ([09:25] Diego).
- O produto documenta esse comportamento com destaque no portal de desenvolvedor ([09:26] Marcos).

## Alternativas Consideradas

### Garantia exactly-once
- **Descrição:** garantir que cada evento seja entregue e processado exatamente uma vez.
- **Por que foi descartada:** exigiria coordenação entre os dois lados e ficaria muito mais complexo; at-least-once com identificador de evento resolve a grande maioria dos casos ([09:25] Diego).

## Consequências

### Positivas
- Mantém a plataforma simples: retry e replay podem reenviar sem risco de corromper o estado do lado da plataforma ([09:25] Diego).
- Segue o padrão de mercado, usado por Stripe e GitHub, familiar para integradores ([09:25] Diego).

### Negativas
- Transfere ao cliente a responsabilidade de deduplicar ([09:25] Sofia).
- Exige documentação clara e destacada para os clientes ([09:26] Marcos).
- Cliente que não deduplica pode processar a mesma mudança de status mais de uma vez. Consequência analisada da garantia escolhida.

### Trade-off
Ganha-se simplicidade e robustez na plataforma; paga-se transferindo a deduplicação para cada cliente integrador.

### Pontos em aberto
- A reunião não definiu se o replay manual da DLQ ([09:18] Diego) reenvia com o mesmo `X-Event-Id` original. Manter o mesmo identificador é o que preserva a deduplicação do cliente. As alternativas estão no ponto em aberto [14.2 do FDD](../FDD.md#142-x-event-id-no-replay), para decisão na revisão.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Garantia at-least-once; cliente pode receber duplicado | TRANSCRICAO | [09:24] Diego |
| Pergunta de como o cliente diferencia repetições | TRANSCRICAO | [09:25] Bruno |
| X-Event-Id com UUID gerado na entrada da outbox | TRANSCRICAO | [09:25] Diego |
| Responsabilidade transferida ao cliente | TRANSCRICAO | [09:25] Sofia |
| Padrão de mercado; exactly-once complexo demais | TRANSCRICAO | [09:25] Diego |
| Documentação no portal de desenvolvedor | TRANSCRICAO | [09:26] Marcos |
| Decisão at-least-once com X-Event-Id | TRANSCRICAO | [09:26] Larissa |
| Replay manual recoloca o evento na outbox | TRANSCRICAO | [09:18] Diego |
