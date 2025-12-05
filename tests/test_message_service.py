from publisher.services.message_service import MessageService


def test_normalize_amqps_url():
    url = "amqps://user%2Bname:secret%2Fkey@namespace.servicebus.windows.net/"

    normalized = MessageService._normalize_connection_string(url)

    assert normalized == "Endpoint=sb://namespace.servicebus.windows.net/;SharedAccessKeyName=user+name;SharedAccessKey=secret/key"


def test_normalize_connection_string_passthrough():
    conn = "Endpoint=sb://test.servicebus.windows.net/;SharedAccessKeyName=name;SharedAccessKey=value"

    normalized = MessageService._normalize_connection_string(conn)

    assert normalized == conn
