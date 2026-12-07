# ADR-006: Reuso dos padrões existentes do projeto no módulo de webhooks

- **Data:** 2026-12-07
- **Decisores:** Larissa (Tech Lead), Bruno (Engenheiro Pleno, Pedidos), Diego (Engenheiro Sênior, Plataforma)
- **Relacionados:** [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md)

## Status

Aceito. Decidida na reunião técnica ([09:30] Larissa: "Decisão: reuso máximo do que já existe").

## Contexto

A feature cria um módulo novo numa base de código que já tem padrões consolidados ([09:27] Bruno). No código atual:

- Cada domínio é um módulo em `src/modules/<dominio>/` com controller, service, repository, routes e schemas, como `src/modules/orders/` e `src/modules/customers/`; as rotas são registradas em `src/routes/index.ts` e as dependências montadas em `src/app.ts`.
- Os erros de negócio estendem `AppError` (`src/shared/errors/app-error.ts`), com classes específicas como `InsufficientStockError` e `InvalidStatusTransitionError` em `src/shared/errors/http-errors.ts`, cada uma com um código como `INSUFFICIENT_STOCK` ou `INVALID_STATUS_TRANSITION`.
- O `errorMiddleware` em `src/middlewares/error.middleware.ts` já converte `AppError`, `ZodError` e erros do Prisma em respostas JSON.
- A validação de entrada usa schemas Zod pelo `validate` de `src/middlewares/validate.middleware.ts`.
- O log é feito com Pino, em `src/shared/logger/index.ts`.
- A autorização por papel usa `requireRole`, em `src/middlewares/auth.middleware.ts`.
- Todos os identificadores são UUID (`prisma/schema.prisma`).

## Decisão

Reaproveitar ao máximo o que já existe, sem introduzir bibliotecas novas ([09:29] Bruno, [09:30] Larissa):

- O módulo de webhooks segue o padrão dos outros, em `src/modules/webhooks` (a criar), com controller, service, repository, routes e schemas ([09:27] Bruno).
- Erros do módulo estendem `AppError` e usam códigos com prefixo `WEBHOOK_`, como `WEBHOOK_NOT_FOUND`, `WEBHOOK_INVALID_URL` e `WEBHOOK_SECRET_REQUIRED` ([09:28] Bruno, [09:29] Larissa).
- O log usa o Pino já configurado e os erros de requisição passam pelo `errorMiddleware` existente, sem alterações nele ([09:29] Bruno).
- O replay da DLQ usa o `requireRole` existente para exigir ADMIN ([09:36] Larissa).
- Os identificadores das novas tabelas são UUID, como no resto do projeto ([09:51] Larissa).

## Alternativas Consideradas

### Identificador auto incremental na outbox
- **Descrição:** usar id numérico auto incremental na tabela de outbox ([09:51] Diego).
- **Por que foi descartada:** o projeto usa UUID em todas as tabelas, e a outbox segue o mesmo padrão ([09:51] Larissa).

### Ferramentas e estrutura próprias para o módulo
- **Descrição:** adotar novas bibliotecas (por exemplo outro logger) ou uma organização de código diferente para o módulo de webhooks.
- **Por que foi descartada:** a base já resolve logging, erros e validação, e a reunião decidiu explicitamente não trazer nada novo ([09:29] Bruno, [09:30] Larissa).

## Consequências

### Positivas
- Consistência com o restante da base, menor curva de aprendizado e revisão mais fácil ([09:30] Larissa).
- Os erros do módulo aparecem no mesmo formato JSON de toda a API sem mudar o `errorMiddleware` ([09:29] Bruno).
- Nenhuma dependência nova no `package.json`.

### Negativas
- `NotFoundError` sempre gera o código genérico `NOT_FOUND` (`src/shared/errors/http-errors.ts`). Para emitir `WEBHOOK_NOT_FOUND` é preciso criar classes específicas do módulo, como já foi feito com `InsufficientStockError`. Consequência analisada a partir do código.
- O `validate` middleware transforma toda falha de schema Zod em `VALIDATION_ERROR` (`src/middlewares/validate.middleware.ts`). Para emitir `WEBHOOK_INVALID_URL` a checagem da URL precisa ser feita fora do schema genérico ou com tratamento próprio. Consequência analisada a partir do código.
- O worker não passa pelo `errorMiddleware`, que atua só em requisições HTTP, então precisa tratar e logar seus erros diretamente, como discutido no [ADR-002](ADR-002-worker-em-processo-separado-com-polling.md).

### Trade-off
Ganha-se consistência e zero dependências novas; paga-se com as limitações atuais dessas peças, que exigem classes de erro específicas para os códigos `WEBHOOK_`.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Padrão de módulos com controller, service, repository, routes e schemas | TRANSCRICAO | [09:27] Bruno |
| Estrutura de módulo existente | CODIGO | src/modules/orders/order.service.ts |
| Registro das rotas dos módulos | CODIGO | src/routes/index.ts |
| Montagem das dependências dos módulos | CODIGO | src/app.ts |
| AppError e classes específicas com códigos | TRANSCRICAO | [09:28] Bruno |
| Classe base AppError | CODIGO | src/shared/errors/app-error.ts |
| InsufficientStockError, InvalidStatusTransitionError e NotFoundError | CODIGO | src/shared/errors/http-errors.ts |
| Prefixo WEBHOOK_ nos códigos de erro | TRANSCRICAO | [09:29] Larissa |
| Pino e error middleware sem mudanças | TRANSCRICAO | [09:29] Bruno |
| errorMiddleware trata AppError, Zod e Prisma | CODIGO | src/middlewares/error.middleware.ts |
| validate converte falhas Zod em VALIDATION_ERROR | CODIGO | src/middlewares/validate.middleware.ts |
| Logger Pino | CODIGO | src/shared/logger/index.ts |
| Decisão de reuso máximo | TRANSCRICAO | [09:30] Larissa |
| Reuso do requireRole para o replay | TRANSCRICAO | [09:36] Larissa |
| requireRole existente | CODIGO | src/middlewares/auth.middleware.ts |
| Pergunta sobre id auto incremental ou UUID | TRANSCRICAO | [09:51] Diego |
| UUID seguindo o padrão do projeto | TRANSCRICAO | [09:51] Larissa |
| Identificadores UUID em todas as tabelas | CODIGO | prisma/schema.prisma |
