from flask import Flask

from publisher.controllers.product_controller import product_controller


def create_app():
    app = Flask(__name__)
    app.register_blueprint(product_controller)
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
