from flask import Flask, jsonify
import logging
from pathlib import Path

app = Flask(__name__)

Path("logs").mkdir(exist_ok=True)

logging.basicConfig(
    filename="logs/application.log",
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)


@app.route("/")
def home():
    return jsonify({
        "service": "order-service",
        "status": "running"
    })


@app.route("/order/<order_id>")
def order(order_id):
    logging.info(
        "action=get_order order=%s status=success",
        order_id
    )

    return jsonify({
        "order": order_id,
        "status": "completed"
    })


@app.route("/payment/<order_id>")
def payment(order_id):
    logging.error(
        "action=payment order=%s service=payment error=timeout",
        order_id
    )

    return jsonify({
        "order": order_id,
        "status": "payment_failed"
    }), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
