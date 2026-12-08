# Tracker de Rastreabilidade

Este tracker liga cada item identificável do pacote de design docs à sua origem: uma fala da reunião (`TRANSCRICAO.md`, no formato `[hh:mm] Nome`) ou um arquivo do código existente. Quando um item tem mais de uma origem, a linha aponta a fala que o decidiu ou o arquivo que o determina.

Documentos rastreados: [PRD](PRD.md), [RFC](RFC.md), [FDD](FDD.md) e os 8 [ADRs](adrs/README.md). Itens sem origem verificável não entram na tabela; estão listados em [Itens sem origem](#itens-sem-origem).

## Tabela

| ID | Documento | Tipo | Conteúdo (resumo) | Fonte | Localização |
| --- | --- | --- | --- | --- | --- |
| PRD-CTX-01 | docs/PRD.md | Problema | Clientes B2B fazem polling no GET /orders, o que deixa a integração lenta e cara | TRANSCRICAO | [09:00] Marcos |
| PRD-CTX-02 | docs/PRD.md | Problema | Atlas pode migrar para concorrente se a feature não sair até o fim do trimestre | TRANSCRICAO | [09:00] Marcos |
| PRD-CTX-03 | docs/PRD.md | Restrição | HTTP síncrono na transação de mudança de status travaria outros pedidos | TRANSCRICAO | [09:04] Bruno |
| PRD-CTX-04 | docs/PRD.md | Contexto | OMS existente em Node.js, Express, Prisma e MySQL, sem filas nem eventos | CODIGO | package.json |
| PRD-PUB-01 | docs/PRD.md | Público-alvo | Clientes B2B Atlas Comercial, MaxDistribuição e Nova Cargo | TRANSCRICAO | [09:00] Marcos |
| PRD-PUB-02 | docs/PRD.md | Público-alvo | Administradores com role ADMIN reprocessam a DLQ | TRANSCRICAO | [09:36] Sofia |
| PRD-OBJ-01 | docs/PRD.md | Objetivo | Notificar em menos de 10 segundos após a mudança de status | TRANSCRICAO | [09:02] Marcos |
| PRD-OBJ-02 | docs/PRD.md | Objetivo | Eliminar a necessidade de polling no GET /orders | TRANSCRICAO | [09:00] Marcos |
| PRD-OBJ-03 | docs/PRD.md | Objetivo | Reter os três clientes B2B que pediram a feature | TRANSCRICAO | [09:00] Marcos |
| PRD-FORA-01 | docs/PRD.md | Fora de Escopo | Email ao cliente quando o webhook falha repetidamente, adiado para próxima fase | TRANSCRICAO | [09:37] Larissa |
| PRD-FORA-02 | docs/PRD.md | Fora de Escopo | Dashboard visual para o cliente, projeto separado do frontend | TRANSCRICAO | [09:40] Larissa |
| PRD-FORA-03 | docs/PRD.md | Fora de Escopo | Rate limiting de envio, observar e decidir depois | TRANSCRICAO | [09:39] Larissa |
| PRD-FORA-04 | docs/PRD.md | Fora de Escopo | Ordering global e múltiplos workers em paralelo | TRANSCRICAO | [09:13] Diego |
| PRD-FORA-05 | docs/PRD.md | Fora de Escopo | Arquivamento de eventos entregues da outbox | TRANSCRICAO | [09:08] Diego |
| PRD-FORA-06 | docs/PRD.md | Fora de Escopo | Webhooks inbound, o fluxo é só da plataforma para o cliente | TRANSCRICAO | [09:02] Marcos |
| PRD-FR-01 | docs/PRD.md | Requisito Funcional | Cadastrar webhook com URL e status desejados, com secret gerada pela plataforma | TRANSCRICAO | [09:31] Marcos |
| PRD-FR-02 | docs/PRD.md | Requisito Funcional | Editar webhook via PATCH | TRANSCRICAO | [09:33] Bruno |
| PRD-FR-03 | docs/PRD.md | Requisito Funcional | Remover webhook via DELETE | TRANSCRICAO | [09:33] Bruno |
| PRD-FR-04 | docs/PRD.md | Requisito Funcional | Listar webhooks de um customer via GET | TRANSCRICAO | [09:33] Bruno |
| PRD-FR-05 | docs/PRD.md | Requisito Funcional | Publicar evento na outbox dentro da transação de changeStatus | TRANSCRICAO | [09:40] Bruno |
| PRD-FR-06 | docs/PRD.md | Requisito Funcional | Worker processa e entrega os eventos pendentes por polling | TRANSCRICAO | [09:09] Diego |
| PRD-FR-07 | docs/PRD.md | Requisito Funcional | Retry com backoff exponencial e encaminhamento para a DLQ | TRANSCRICAO | [09:17] Larissa |
| PRD-FR-08 | docs/PRD.md | Requisito Funcional | Replay manual de evento da DLQ via endpoint admin | TRANSCRICAO | [09:18] Diego |
| PRD-FR-09 | docs/PRD.md | Requisito Funcional | Consultar histórico de entregas com resultado, payload, resposta e tempo | TRANSCRICAO | [09:34] Marcos |
| PRD-FR-10 | docs/PRD.md | Requisito Funcional | Rotacionar secret com a anterior válida por 24 horas | TRANSCRICAO | [09:21] Sofia |
| PRD-RES-01 | docs/PRD.md | Restrição | customer_id não vem do JWT, vem do body ou do path | TRANSCRICAO | [09:32] Larissa |
| PRD-RES-02 | docs/PRD.md | Restrição | JWT carrega só id, email e role, sem vínculo com customer | CODIGO | src/middlewares/auth.middleware.ts |
| PRD-RES-03 | docs/PRD.md | Restrição | Filtro de status aceita apenas valores do enum OrderStatus | CODIGO | prisma/schema.prisma |
| PRD-RES-04 | docs/PRD.md | Restrição | Criação do pedido ocorre em OrderService.create e não dispara webhook | CODIGO | src/modules/orders/order.service.ts |
| PRD-RES-05 | docs/PRD.md | Restrição | Endpoints ficam sob o prefixo /api/v1 | CODIGO | src/app.ts |
| PRD-RES-06 | docs/PRD.md | Restrição | Listagem segue o formato paginado padrão da API | CODIGO | src/shared/http/response.ts |
| PRD-RES-07 | docs/PRD.md | Restrição | Transição recusada (estado inválido ou estoque) desfaz a transação sem evento | CODIGO | src/modules/orders/order.status.ts |
| PRD-NFR-01 | docs/PRD.md | Requisito Não Funcional | Timeout de 10 segundos na chamada ao cliente | TRANSCRICAO | [09:42] Diego |
| PRD-NFR-02 | docs/PRD.md | Requisito Não Funcional | Polling de 2 segundos define a latência mínima no pior caso | TRANSCRICAO | [09:10] Larissa |
| PRD-NFR-03 | docs/PRD.md | Requisito Não Funcional | Worker em processo separado para reinícios da API não pararem o envio | TRANSCRICAO | [09:11] Diego |
| PRD-NFR-04 | docs/PRD.md | Requisito Não Funcional | Assinatura HMAC-SHA256 do corpo no header X-Signature | TRANSCRICAO | [09:20] Sofia |
| PRD-NFR-05 | docs/PRD.md | Requisito Não Funcional | Secret única por endpoint, nunca global | TRANSCRICAO | [09:21] Sofia |
| PRD-NFR-06 | docs/PRD.md | Requisito Não Funcional | TLS obrigatório, somente URLs https | TRANSCRICAO | [09:23] Sofia |
| PRD-NFR-07 | docs/PRD.md | Requisito Não Funcional | Replay de DLQ exige role ADMIN reaproveitando requireRole | TRANSCRICAO | [09:36] Larissa |
| PRD-NFR-08 | docs/PRD.md | Requisito Não Funcional | Header X-Timestamp para o cliente detectar replay attack | TRANSCRICAO | [09:44] Diego |
| PRD-NFR-09 | docs/PRD.md | Requisito Não Funcional | Limite de 64KB no payload, com erro se ultrapassar | TRANSCRICAO | [09:24] Larissa |
| PRD-NFR-10 | docs/PRD.md | Requisito Não Funcional | Logs estruturados com o Pino já usado no projeto | TRANSCRICAO | [09:29] Bruno |
| PRD-NFR-11 | docs/PRD.md | Requisito Não Funcional | Entrega at-least-once com X-Event-Id para deduplicação | TRANSCRICAO | [09:25] Diego |
| PRD-NFR-12 | docs/PRD.md | Requisito Não Funcional | Payload gravado como snapshot no momento da mudança | TRANSCRICAO | [09:52] Larissa |
| PRD-NFR-13 | docs/PRD.md | Requisito Não Funcional | Ordering garantida só por order_id com um único worker | TRANSCRICAO | [09:13] Larissa |
| PRD-NFR-14 | docs/PRD.md | Requisito Não Funcional | Payload JSON enxuto, sem os itens do pedido | TRANSCRICAO | [09:43] Diego |
| PRD-NFR-15 | docs/PRD.md | Requisito Não Funcional | Identificadores UUID, como no restante do projeto | TRANSCRICAO | [09:51] Larissa |
| PRD-NFR-16 | docs/PRD.md | Requisito Não Funcional | Log de auditoria de quem executou o replay | TRANSCRICAO | [09:36] Sofia |
| PRD-NFR-17 | docs/PRD.md | Requisito Não Funcional | CRUD de configuração aceita qualquer role autenticada nesta fase | TRANSCRICAO | [09:37] Sofia |
| PRD-NFR-18 | docs/PRD.md | Requisito Não Funcional | Redaction do logger cobre campos sensíveis, sem campo de secret | CODIGO | src/shared/logger/index.ts |
| PRD-NFR-19 | docs/PRD.md | Requisito Não Funcional | Requisições já recebem requestId e tempo de resposta no log | CODIGO | src/middlewares/request-logger.middleware.ts |
| PRD-DEC-01 | docs/PRD.md | Decisão | Padrão outbox no MySQL existente | TRANSCRICAO | [09:08] Larissa |
| PRD-DEC-02 | docs/PRD.md | Decisão | Worker em processo separado com polling de 2 segundos | TRANSCRICAO | [09:10] Larissa |
| PRD-DEC-03 | docs/PRD.md | Decisão | Worker único, com ordering só por order_id | TRANSCRICAO | [09:12] Diego |
| PRD-DEC-04 | docs/PRD.md | Decisão | 5 tentativas com backoff 1m, 5m, 30m, 2h, 12h e DLQ separada | TRANSCRICAO | [09:17] Larissa |
| PRD-DEC-05 | docs/PRD.md | Decisão | At-least-once com X-Event-Id em vez de exactly-once | TRANSCRICAO | [09:26] Larissa |
| PRD-DEC-06 | docs/PRD.md | Decisão | HMAC-SHA256 com secret por endpoint e rotação de 24 horas | TRANSCRICAO | [09:22] Sofia |
| PRD-DEC-07 | docs/PRD.md | Decisão | Payload como snapshot na inserção da outbox | TRANSCRICAO | [09:52] Bruno |
| PRD-DEC-08 | docs/PRD.md | Decisão | Reuso máximo dos padrões existentes do projeto | TRANSCRICAO | [09:30] Larissa |
| PRD-DEP-01 | docs/PRD.md | Dependência | Revisão de segurança de HMAC e secret antes do deploy | TRANSCRICAO | [09:46] Sofia |
| PRD-DEP-02 | docs/PRD.md | Dependência | Documentação da integração no portal de desenvolvedor | TRANSCRICAO | [09:26] Marcos |
| PRD-DEP-03 | docs/PRD.md | Dependência | Alinhamento de prazo e expectativas com os clientes B2B | TRANSCRICAO | [09:47] Marcos |
| PRD-DEP-04 | docs/PRD.md | Dependência | Alterar changeStatus para chamar publishWebhookEvent com o tx | TRANSCRICAO | [09:41] Bruno |
| PRD-DEP-05 | docs/PRD.md | Dependência | Nova entry point de worker e script npm run worker | TRANSCRICAO | [09:11] Larissa |
| PRD-RISK-01 | docs/PRD.md | Risco | Vazamento da secret de um cliente | TRANSCRICAO | [09:22] Diego |
| PRD-RISK-02 | docs/PRD.md | Risco | Indisponibilidade prolongada do endpoint do cliente | TRANSCRICAO | [09:16] Diego |
| PRD-RISK-03 | docs/PRD.md | Risco | Entregas duplicadas transferem a deduplicação ao cliente | TRANSCRICAO | [09:25] Sofia |
| PRD-RISK-04 | docs/PRD.md | Risco | Crescimento da outbox degradando o worker | TRANSCRICAO | [09:07] Bruno |
| PRD-RISK-05 | docs/PRD.md | Risco | Perda de ordering ao escalar para múltiplos workers | TRANSCRICAO | [09:12] Diego |
| PRD-RISK-06 | docs/PRD.md | Risco | Qualquer usuário autenticado gerencia webhooks de qualquer cliente | CODIGO | prisma/schema.prisma |
| PRD-CA-01 | docs/PRD.md | Critério de Aceite | Evento inserido na outbox na mesma transação quando há webhook interessado | TRANSCRICAO | [09:06] Diego |
| PRD-CA-02 | docs/PRD.md | Critério de Aceite | Falha na outbox desfaz a mudança de status | TRANSCRICAO | [09:41] Diego |
| PRD-CA-03 | docs/PRD.md | Critério de Aceite | Status não filtrado por nenhum webhook não insere linha | TRANSCRICAO | [09:34] Bruno |
| PRD-CA-04 | docs/PRD.md | Critério de Aceite | Entrega em menos de 10 segundos em condições normais | TRANSCRICAO | [09:09] Diego |
| PRD-CA-05 | docs/PRD.md | Critério de Aceite | Toda requisição leva X-Event-Id, X-Signature, X-Timestamp, X-Webhook-Id e Content-Type | TRANSCRICAO | [09:44] Diego |
| PRD-CA-06 | docs/PRD.md | Critério de Aceite | URL http é recusada com WEBHOOK_INVALID_URL | TRANSCRICAO | [09:28] Bruno |
| PRD-CA-07 | docs/PRD.md | Critério de Aceite | Cliente que não responde em 10 segundos entra em retry | TRANSCRICAO | [09:42] Diego |
| PRD-CA-08 | docs/PRD.md | Critério de Aceite | Após as tentativas o evento vai para webhook_dead_letter com motivo e timestamp | TRANSCRICAO | [09:18] Diego |
| PRD-CA-09 | docs/PRD.md | Critério de Aceite | Replay só para ADMIN e com log de quem executou | TRANSCRICAO | [09:36] Sofia |
| PRD-CA-10 | docs/PRD.md | Critério de Aceite | Histórico retorna os últimos 100 envios | TRANSCRICAO | [09:34] Marcos |
| PRD-CA-11 | docs/PRD.md | Critério de Aceite | Secret anterior aceita por 24 horas após a rotação | TRANSCRICAO | [09:21] Sofia |
| PRD-CA-12 | docs/PRD.md | Critério de Aceite | Payload acima de 64KB não é enviado e gera erro | TRANSCRICAO | [09:23] Sofia |
| PRD-CA-13 | docs/PRD.md | Critério de Aceite | Erros do módulo usam AppError com prefixo WEBHOOK_ | TRANSCRICAO | [09:29] Larissa |
| PRD-TST-01 | docs/PRD.md | Teste | Testes de integração no padrão Vitest e Supertest com MySQL real | CODIGO | tests/orders.test.ts |
| PRD-TST-02 | docs/PRD.md | Teste | Testes ponta a ponta da integração com o order.service | TRANSCRICAO | [09:46] Larissa |
| PRD-TST-03 | docs/PRD.md | Teste | Setup de testes limpando as novas tabelas | CODIGO | tests/setup.ts |
| RFC-META-01 | docs/RFC.md | Metadado | Autoria da Larissa, que abre o doc de design da feature | TRANSCRICAO | [09:50] Larissa |
| RFC-CTX-01 | docs/RFC.md | Problema | Pedido formal de três clientes B2B para notificação em tempo real | TRANSCRICAO | [09:00] Marcos |
| RFC-CTX-02 | docs/RFC.md | Restrição | Tempo real significa menos de 10 segundos | TRANSCRICAO | [09:02] Marcos |
| RFC-CTX-03 | docs/RFC.md | Restrição | Webhooks só de saída | TRANSCRICAO | [09:02] Sofia |
| RFC-CTX-04 | docs/RFC.md | Contexto | changeStatus roda numa transação com estoque, pedido e histórico | CODIGO | src/modules/orders/order.service.ts |
| RFC-CTX-05 | docs/RFC.md | Contexto | Aplicação sem broker; docker-compose sobe apenas o MySQL | CODIGO | docker-compose.yml |
| RFC-CTX-06 | docs/RFC.md | Restrição | HTTP na transação trava outros pedidos e não justifica rollback | TRANSCRICAO | [09:04] Bruno |
| RFC-PROP-01 | docs/RFC.md | Proposta | Registro do evento via publishWebhookEvent recebendo o tx | TRANSCRICAO | [09:41] Bruno |
| RFC-PROP-02 | docs/RFC.md | Proposta | Entrega por worker separado, polling de 2 segundos e timeout de 10 segundos | TRANSCRICAO | [09:09] Diego |
| RFC-PROP-03 | docs/RFC.md | Proposta | Falhas com retry, DLQ e replay auditado | TRANSCRICAO | [09:18] Diego |
| RFC-PROP-04 | docs/RFC.md | Proposta | Novo módulo src/modules/webhooks no padrão do projeto | TRANSCRICAO | [09:27] Bruno |
| RFC-PROP-05 | docs/RFC.md | Proposta | Fluxo inicia em PATCH /api/v1/orders/:id/status | CODIGO | src/modules/orders/order.routes.ts |
| RFC-FORA-01 | docs/RFC.md | Fora de Escopo | Aviso por email de falhas adiado | TRANSCRICAO | [09:37] Larissa |
| RFC-FORA-02 | docs/RFC.md | Fora de Escopo | Dashboard visual é projeto do frontend | TRANSCRICAO | [09:40] Larissa |
| RFC-FORA-03 | docs/RFC.md | Fora de Escopo | Webhooks de entrada | TRANSCRICAO | [09:02] Marcos |
| RFC-ALT-01 | docs/RFC.md | Alternativa Descartada | Disparo síncrono em changeStatus, descartado por acoplar a sistemas externos | TRANSCRICAO | [09:04] Bruno |
| RFC-ALT-02 | docs/RFC.md | Alternativa Descartada | Fila dedicada como Redis Streams, descartada por exigir infraestrutura nova | TRANSCRICAO | [09:07] Larissa |
| RFC-ALT-03 | docs/RFC.md | Alternativa Descartada | Trigger de banco, descartada porque o MySQL não notifica processo externo | TRANSCRICAO | [09:09] Diego |
| RFC-ALT-04 | docs/RFC.md | Alternativa Descartada | Worker no processo da API, descartado porque reinício da API o derruba | TRANSCRICAO | [09:11] Diego |
| RFC-ALT-05 | docs/RFC.md | Alternativa Descartada | Secret global, descartada porque um vazamento compromete todos | TRANSCRICAO | [09:21] Sofia |
| RFC-ALT-06 | docs/RFC.md | Alternativa Descartada | Exactly-once, descartada por exigir coordenação entre os dois lados | TRANSCRICAO | [09:25] Diego |
| RFC-QA-01 | docs/RFC.md | Questão em Aberto | Rate limiting de envio por cliente | TRANSCRICAO | [09:38] Diego |
| RFC-QA-02 | docs/RFC.md | Questão em Aberto | Escala para mais de um worker | TRANSCRICAO | [09:13] Diego |
| RFC-QA-03 | docs/RFC.md | Questão em Aberto | Endurecer a autorização do cadastro de webhooks | TRANSCRICAO | [09:37] Sofia |
| RFC-QA-04 | docs/RFC.md | Questão em Aberto | Aviso proativo ao cliente depois de medir o impacto | TRANSCRICAO | [09:37] Larissa |
| RFC-QA-05 | docs/RFC.md | Questão em Aberto | Arquivamento da outbox fora do escopo | TRANSCRICAO | [09:08] Diego |
| RFC-QA-06 | docs/RFC.md | Questão em Aberto | Se o envio original conta entre as 5 tentativas (questão da análise, derivada da fala) | TRANSCRICAO | [09:17] Diego |
| RFC-QA-07 | docs/RFC.md | Questão em Aberto | Se o replay mantém o X-Event-Id original (questão da análise, derivada da fala) | TRANSCRICAO | [09:18] Diego |
| RFC-QA-08 | docs/RFC.md | Questão em Aberto | Como assinar durante as 24 horas de duas secrets (questão da análise, derivada da fala) | TRANSCRICAO | [09:21] Sofia |
| RFC-QA-09 | docs/RFC.md | Questão em Aberto | Payload acima de 64KB dentro da transação (questão da análise, derivada da fala) | TRANSCRICAO | [09:24] Larissa |
| RFC-QA-10 | docs/RFC.md | Questão em Aberto | Retry pode inverter a ordem de entrega de um pedido (questão da análise, derivada da fala) | TRANSCRICAO | [09:12] Diego |
| RFC-IMP-01 | docs/RFC.md | Impacto | changeStatus grava o evento dentro da transação | CODIGO | src/modules/orders/order.service.ts |
| RFC-IMP-02 | docs/RFC.md | Impacto | Novo processo de worker com script próprio | CODIGO | package.json |
| RFC-IMP-03 | docs/RFC.md | Impacto | Tabelas novas no MySQL | CODIGO | prisma/schema.prisma |
| RFC-IMP-04 | docs/RFC.md | Impacto | Rotas novas registradas no roteador da API | CODIGO | src/routes/index.ts |
| RFC-IMP-05 | docs/RFC.md | Impacto | Clientes validam assinatura e deduplicam, documentado no portal | TRANSCRICAO | [09:26] Marcos |
| RFC-IMP-06 | docs/RFC.md | Impacto | Estimativa de três sprints | TRANSCRICAO | [09:46] Larissa |
| RFC-IMP-07 | docs/RFC.md | Impacto | Dois dias úteis de revisão de segurança | TRANSCRICAO | [09:46] Sofia |
| RFC-RISK-01 | docs/RFC.md | Risco | Vazamento de secret, como já ocorreu antes | TRANSCRICAO | [09:22] Diego |
| RFC-RISK-02 | docs/RFC.md | Risco | Endpoint do cliente fora do ar por horas | TRANSCRICAO | [09:16] Diego |
| RFC-RISK-03 | docs/RFC.md | Risco | Cliente processa o mesmo evento duas vezes | TRANSCRICAO | [09:25] Sofia |
| RFC-RISK-04 | docs/RFC.md | Risco | Outbox cresce e deixa o worker lento | TRANSCRICAO | [09:07] Bruno |
| RFC-RISK-05 | docs/RFC.md | Risco | Ordem de entrega quebrada por retry ou por escala | TRANSCRICAO | [09:12] Diego |
| RFC-RISK-06 | docs/RFC.md | Risco | Operador altera webhooks de outro cliente | TRANSCRICAO | [09:37] Sofia |
| ADR-001 | docs/adrs/ADR-001-outbox-no-mysql.md | Decisão | Padrão outbox no MySQL na mesma transação de changeStatus | TRANSCRICAO | [09:08] Larissa |
| ADR-001-CTX-01 | docs/adrs/ADR-001-outbox-no-mysql.md | Contexto | changeStatus executa validação, estoque, update e histórico numa transação | CODIGO | src/modules/orders/order.service.ts |
| ADR-001-ALT-01 | docs/adrs/ADR-001-outbox-no-mysql.md | Alternativa Descartada | Disparo síncrono dentro de changeStatus | TRANSCRICAO | [09:06] Diego |
| ADR-001-ALT-02 | docs/adrs/ADR-001-outbox-no-mysql.md | Alternativa Descartada | Fila dedicada como Redis Streams | TRANSCRICAO | [09:07] Diego |
| ADR-001-ALT-03 | docs/adrs/ADR-001-outbox-no-mysql.md | Alternativa Descartada | Injetar repositório de webhooks no OrderService | TRANSCRICAO | [09:41] Diego |
| ADR-001-TO-01 | docs/adrs/ADR-001-outbox-no-mysql.md | Trade-off | Tabela cresce no banco principal e precisará de arquivamento | TRANSCRICAO | [09:08] Diego |
| ADR-002 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Decisão | Worker em processo separado com polling de 2 segundos | TRANSCRICAO | [09:10] Larissa |
| ADR-002-CTX-01 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Contexto | A aplicação tem hoje uma única entry point HTTP | CODIGO | src/server.ts |
| ADR-002-ALT-01 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Alternativa Descartada | Trigger de banco para reagir a novos eventos | TRANSCRICAO | [09:09] Bruno |
| ADR-002-ALT-02 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Alternativa Descartada | Worker dentro do processo da API | TRANSCRICAO | [09:11] Diego |
| ADR-002-RES-01 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Restrição | PrismaClient próprio no worker, mesma DATABASE_URL | TRANSCRICAO | [09:30] Bruno |
| ADR-002-TO-01 | docs/adrs/ADR-002-worker-em-processo-separado-com-polling.md | Trade-off | Erros do worker não passam pelo errorMiddleware | CODIGO | src/middlewares/error.middleware.ts |
| ADR-003 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Decisão | 5 tentativas com backoff 1m, 5m, 30m, 2h e 12h | TRANSCRICAO | [09:17] Larissa |
| ADR-003-ALT-01 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Alternativa Descartada | Retry indefinido com backoff | TRANSCRICAO | [09:15] Diego |
| ADR-003-ALT-02 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Alternativa Descartada | Apenas 3 tentativas | TRANSCRICAO | [09:16] Bruno |
| ADR-003-ALT-03 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Alternativa Descartada | Marcar como falha na própria outbox | TRANSCRICAO | [09:17] Larissa |
| ADR-003-DEC-01 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Decisão | DLQ em tabela webhook_dead_letter separada | TRANSCRICAO | [09:18] Diego |
| ADR-003-DEC-02 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Decisão | Replay exige ADMIN via requireRole existente | CODIGO | src/middlewares/auth.middleware.ts |
| ADR-003-TO-01 | docs/adrs/ADR-003-retry-com-backoff-exponencial-e-dlq.md | Trade-off | Cliente não é avisado proativamente, email adiado | TRANSCRICAO | [09:37] Larissa |
| ADR-004 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Decisão | HMAC-SHA256, secret por endpoint e rotação com grace period de 24h | TRANSCRICAO | [09:22] Sofia |
| ADR-004-CTX-01 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Contexto | Autenticação atual é só de entrada, com JWT_SECRET global | CODIGO | src/config/env.ts |
| ADR-004-ALT-01 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Alternativa Descartada | Secret global da plataforma | TRANSCRICAO | [09:21] Sofia |
| ADR-004-RES-01 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Restrição | URL https validada no schema Zod | TRANSCRICAO | [09:23] Sofia |
| ADR-004-TO-01 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Trade-off | Secret precisa ser recuperável, diferente do passwordHash com bcrypt | CODIGO | src/modules/users/user.service.ts |
| ADR-004-TO-02 | docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Trade-off | Redaction do logger não cobre campo de secret | CODIGO | src/shared/logger/index.ts |
| ADR-005 | docs/adrs/ADR-005-entrega-at-least-once-com-x-event-id.md | Decisão | At-least-once com deduplicação por X-Event-Id | TRANSCRICAO | [09:26] Larissa |
| ADR-005-ALT-01 | docs/adrs/ADR-005-entrega-at-least-once-com-x-event-id.md | Alternativa Descartada | Garantia exactly-once | TRANSCRICAO | [09:25] Diego |
| ADR-005-TO-01 | docs/adrs/ADR-005-entrega-at-least-once-com-x-event-id.md | Trade-off | Responsabilidade de deduplicar transferida ao cliente | TRANSCRICAO | [09:25] Sofia |
| ADR-006 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Decisão | Reuso máximo dos padrões existentes, sem bibliotecas novas | TRANSCRICAO | [09:30] Larissa |
| ADR-006-CTX-01 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Contexto | Erros de negócio estendem AppError | CODIGO | src/shared/errors/app-error.ts |
| ADR-006-CTX-02 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Contexto | Módulos registrados no roteador da API | CODIGO | src/routes/index.ts |
| ADR-006-ALT-01 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Alternativa Descartada | Id auto incremental na outbox | TRANSCRICAO | [09:51] Diego |
| ADR-006-ALT-02 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Alternativa Descartada | Ferramentas e estrutura próprias para o módulo | TRANSCRICAO | [09:29] Bruno |
| ADR-006-DEC-01 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Decisão | Códigos de erro com prefixo WEBHOOK_ | TRANSCRICAO | [09:29] Larissa |
| ADR-006-TO-01 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Trade-off | NotFoundError sempre gera NOT_FOUND, exigindo classes próprias | CODIGO | src/shared/errors/http-errors.ts |
| ADR-006-TO-02 | docs/adrs/ADR-006-reuso-dos-padroes-existentes-do-projeto.md | Trade-off | validate converte falhas Zod em VALIDATION_ERROR | CODIGO | src/middlewares/validate.middleware.ts |
| ADR-007 | docs/adrs/ADR-007-payload-como-snapshot-na-insercao.md | Decisão | Payload renderizado como snapshot na inserção | TRANSCRICAO | [09:52] Bruno |
| ADR-007-ALT-01 | docs/adrs/ADR-007-payload-como-snapshot-na-insercao.md | Alternativa Descartada | Guardar só order_id e renderizar no envio | TRANSCRICAO | [09:52] Larissa |
| ADR-007-CTX-01 | docs/adrs/ADR-007-payload-como-snapshot-na-insercao.md | Contexto | Campos do payload sem itens do pedido | TRANSCRICAO | [09:43] Diego |
| ADR-007-CTX-02 | docs/adrs/ADR-007-payload-como-snapshot-na-insercao.md | Contexto | Campos orderNumber, customerId e totalCents existem no model Order | CODIGO | prisma/schema.prisma |
| ADR-008 | docs/adrs/ADR-008-worker-unico-com-ordering-por-order-id.md | Decisão | Worker único com ordering só por order_id | TRANSCRICAO | [09:13] Larissa |
| ADR-008-CTX-01 | docs/adrs/ADR-008-worker-unico-com-ordering-por-order-id.md | Contexto | Máquina de estados permite transições rápidas em sequência | CODIGO | src/modules/orders/order.status.ts |
| ADR-008-ALT-01 | docs/adrs/ADR-008-worker-unico-com-ordering-por-order-id.md | Alternativa Descartada | Múltiplos workers com particionamento por order_id ou lock pessimista | TRANSCRICAO | [09:13] Diego |
| ADR-008-RES-01 | docs/adrs/ADR-008-worker-unico-com-ordering-por-order-id.md | Restrição | Clientes não pediram ordering global | TRANSCRICAO | [09:14] Marcos |
| FDD-OBJ-01 | docs/FDD.md | Objetivo | Entrega em menos de 10 segundos após o commit | TRANSCRICAO | [09:02] Marcos |
| FDD-OBJ-02 | docs/FDD.md | Objetivo | Atomicidade entre mudança de status e evento | TRANSCRICAO | [09:06] Diego |
| FDD-OBJ-03 | docs/FDD.md | Objetivo | Nenhum evento perdido em silêncio, entregue ou na DLQ | TRANSCRICAO | [09:18] Diego |
| FDD-OBJ-04 | docs/FDD.md | Objetivo | Isolar a API de clientes lentos | TRANSCRICAO | [09:11] Diego |
| FDD-OBJ-05 | docs/FDD.md | Objetivo | Nenhuma dependência nova no package.json | TRANSCRICAO | [09:29] Bruno |
| FDD-EXC-01 | docs/FDD.md | Fora de Escopo | Evento para o status inicial PENDING | CODIGO | src/modules/orders/order.service.ts |
| FDD-EXC-02 | docs/FDD.md | Fora de Escopo | Endurecimento da autorização do CRUD | TRANSCRICAO | [09:37] Sofia |
| FDD-EXC-03 | docs/FDD.md | Fora de Escopo | Email, dashboard, rate limiting, múltiplos workers e arquivamento | TRANSCRICAO | [09:39] Larissa |
| FDD-FLX-01 | docs/FDD.md | Fluxo | Cadastro com regra https no schema Zod, aplicada no service para emitir WEBHOOK_INVALID_URL | TRANSCRICAO | [09:23] Sofia |
| FDD-FLX-02 | docs/FDD.md | Fluxo | Criação do evento na outbox dentro de changeStatus | TRANSCRICAO | [09:41] Bruno |
| FDD-FLX-03 | docs/FDD.md | Fluxo | Worker busca pendentes em lote pequeno por ordem de created_at | TRANSCRICAO | [09:08] Diego |
| FDD-FLX-04 | docs/FDD.md | Fluxo | Retry com progressão 1m, 5m, 30m, 2h, 12h | TRANSCRICAO | [09:17] Diego |
| FDD-FLX-05 | docs/FDD.md | Fluxo | Evento esgotado vai para webhook_dead_letter com motivo | TRANSCRICAO | [09:18] Diego |
| FDD-FLX-06 | docs/FDD.md | Fluxo | Replay por ADMIN com auditoria | TRANSCRICAO | [09:36] Larissa |
| FDD-FLX-07 | docs/FDD.md | Fluxo | Rotação com secret anterior válida por 24 horas | TRANSCRICAO | [09:21] Sofia |
| FDD-CONTRATO-01 | docs/FDD.md | Contrato | POST /api/v1/webhooks cria webhook e devolve a secret | TRANSCRICAO | [09:31] Marcos |
| FDD-CONTRATO-02 | docs/FDD.md | Contrato | GET /api/v1/webhooks lista webhooks de um customer | TRANSCRICAO | [09:33] Bruno |
| FDD-CONTRATO-03 | docs/FDD.md | Contrato | PATCH /api/v1/webhooks/{id} altera URL, status e estado ativo | TRANSCRICAO | [09:33] Bruno |
| FDD-CONTRATO-04 | docs/FDD.md | Contrato | DELETE /api/v1/webhooks/{id} remove o webhook | TRANSCRICAO | [09:33] Bruno |
| FDD-CONTRATO-05 | docs/FDD.md | Contrato | Endpoint de rotação de secret pela API | TRANSCRICAO | [09:21] Sofia |
| FDD-CONTRATO-06 | docs/FDD.md | Contrato | GET /api/v1/webhooks/{id}/deliveries com histórico | TRANSCRICAO | [09:34] Marcos |
| FDD-CONTRATO-07 | docs/FDD.md | Contrato | POST /api/v1/admin/webhooks/dead-letter/{id}/replay | TRANSCRICAO | [09:35] Diego |
| FDD-CONTRATO-08 | docs/FDD.md | Contrato | Headers X-Event-Id, X-Signature, X-Timestamp e Content-Type na requisição ao cliente | TRANSCRICAO | [09:44] Diego |
| FDD-CONTRATO-09 | docs/FDD.md | Contrato | Header X-Webhook-Id | TRANSCRICAO | [09:44] Sofia |
| FDD-CONTRATO-10 | docs/FDD.md | Contrato | Corpo com event_id, event_type, timestamp, order_id, order_number, status, customer_id e total_cents | TRANSCRICAO | [09:43] Diego |
| FDD-CONTRATO-11 | docs/FDD.md | Contrato | customerId no body do cadastro | TRANSCRICAO | [09:32] Larissa |
| FDD-CONTRATO-12 | docs/FDD.md | Contrato | Formato de erro JSON com code, message e details | CODIGO | src/middlewares/error.middleware.ts |
| FDD-CONTRATO-13 | docs/FDD.md | Contrato | order_number no formato ORD-000123 | CODIGO | src/modules/orders/order.service.ts |
| FDD-CONTRATO-14 | docs/FDD.md | Contrato | Listagens paginadas com pageSize máximo de 100 | CODIGO | src/modules/orders/order.schemas.ts |
| FDD-DADOS-01 | docs/FDD.md | Modelo de Dados | Tabela webhook_outbox | TRANSCRICAO | [09:06] Diego |
| FDD-DADOS-02 | docs/FDD.md | Modelo de Dados | Status pendente, processando, falhou e entregue com índices em status e created_at | TRANSCRICAO | [09:08] Diego |
| FDD-DADOS-03 | docs/FDD.md | Modelo de Dados | Configuração com url, secret, customer_id e estado ativo | TRANSCRICAO | [09:21] Bruno |
| FDD-DADOS-04 | docs/FDD.md | Modelo de Dados | Tabela webhook_dead_letter com payload, motivo e timestamp | TRANSCRICAO | [09:18] Diego |
| FDD-DADOS-05 | docs/FDD.md | Modelo de Dados | Ids UUID em Char(36), campos camelCase e statuses em Json | CODIGO | prisma/schema.prisma |
| FDD-DADOS-06 | docs/FDD.md | Restrição | Sem FK para orders, pois pedidos CANCELLED podem ser apagados | CODIGO | src/modules/orders/order.service.ts |
| FDD-DADOS-07 | docs/FDD.md | Configuração | Variáveis com z.coerce.number e default, como PORT | CODIGO | src/config/env.ts |
| FDD-DADOS-08 | docs/FDD.md | Configuração | Script npm run worker | TRANSCRICAO | [09:11] Larissa |
| FDD-DADOS-09 | docs/FDD.md | Configuração | Build já compila src/**/*.ts, incluindo o worker | CODIGO | tsconfig.build.json |
| FDD-ERRO-01 | docs/FDD.md | Erro | WEBHOOK_NOT_FOUND para webhook ou item da DLQ inexistente | TRANSCRICAO | [09:28] Bruno |
| FDD-ERRO-02 | docs/FDD.md | Erro | WEBHOOK_INVALID_URL para URL inválida ou sem https | TRANSCRICAO | [09:23] Sofia |
| FDD-ERRO-03 | docs/FDD.md | Erro | WEBHOOK_SECRET_REQUIRED citado como código do módulo | TRANSCRICAO | [09:28] Bruno |
| FDD-ERRO-04 | docs/FDD.md | Erro | Regra de erro para payload acima de 64KB | TRANSCRICAO | [09:24] Larissa |
| FDD-ERRO-05 | docs/FDD.md | Erro | Regra de falha para cliente que não responde em 10 segundos | TRANSCRICAO | [09:42] Diego |
| FDD-ERRO-06 | docs/FDD.md | Erro | Regra de falha permanente após esgotar tentativas | TRANSCRICAO | [09:15] Diego |
| FDD-ERRO-07 | docs/FDD.md | Erro | Classes de erro no padrão de InsufficientStockError | CODIGO | src/shared/errors/http-errors.ts |
| FDD-ERRO-08 | docs/FDD.md | Erro | Reuso de VALIDATION_ERROR do validate middleware | CODIGO | src/middlewares/validate.middleware.ts |
| FDD-ERRO-09 | docs/FDD.md | Erro | Reuso de FORBIDDEN e UNAUTHORIZED do auth middleware | CODIGO | src/middlewares/auth.middleware.ts |
| FDD-RES-01 | docs/FDD.md | Resiliência | Timeout de 10 segundos por chamada | TRANSCRICAO | [09:42] Diego |
| FDD-RES-02 | docs/FDD.md | Resiliência | Fallback do cliente via GET /orders/:id | TRANSCRICAO | [09:43] Diego |
| FDD-RES-03 | docs/FDD.md | Resiliência | Reenvio após queda aceito pela garantia at-least-once | TRANSCRICAO | [09:24] Diego |
| FDD-RES-04 | docs/FDD.md | Resiliência | Encerramento gracioso com SIGINT, SIGTERM e prisma.$disconnect | CODIGO | src/server.ts |
| FDD-OBS-01 | docs/FDD.md | Observabilidade | Logs com o Pino já configurado | TRANSCRICAO | [09:29] Bruno |
| FDD-OBS-02 | docs/FDD.md | Observabilidade | Log de auditoria do replay com o usuário | TRANSCRICAO | [09:36] Sofia |
| FDD-OBS-03 | docs/FDD.md | Observabilidade | Incluir secret na redaction do logger | CODIGO | src/shared/logger/index.ts |
| FDD-OBS-04 | docs/FDD.md | Observabilidade | requestId do request logger usado na correlação | CODIGO | src/middlewares/request-logger.middleware.ts |
| FDD-OBS-05 | docs/FDD.md | Observabilidade | eventId no header X-Event-Id correlaciona até o cliente | TRANSCRICAO | [09:25] Diego |
| FDD-DEP-01 | docs/FDD.md | Dependência | Node 20 ou superior, com fetch e node:crypto nativos | CODIGO | package.json |
| FDD-DEP-02 | docs/FDD.md | Dependência | MySQL 8.0 | CODIGO | docker-compose.yml |
| FDD-DEP-03 | docs/FDD.md | Dependência | Clientes implementam verificação e deduplicação | TRANSCRICAO | [09:26] Marcos |
| FDD-INT-01 | docs/FDD.md | Integração | changeStatus chama publishWebhookEvent após gravar o histórico | CODIGO | src/modules/orders/order.service.ts |
| FDD-INT-02 | docs/FDD.md | Integração | Máquina de estados define os status filtráveis, sem alteração | CODIGO | src/modules/orders/order.status.ts |
| FDD-INT-03 | docs/FDD.md | Integração | Exportar as novas classes de erro | CODIGO | src/shared/errors/index.ts |
| FDD-INT-04 | docs/FDD.md | Integração | errorMiddleware sem alteração, já trata AppError | TRANSCRICAO | [09:29] Bruno |
| FDD-INT-05 | docs/FDD.md | Integração | requireRole('ADMIN') no replay, como na rota de usuários | CODIGO | src/modules/users/user.routes.ts |
| FDD-INT-06 | docs/FDD.md | Integração | Montar repository, service e controller em buildControllers | CODIGO | src/app.ts |
| FDD-INT-07 | docs/FDD.md | Integração | Worker usa o prisma do módulo de banco em processo próprio | CODIGO | src/config/database.ts |
| FDD-INT-08 | docs/FDD.md | Integração | Lógica do worker em webhook.worker.ts no módulo | TRANSCRICAO | [09:28] Bruno |
| FDD-INT-09 | docs/FDD.md | Integração | Factories de teste ganham webhook | CODIGO | tests/helpers/factories.ts |
| FDD-CA-01 | docs/FDD.md | Critério de Aceite | Falha forçada em publishWebhookEvent desfaz status, histórico e estoque | TRANSCRICAO | [09:40] Bruno |
| FDD-CA-02 | docs/FDD.md | Critério de Aceite | Entrega em menos de 10 segundos com cliente respondendo 200 | TRANSCRICAO | [09:02] Marcos |
| FDD-CA-03 | docs/FDD.md | Critério de Aceite | Corpo sem itens do pedido | TRANSCRICAO | [09:43] Diego |
| FDD-CA-04 | docs/FDD.md | Critério de Aceite | Retries respeitam a progressão decidida | TRANSCRICAO | [09:17] Diego |
| FDD-CA-05 | docs/FDD.md | Critério de Aceite | OPERATOR recebe 403 no replay | TRANSCRICAO | [09:36] Sofia |
| FDD-CA-06 | docs/FDD.md | Critério de Aceite | Revisão de segurança concluída antes do deploy | TRANSCRICAO | [09:46] Sofia |
| FDD-RISK-01 | docs/FDD.md | Risco | Secret guardada de forma recuperável no banco | TRANSCRICAO | [09:46] Sofia |
| FDD-RISK-02 | docs/FDD.md | Risco | Secret ou assinatura em log | TRANSCRICAO | [09:22] Diego |
| FDD-RISK-03 | docs/FDD.md | Risco | X-Timestamp fora da assinatura | TRANSCRICAO | [09:44] Diego |
| FDD-RISK-04 | docs/FDD.md | Risco | Outbox cresce sem arquivamento | TRANSCRICAO | [09:08] Diego |
| FDD-RISK-05 | docs/FDD.md | Risco | Ordem de entrega quebrada por retry | TRANSCRICAO | [09:12] Diego |
| FDD-RISK-06 | docs/FDD.md | Risco | Qualquer operador gerencia webhooks de qualquer customer | TRANSCRICAO | [09:37] Sofia |
| FDD-RISK-07 | docs/FDD.md | Risco | Cliente não deduplica | TRANSCRICAO | [09:26] Marcos |
| FDD-QA-01 | docs/FDD.md | Questão em Aberto | Contagem das tentativas | TRANSCRICAO | [09:17] Diego |
| FDD-QA-02 | docs/FDD.md | Questão em Aberto | X-Event-Id no replay | TRANSCRICAO | [09:18] Diego |
| FDD-QA-03 | docs/FDD.md | Questão em Aberto | Assinatura durante a rotação | TRANSCRICAO | [09:21] Sofia |
| FDD-QA-04 | docs/FDD.md | Questão em Aberto | Payload acima de 64KB e o rollback | TRANSCRICAO | [09:40] Bruno |
| FDD-QA-05 | docs/FDD.md | Questão em Aberto | Retry e ordem de entrega | TRANSCRICAO | [09:12] Diego |
| FDD-QA-06 | docs/FDD.md | Questão em Aberto | Remoção de webhook com eventos e histórico | TRANSCRICAO | [09:33] Bruno |
| FDD-QA-07 | docs/FDD.md | Questão em Aberto | Como o administrador encontra o id da DLQ | TRANSCRICAO | [09:35] Diego |
| FDD-QA-08 | docs/FDD.md | Questão em Aberto | X-Timestamp fora da assinatura | TRANSCRICAO | [09:22] Sofia |

## Itens sem origem

Estes itens aparecem nos documentos, mas não têm origem na transcrição nem no código. Ficam fora da tabela e precisam de validação na revisão. Todos estão marcados no próprio documento.

| Documento | Item | Motivo |
| --- | --- | --- |
| docs/adrs/ADR-004-assinatura-hmac-sha256-com-secret-por-endpoint.md | Alternativa "secret por endpoint sem rotação" | Marcada como não discutida na reunião |
| docs/FDD.md | Geração da secret com `crypto.randomBytes(32)` em hexadecimal | Proposta do FDD |
| docs/FDD.md | Secret exibida apenas na criação e na rotação | Proposta do FDD |
| docs/FDD.md | Aplicar o `webhookUrlSchema` no service, e não no `validate` middleware | Proposta do FDD; a regra https no schema Zod vem de [09:23] Sofia |
| docs/FDD.md | Filtro de endpoints por status feito em memória | Proposta do FDD |
| docs/FDD.md | Um `eventId` por linha da outbox | Proposta do FDD |
| docs/FDD.md | Tamanho de lote padrão 10 (`WEBHOOK_WORKER_BATCH_SIZE`) | Proposta do FDD; a reunião só diz "batch pequeno" |
| docs/FDD.md | Uso de `WEBHOOK_SECRET_REQUIRED` no worker | Proposta do FDD; o código foi citado na reunião sem semântica |
| docs/FDD.md | Qualquer resposta 2xx conta como sucesso | Proposta do FDD |
| docs/FDD.md | Remover a linha da outbox ao mover para a DLQ | Proposta do FDD |
| docs/FDD.md | `WEBHOOK_DEAD_LETTER_ALREADY_REPLAYED` com status 409 | Proposta do FDD |
| docs/FDD.md | Manter o item da DLQ com `replayedAt` e `replayedById` | Proposta do FDD |
| docs/FDD.md | Caminho `POST /api/v1/webhooks/{id}/secret/rotate` | Proposta do FDD |
| docs/FDD.md | Lista de status com ao menos um valor | Proposta do FDD |
| docs/FDD.md | Status 200 na resposta do replay | Proposta do FDD |
| docs/FDD.md | `X-Signature` em hexadecimal | Proposta do FDD |
| docs/FDD.md | `X-Timestamp` em ISO 8601 | Proposta do FDD |
| docs/FDD.md | Nomes `webhook_endpoints` e `webhook_deliveries`, tamanhos de coluna e índices extras | Proposta do FDD |
| docs/FDD.md | Nomes das variáveis de ambiente `WEBHOOK_*` | Proposta do FDD; os valores vêm da reunião |
| docs/FDD.md | Progressão de backoff como constante, não variável de ambiente | Proposta do FDD |
| docs/FDD.md | Script `worker:dev` | Proposta do FDD |
| docs/FDD.md | Nomes `WEBHOOK_PAYLOAD_TOO_LARGE`, `WEBHOOK_DELIVERY_TIMEOUT` e `WEBHOOK_RETRIES_EXHAUSTED` | Proposta do FDD; as regras vêm da reunião |
| docs/FDD.md | Códigos `WEBHOOK_DELIVERY_HTTP_ERROR` e `WEBHOOK_DELIVERY_NETWORK_ERROR` | Proposta do FDD |
| docs/FDD.md | Devolver para `PENDING` os eventos presos em `PROCESSING` ao iniciar o worker | Proposta do FDD |
| docs/FDD.md | Worker continua após erro de banco num ciclo | Proposta do FDD |
| docs/FDD.md | Logger filho `webhook-worker` e nomes dos eventos de log | Proposta do FDD |
| docs/FDD.md | Métricas derivadas dos campos de log | Proposta do FDD |
| docs/FDD.md | Factory de webhook e nomes de arquivos novos além dos citados na reunião | Proposta do FDD |

## Cobertura

| Documento | Itens na tabela | Itens sem origem |
| --- | --- | --- |
| docs/PRD.md | 86 | 0 |
| docs/RFC.md | 44 | 0 |
| docs/adrs/ (8 ADRs) | 44 | 1 |
| docs/FDD.md | 89 | 27 |
| **Total** | **263** | **28** |

Cobertura dos itens identificáveis: 263 de 291, ou 90,4%. Das 263 linhas, 208 (79,1%) têm Fonte `TRANSCRICAO` e 55 têm Fonte `CODIGO`. A verificação automática fica em `.claude/skills/gerar-tracker/scripts/verificar_tracker.py`.
