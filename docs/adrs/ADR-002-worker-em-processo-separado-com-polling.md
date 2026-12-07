# ADR-002: Worker em processo separado lendo a outbox por polling de 2 segundos

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos), Marcos (Product Manager)
- **Relacionados:** [ADR-001](ADR-001-outbox-no-mysql.md), [ADR-008](ADR-008-worker-unico-com-ordering-por-order-id.md)

## Status

Aceito. Decidida na reunião técnica ([09:10] Larissa: "Vamos registrar isso como uma decisão. Worker em polling, 2s").

## Contexto

Com a outbox do [ADR-001](ADR-001-outbox-no-mysql.md), alguém precisa ler os eventos pendentes e entregá-los. A meta dos clientes é receber a notificação em menos de 10 segundos ([09:02] Marcos).

Hoje a aplicação tem uma única entry point, `src/server.ts`, que sobe o servidor HTTP, e um `PrismaClient` exportado por `src/config/database.ts`. Os scripts do `package.json` (`dev` e `start`) só executam o servidor.

## Decisão

- Um worker lê a outbox por polling: a cada 2 segundos busca os eventos pendentes mais antigos, em lotes pequenos, processa e marca o resultado ([09:08] Diego, [09:09] Diego).
- O worker roda como processo separado, não dentro da instância da API ([09:11] Diego).
- Ganha uma entry point própria, `src/worker.ts` (a criar), e um script `npm run worker` ([09:11] Larissa). A lógica de processamento fica no módulo de webhooks, em `src/modules/webhooks/webhook.worker.ts` ou `webhook.processor.ts` (a criar) ([09:28] Bruno).
- Usa o mesmo banco e a mesma stack, mas com uma instância própria de `PrismaClient`, porque o client é por processo ([09:11] Bruno, [09:30] Bruno).
- A latência mínima de até 2 segundos no pior caso foi aceita ([09:10] Larissa, [09:10] Marcos).

## Alternativas Consideradas

### Trigger de banco para reagir a novos eventos
- **Descrição:** usar trigger no MySQL para avisar o worker assim que um evento entra na outbox ([09:09] Bruno).
- **Por que foi descartada:** o MySQL não tem um mecanismo de notificação a processos externos como o LISTEN/NOTIFY do Postgres; a trigger só executa SQL, e avisar o worker exigiria improvisos como escrever em arquivo ou chamar um endpoint ([09:09] Diego).

### Worker dentro do processo da API
- **Descrição:** rodar o loop de processamento no mesmo processo de `src/server.ts`.
- **Por que foi descartada:** se a API reinicia, o worker cai junto ([09:11] Diego).

## Consequências

### Positivas
- Atende a meta de menos de 10 segundos com folga ([09:09] Diego).
- Reinícios e deploys da API não interrompem a entrega de webhooks ([09:11] Diego).
- Lentidão de clientes externos fica isolada no worker, sem afetar as requisições da API.

### Negativas
- Latência mínima de até 2 segundos, mesmo com a fila vazia ([09:10] Larissa).
- Um processo a mais para empacotar, executar e monitorar, com scripts novos no `package.json` ao lado de `dev` e `start`.
- O banco recebe uma consulta a cada 2 segundos mesmo sem eventos pendentes. Consequência analisada do modelo de polling.
- Erros do worker não passam pelo `errorMiddleware` de `src/middlewares/error.middleware.ts`, que só atua em requisições HTTP; o worker precisa registrar seus próprios erros com o logger. Consequência analisada a partir do código.

### Trade-off
Troca-se reatividade imediata pela simplicidade de um loop de polling que não exige infraestrutura nova, aceitando até 2 segundos de atraso e um processo extra para operar.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Meta abaixo de 10 segundos | TRANSCRICAO | [09:02] Marcos |
| Worker lê pendentes em lotes pequenos | TRANSCRICAO | [09:08] Diego |
| Polling a cada 2 segundos | TRANSCRICAO | [09:09] Diego |
| Proposta de trigger de banco | TRANSCRICAO | [09:09] Bruno |
| MySQL sem LISTEN/NOTIFY; trigger não notifica processo externo | TRANSCRICAO | [09:09] Diego |
| Decisão: polling de 2s, latência mínima aceita | TRANSCRICAO | [09:10] Larissa |
| Worker em processo separado da API | TRANSCRICAO | [09:11] Diego |
| Nova entry point src/worker.ts (a criar) e npm run worker | TRANSCRICAO | [09:11] Larissa |
| Mesmo banco e mesmo Prisma | TRANSCRICAO | [09:11] Bruno |
| Lógica em webhook.worker.ts ou webhook.processor.ts | TRANSCRICAO | [09:28] Bruno |
| PrismaClient separado por processo | TRANSCRICAO | [09:30] Bruno |
| Entry point única atual da aplicação | CODIGO | src/server.ts |
| PrismaClient singleton da API | CODIGO | src/config/database.ts |
| Scripts dev e start só executam o servidor | CODIGO | package.json |
| errorMiddleware atua só em requisições HTTP | CODIGO | src/middlewares/error.middleware.ts |
