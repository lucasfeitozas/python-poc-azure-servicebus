import time

from consumer.consumers import _BaseConsumer
from consumer.observers import ConsumerRunner, MessageObservable


class DummyMessage:
    def __init__(self, body, message_id="msg-id"):
        self.body = body
        self.message_id = message_id


def test_decode_message_body_handles_json():
    payload = _BaseConsumer._decode_message_body(DummyMessage([b'{"foo": "bar"}']))

    assert payload == {"foo": "bar"}


def test_decode_message_body_handles_plain_text():
    payload = _BaseConsumer._decode_message_body(DummyMessage([b"hello"]))

    assert payload == "hello"


def test_message_observable_notifies_subscribers():
    observable = MessageObservable()
    calls = []

    def observer(payload, message):
        calls.append((payload, message))

    observable.subscribe(observer)
    observable.notify({"hello": "world"}, DummyMessage(body=[], message_id="123"))

    assert len(calls) == 1
    assert calls[0][0] == {"hello": "world"}
    assert calls[0][1].message_id == "123"


def test_consumer_runner_starts_and_stops_threads():
    observable = MessageObservable()
    runner = ConsumerRunner(observable)
    started = []

    class DummyConsumer:
        def consume(self, on_message, stop_event):
            started.append(True)
            stop_event.set()

    runner.add_consumer(DummyConsumer())
    runner.start()
    # Allow background thread to run before assertion
    time.sleep(0.1)

    assert started, "Consumer thread should have been started by runner"
