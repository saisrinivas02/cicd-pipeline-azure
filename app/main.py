"""Small status API used to demonstrate a production-style CI/CD pipeline."""
import os
import platform
import time

from flask import Flask, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

START_TIME = time.time()
REQUESTS = Counter("app_requests_total", "Total HTTP requests", ["endpoint"])


def create_app() -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        REQUESTS.labels(endpoint="/").inc()
        return jsonify(message="Hello from the DevOps status API 🚀")

    @app.get("/health")
    def health():
        REQUESTS.labels(endpoint="/health").inc()
        return jsonify(status="ok")

    @app.get("/api/info")
    def info():
        REQUESTS.labels(endpoint="/api/info").inc()
        return jsonify(
            version=os.getenv("APP_VERSION", "dev"),
            environment=os.getenv("APP_ENV", "local"),
            python=platform.python_version(),
            uptime_seconds=round(time.time() - START_TIME, 1),
        )

    @app.get("/metrics")
    def metrics():
        return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
