# ADR-004: Assinatura HMAC-SHA256 com secret por endpoint e rotação com grace period

- **Data:** 2026-12-07
- **Decisores:** Sofia (Engenheira de Segurança), Larissa (Tech Lead), Diego (Engenheiro Sênior, Plataforma), Bruno (Engenheiro Pleno, Pedidos)
- **Relacionados:** [ADR-005](ADR-005-entrega-at-least-once-com-x-event-id.md)

## Status

Aceito. Decidida na reunião técnica ([09:22] Sofia: "Decidido: HMAC-SHA256 sobre o corpo do request, secret por endpoint, suporte a rotação com grace period de 24h").

## Contexto

Os webhooks levam dados de pedidos para endpoints fora da infraestrutura da plataforma. O cliente precisa conseguir validar que a requisição veio mesmo da plataforma e que o payload não foi adulterado no caminho ([09:19] Sofia). Já houve um cliente que vazou uma secret em log da própria aplicação ([09:22] Diego).

No código atual, a única autenticação é a de entrada: `src/middlewares/auth.middleware.ts` valida um JWT assinado com uma secret global da aplicação (`JWT_SECRET`, em `src/config/env.ts`). Não existe nenhum mecanismo de assinatura de chamadas de saída.

## Decisão

- Assinar o corpo da requisição com HMAC-SHA256 e enviar a assinatura no header `X-Signature`; o cliente verifica do lado dele ([09:20] Sofia).
- Cada endpoint de webhook tem uma secret única, nunca uma secret global da plataforma ([09:21] Sofia).
- A secret é gerada pela plataforma e devolvida na criação do webhook ([09:31] Marcos), e fica na configuração do webhook junto com url, customer_id e estado ativo ([09:21] Bruno, [09:21] Sofia).
- A secret é rotacionável por endpoint da API; depois da rotação, a secret antiga continua válida por 24 horas em paralelo e então deixa de valer ([09:21] Sofia).
- Medidas complementares decididas na mesma discussão: URL obrigatoriamente https, validada no schema Zod ([09:23] Sofia); header `X-Timestamp` para o cliente poder detectar replay attack ([09:44] Diego); header `X-Webhook-Id` para identificar o cadastro ([09:44] Sofia).
- O código de HMAC e de geração de secret passa por revisão de segurança, com pelo menos dois dias úteis, antes do deploy ([09:46] Sofia).

## Alternativas Consideradas

### Secret global da plataforma
- **Descrição:** usar uma única secret para assinar os webhooks de todos os clientes, no mesmo modelo do `JWT_SECRET` atual.
- **Por que foi descartada:** se uma secret vaza, vaza tudo ([09:21] Sofia).

### Secret por endpoint sem rotação (não discutida na reunião)
- **Descrição:** secret fixa por endpoint, trocada apenas recriando o webhook.
- **Por que foi descartada:** não atende ao caso de vazamento já ocorrido ([09:22] Diego), que exige trocar a secret sem interromper a integração; por isso a rotação com grace period entrou na decisão ([09:21] Sofia).

## Consequências

### Positivas
- O cliente consegue validar origem e integridade de cada requisição ([09:19] Sofia).
- HMAC-SHA256 é padrão de mercado, com biblioteca disponível para qualquer cliente ([09:20] Sofia).
- O vazamento de uma secret afeta apenas um endpoint ([09:21] Sofia).
- O cliente troca uma secret comprometida sem downtime, graças às 24 horas de convivência ([09:21] Sofia).

### Negativas
- Durante o grace period existem duas secrets válidas para o mesmo endpoint, o que aumenta a complexidade de gestão ([09:21] Sofia).
- Diferente das senhas de usuário, que são guardadas com hash bcrypt (`src/modules/users/user.service.ts`), a secret de HMAC precisa ser armazenada de forma recuperável, porque a plataforma assina com ela a cada envio. Consequência analisada a partir do código.
- A redaction do logger em `src/shared/logger/index.ts` cobre `authorization`, `cookie`, `password`, `passwordHash`, `token` e `accessToken`, mas não um campo de secret; sem ajuste, a secret pode aparecer em log, o mesmo tipo de incidente citado em [09:22] Diego.
- Cada cliente precisa implementar a verificação da assinatura do lado dele ([09:20] Sofia).

### Trade-off
Ganha-se autenticidade e integridade verificáveis, com impacto de vazamento limitado a um endpoint; paga-se com gestão de secrets recuperáveis e com o período de duas secrets válidas.

### Pontos em aberto
- A reunião não definiu como a plataforma assina durante o grace period: só com a secret nova, ou com as duas. As alternativas estão no ponto em aberto [14.3 do FDD](../FDD.md#143-assinatura-durante-a-rotação), para decisão na revisão de segurança.

## Rastreabilidade

| Item | Fonte | Localização |
| --- | --- | --- |
| Cliente precisa validar origem e integridade | TRANSCRICAO | [09:19] Sofia |
| HMAC no header X-Signature | TRANSCRICAO | [09:20] Sofia |
| Algoritmo SHA-256, padrão de mercado | TRANSCRICAO | [09:20] Sofia |
| Secret única por endpoint, não global | TRANSCRICAO | [09:21] Sofia |
| Configuração com url, secret, customer_id e estado ativo | TRANSCRICAO | [09:21] Bruno |
| Rotação com grace period de 24h | TRANSCRICAO | [09:21] Sofia |
| Caso de cliente que vazou secret em log | TRANSCRICAO | [09:22] Diego |
| Decisão consolidada de HMAC e secret por endpoint | TRANSCRICAO | [09:22] Sofia |
| URL https obrigatória via schema Zod | TRANSCRICAO | [09:23] Sofia |
| Secret gerada pela plataforma e devolvida na criação | TRANSCRICAO | [09:31] Marcos |
| Header X-Timestamp contra replay attack | TRANSCRICAO | [09:44] Diego |
| Header X-Webhook-Id | TRANSCRICAO | [09:44] Sofia |
| Revisão de segurança de dois dias úteis | TRANSCRICAO | [09:46] Sofia |
| Autenticação atual só de entrada, via JWT | CODIGO | src/middlewares/auth.middleware.ts |
| JWT_SECRET global da aplicação | CODIGO | src/config/env.ts |
| Senhas guardadas com hash bcrypt | CODIGO | src/modules/users/user.service.ts |
| Campos cobertos pela redaction do logger | CODIGO | src/shared/logger/index.ts |
