"""Utilitarios de observador para distribuir mensagens do Service Bus."""
import logging
from threading import Event, Thread
from typing import Callable, List

from azure.servicebus import ServiceBusReceivedMessage

# Observer signature: payload is the decoded body (dict/str/bytes), message is the raw ServiceBus message.
MessageObserver = Callable[[object, ServiceBusReceivedMessage], None]


class MessageObservable:
    """Observable simples para entregar mensagens a varios observadores."""

    def __init__(self):
        self._observers: List[MessageObserver] = []

    def subscribe(self, observer: MessageObserver) -> None:
        self._observers.append(observer)

    def notify(self, payload, message: ServiceBusReceivedMessage) -> None:
        for observer in list(self._observers):
            observer(payload, message)


class LoggingObserver:
    """Observador padrao que apenas registra o payload processado."""

    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(self.__class__.__name__)

    def __call__(self, payload, message: ServiceBusReceivedMessage):
        self.logger.info("Observer handled id=%s payload=%s", getattr(message, "message_id", "unknown"), payload)


class ConsumerRunner:
    """Executa varios consumers em paralelo expondo um observable compartilhado."""

    def __init__(self, observable: MessageObservable, stop_event: Event | None = None):
        self.observable = observable
        self.stop_event = stop_event or Event()
        self._threads: list[Thread] = []
        self.logger = logging.getLogger(self.__class__.__name__)
        if not logging.getLogger().handlers:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
            )

    def add_consumer(self, consumer) -> None:
        """Register a consumer that implements consume(on_message, stop_event)."""
        worker = Thread(
            target=consumer.consume,
            args=(self.observable.notify, self.stop_event),
            daemon=True,
        )
        self._threads.append(worker)

    def start(self) -> None:
        for thread in self._threads:
            thread.start()
        self.logger.info("Consumers started. Press Ctrl+C to stop.")
        try:
            while not self.stop_event.is_set():
                self.stop_event.wait(0.5)
        except KeyboardInterrupt:
            self.logger.info("Shutdown requested by user.")
            self.stop()
        self.stop()

    def stop(self) -> None:
        self.stop_event.set()
        for thread in self._threads:
            thread.join(timeout=2)
        self.logger.info("Consumers stopped.")
