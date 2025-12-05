# PoC do Azure Service Bus

Publisher (API Flask) e consumer rodam como aplicações Python separadas. O publisher expõe endpoints HTTP para enviar produtos a uma fila ou tópico; o consumer fica aguardando mensagens e as distribui para observadores.

## Preparação
- Python 3.11+ recomendado; crie um virtualenv se quiser.
- Instale dependências do publisher: `pip install -r publisher/requirements.txt`
- Instale dependências do consumer: `pip install -r consumer/requirements.txt`
- Instale ferramentas de teste: `pip install -r requirements-dev.txt`
- Configure a connection string do Service Bus via `AZURE_BUS_CONNECTION_STRING` ou um `appsettings.json` colocado na raiz do repositório ou dentro de `publisher/` ou `consumer/`. Exemplo:
  ```json
  { "AzureBusConnectionString": "Endpoint=sb://seu-namespace.servicebus.windows.net/;SharedAccessKeyName=key;SharedAccessKey=value" }
  ```

## Rodando o publisher (API)
- Inicie com: `python -m publisher.app`
- Endpoints:
  - `POST /api/products/queue` com corpo JSON `{"id": 1, "name": "Widget", "price": 9.99}`
  - `POST /api/products/topic` com o mesmo payload
- A aplicação está em `publisher/app.py`; `app.py` na raiz apenas faz o forward por conveniência.

## Rodando o consumer
- Inicie com: `python -m consumer.app`
- O consumer usa um padrão de observadores: mensagens da fila e das inscrições do tópico são despachadas para um `MessageObservable` compartilhado, que pode ter múltiplos observadores inscritos. Um observador padrão que apenas loga já está registrado.
- Adicione observadores customizados em `consumer/app.py`:
  ```python
  from consumer.observers import MessageObservable

  observable = MessageObservable()
  observable.subscribe(meu_handler)  # meu_handler(payload, message)
  ```

## Testes
- Execute todos os testes: `./scripts/test.sh`
- O pytest cobre validação de requisições, normalização da connection string, decodificação de mensagens e o funcionamento do runner/observable do consumer.

## Estrutura do projeto
- `publisher/` – app Flask, controllers, serviço de mensagens, modelo de produto
- `consumer/` – consumidores do Service Bus, utilitários de observador, ponto de entrada do consumer
- `tests/` – suíte pytest para ambos os apps
- `scripts/` – scripts de apoio (ex.: `test.sh`)
