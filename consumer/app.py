"""Aplicacao consumer educacional: inicia fila e topicos com observadores."""
from consumer.consumers import ConsumerQueue, ConsumerTopicSub1, ConsumerTopicSub2
from consumer.observers import ConsumerRunner, LoggingObserver, MessageObservable


def build_consumer_app() -> ConsumerRunner:
    """
    Configura o lado consumer da demo.

    Um unico observable distribui mensagens para varios observadores, enquanto o runner
    mantém fila e topicos ativos em threads de fundo.
    """
    observable = MessageObservable()
    observable.subscribe(LoggingObserver())

    runner = ConsumerRunner(observable=observable)
    runner.add_consumer(ConsumerQueue())
    runner.add_consumer(ConsumerTopicSub1())
    runner.add_consumer(ConsumerTopicSub2())
    return runner


def main():
    runner = build_consumer_app()
    runner.start()


if __name__ == "__main__":
    main()
