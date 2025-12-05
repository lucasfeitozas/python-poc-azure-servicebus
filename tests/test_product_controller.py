import pytest

from publisher.controllers.product_controller import _build_product_from_request


def test_build_product_from_request_success():
    payload = {"id": 1, "name": "Widget", "price": 9.99}

    product = _build_product_from_request(payload)

    assert product.id == 1
    assert product.name == "Widget"
    assert product.price == 9.99


def test_build_product_from_request_missing_fields():
    payload = {"id": 1, "name": "Widget"}

    with pytest.raises(ValueError):
        _build_product_from_request(payload)
