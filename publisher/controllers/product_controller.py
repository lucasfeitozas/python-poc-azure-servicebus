"""Rotas Flask para enviar produtos ao Azure Service Bus."""
from flask import Blueprint, jsonify, request

from publisher.model.product import Product
from publisher.services.message_service import MessageService

product_controller = Blueprint("product_controller", __name__)
message_service = MessageService()


def _build_product_from_request(data: dict) -> Product:
    """Valida o payload recebido e instancia um Product."""
    required_fields = ("id", "name", "price")
    missing = [field for field in required_fields if field not in data]
    if missing:
        raise ValueError(f"Missing product fields: {', '.join(missing)}")
    return Product(data["id"], data["name"], data["price"])


@product_controller.route("/api/products/queue", methods=["POST"])
def send_product_to_queue():
    try:
        product = _build_product_from_request(request.get_json(force=True))
        message_service.send_to_queue(product)
        return jsonify({"message": "Product sent to queue successfully", "product": product.to_dict()}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - surface unexpected issues
        return jsonify({"error": "Failed to send product to queue", "details": str(exc)}), 500


@product_controller.route("/api/products/topic", methods=["POST"])
def send_product_to_topic():
    try:
        product = _build_product_from_request(request.get_json(force=True))
        message_service.send_to_topic(product)
        return jsonify({"message": "Product sent to topic successfully", "product": product.to_dict()}), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:  # pragma: no cover - surface unexpected issues
        return jsonify({"error": "Failed to send product to topic", "details": str(exc)}), 500
