# Guia rapido: configurando Azure Service Bus

Passo a passo para criar namespace, fila, topico e pegar a connection string.

## 1) Criar namespace
- No portal Azure, busque por "Service Bus".
- Clique em "Create" e escolha subscription, resource group e um nome de namespace (ex.: `meu-namespace-sb`).
- Escolha regio proxima e tier "Standard" (necessario para topicos). Conclua a criacao.

## 2) Criar fila (queue)
- Dentro do namespace, em "Queues", clique em "Add".
- Nome sugerido: `fila-poc`. Mantenha padroes e salve.

## 3) Criar topico e inscricoes
- Em "Topics", clique em "Add". Nome: `topico-poc`.
- Depois de criar, abra o topico e em "Subscriptions" adicione:
  - `topico-sub1`
  - `topico-sub2`
- Mantenha padroes de filtro (aceita tudo).

## 4) Gerar chaves de acesso
- Ainda no namespace, abra "Shared access policies".
- Use a politica `RootManageSharedAccessKey` ou crie uma nova com Send/Listen/Manage conforme o menor privilegio que precisar.
- Copie a "Primary Connection String" (formato `Endpoint=sb://...;SharedAccessKeyName=...;SharedAccessKey=...`).

## 5) Configurar localmente
- Defina a variavel de ambiente:
  ```bash
  export AZURE_BUS_CONNECTION_STRING="Endpoint=sb://seu-namespace.servicebus.windows.net/;SharedAccessKeyName=...;SharedAccessKey=..."
  ```
  ou salve em `appsettings.json` na raiz/publisher/consumer:
  ```json
  { "AzureBusConnectionString": "Endpoint=sb://seu-namespace.servicebus.windows.net/;SharedAccessKeyName=...;SharedAccessKey=..." }
  ```

## 6) Testar
- Suba o publisher: `python -m publisher.app` e envie um POST para `/api/products/queue` ou `/topic`.
- Suba o consumer: `python -m consumer.app` e veja logs chegando das filas/topicos.

## 7) Opcoes de rede/seguranca
- Se usar Private Endpoints ou firewall, libere a rede de onde o app roda.
- Para conexoes restritas, prefira criar uma politica SAS de menor privilegio (ex.: apenas Send para o publisher, apenas Listen para o consumer).
