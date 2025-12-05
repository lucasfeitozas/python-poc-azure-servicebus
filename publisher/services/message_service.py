"""Servico para publicar produtos no Azure Service Bus."""
import logging
import json
import os
from pathlib import Path
import urllib.parse

from azure.servicebus import ServiceBusClient, ServiceBusMessage


class MessageService:
    """Encapsula envio de mensagens para fila e topico do Service Bus."""
    def __init__(self, connection_string=None, queue_name="fila-poc", topic_name="topico-poc"):
        raw_conn = connection_string or os.getenv("AZURE_BUS_CONNECTION_STRING") or self._load_connection_from_config()
        self.connection_string = self._normalize_connection_string(raw_conn)
        if not self.connection_string:
            raise ValueError("Azure Service Bus connection string not configured. Set AZURE_BUS_CONNECTION_STRING.")
        self.queue_name = queue_name
        self.topic_name = topic_name
        self.logger = logging.getLogger(self.__class__.__name__)
        if not logging.getLogger().handlers:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            )

    @staticmethod
    def _load_connection_from_config():
        """Load connection string from appsettings.json if present."""
        config_path = Path(__file__).resolve().parents[1] / "appsettings.json"
        if not config_path.exists():
            return None

        try:
            with config_path.open(encoding="utf-8") as cfg:
                data = json.load(cfg)
                return data.get("AzureBusConnectionString")
        except Exception:
            return None

    @staticmethod
    def _normalize_connection_string(connection: str):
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

    def _build_message(self, product):
        body = json.dumps(product.to_dict())
        return ServiceBusMessage(body)

    def send_to_queue(self, product):
        message = self._build_message(product)
        with ServiceBusClient.from_connection_string(self.connection_string) as client:
            with client.get_queue_sender(queue_name=self.queue_name) as sender:
                sender.send_messages(message)
        self.logger.info("Sent product to queue %s", self.queue_name)

    def send_to_topic(self, product):
        message = self._build_message(product)
        with ServiceBusClient.from_connection_string(self.connection_string) as client:
            with client.get_topic_sender(topic_name=self.topic_name) as sender:
                sender.send_messages(message)
        self.logger.info("Sent product to topic %s", self.topic_name)
