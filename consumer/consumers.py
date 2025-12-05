"""Consumidores para Azure Service Bus (fila e topico)."""
import json
import os
from pathlib import Path
import logging
import threading
import urllib.parse
from typing import Callable, Optional

from azure.servicebus import ServiceBusClient, ServiceBusReceivedMessage

# Handler signature: payload is the decoded body (dict/str/bytes), message is the raw ServiceBus message.
MessageHandler = Callable[[object, ServiceBusReceivedMessage], None]


class _BaseConsumer:
    """Base com logica comum de conexao, decodificacao e loop de consumo."""

    def __init__(self, connection_string: Optional[str] = None, max_wait_time: int = 5, batch_size: int = 5):
        self.logger = logging.getLogger(self.__class__.__name__)
        self._ensure_logging()
        raw_conn = connection_string or os.getenv("AZURE_BUS_CONNECTION_STRING") or self._load_connection_from_config()
        self.connection_string = self._normalize_connection_string(raw_conn)
        if not self.connection_string:
            raise ValueError("Azure Service Bus connection string not configured. Set AZURE_BUS_CONNECTION_STRING.")
        self.max_wait_time = max_wait_time
        self.batch_size = batch_size

    def _ensure_logging(self):
        # Keep simple console logging if the app has not configured logging yet.
        if not logging.getLogger().handlers:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            )

    @staticmethod
    def _load_connection_from_config() -> Optional[str]:
        """Load connection string from the nearest appsettings.json (root, consumer or publisher folders)."""
        root = Path(__file__).resolve().parents[1]
        candidates = [
            root / "appsettings.json",
            root / "consumer" / "appsettings.json",
            root / "publisher" / "appsettings.json",
        ]
        for path in candidates:
            if not path.exists():
                continue
            try:
                with path.open(encoding="utf-8") as cfg:
                    data = json.load(cfg)
                    connection = data.get("AzureBusConnectionString")
                    if connection:
                        return connection
            except Exception:
                continue
        return None

    @staticmethod
    def _normalize_connection_string(connection: Optional[str]) -> Optional[str]:
        """Accept either full Service Bus connection strings or amqps URLs and normalize to the former."""
        if not connection:
            return None
        if connection.startswith("Endpoint="):
            return connection
        if connection.startswith("amqps://"):
            parsed = urllib.parse.urlsplit(connection)
            username = urllib.parse.unquote(parsed.username or "")
            password = urllib.parse.unquote(parsed.password or "")
            host = parsed.hostname
            if not (username and password and host):
                return None
            return f"Endpoint=sb://{host}/;SharedAccessKeyName={username};SharedAccessKey={password}"
        return connection

    @staticmethod
    def _decode_message_body(message: ServiceBusReceivedMessage):
        try:
            body_bytes = b"".join(message.body)  # type: ignore[arg-type]
        except TypeError:
            body_bytes = bytes(str(message.body), "utf-8")

        try:
            return json.loads(body_bytes)
        except Exception:
            try:
                return body_bytes.decode("utf-8")
            except Exception:
                return body_bytes

    def _default_handler(self, payload, message: ServiceBusReceivedMessage):
        self.logger.info("Message received id=%s payload=%s", message.message_id, payload)

    def _consume(
        self,
        receiver_factory: Callable[[ServiceBusClient], object],
        on_message: Optional[MessageHandler] = None,
        stop_event: Optional[threading.Event] = None,
    ):
        """Loop principal que espera mensagens e aciona o handler ou observador."""
        handler = on_message or self._default_handler
        stop_event = stop_event or threading.Event()
        with ServiceBusClient.from_connection_string(self.connection_string) as client:
            with receiver_factory(client) as receiver:
                self.logger.info("Consumer started for %s; waiting for messages", getattr(self, "source_name", "unknown"))
                while not stop_event.is_set():
                    messages = receiver.receive_messages(
                        max_message_count=self.batch_size,
                        max_wait_time=self.max_wait_time,
                    )
                    if not messages:
                        continue
                    for message in messages:
                        payload = self._decode_message_body(message)
                        self.logger.info(
                            "Received from %s id=%s payload=%s",
                            getattr(self, "source_name", "unknown"),
                            message.message_id,
                            payload,
                        )
                        try:
                            handler(payload, message)
                            receiver.complete_message(message)
                        except Exception as exc:
                            receiver.abandon_message(message)
                            self.logger.exception("Failed to process message id=%s error=%s", message.message_id, exc)
                self.logger.info("Stop signal received for %s; shutting down", getattr(self, "source_name", "unknown"))


class ConsumerQueue(_BaseConsumer):
    """Consume todas as mensagens da fila configurada."""

    def __init__(self, queue_name: str = "fila-poc", **kwargs):
        super().__init__(**kwargs)
        self.queue_name = queue_name
        self.source_name = f"queue:{self.queue_name}"

    def consume(self, on_message: Optional[MessageHandler] = None, stop_event: Optional[threading.Event] = None):
        self._consume(
            lambda client: client.get_queue_receiver(queue_name=self.queue_name, max_wait_time=self.max_wait_time),
            on_message,
            stop_event,
        )


class _TopicConsumer(_BaseConsumer):
    """Base para consumidores de topico com inscricao especifica."""

    def __init__(self, topic_name: str, subscription_name: str, **kwargs):
        super().__init__(**kwargs)
        self.topic_name = topic_name
        self.subscription_name = subscription_name
        self.source_name = f"topic:{self.topic_name}/sub:{self.subscription_name}"

    def consume(self, on_message: Optional[MessageHandler] = None, stop_event: Optional[threading.Event] = None):
        self._consume(
            lambda client: client.get_subscription_receiver(
                topic_name=self.topic_name,
                subscription_name=self.subscription_name,
                max_wait_time=self.max_wait_time,
            ),
            on_message,
            stop_event,
        )


class ConsumerTopicSub1(_TopicConsumer):
    """Consume mensagens do topico 'topico-poc' usando a inscricao 'topico-sub1'."""

    def __init__(self, topic_name: str = "topico-poc", subscription_name: str = "topico-sub1", **kwargs):
        super().__init__(topic_name=topic_name, subscription_name=subscription_name, **kwargs)


class ConsumerTopicSub2(_TopicConsumer):
    """Consume mensagens do topico 'topico-poc' usando a inscricao 'topico-sub2'."""

    def __init__(self, topic_name: str = "topico-poc", subscription_name: str = "topico-sub2", **kwargs):
        super().__init__(topic_name=topic_name, subscription_name=subscription_name, **kwargs)
