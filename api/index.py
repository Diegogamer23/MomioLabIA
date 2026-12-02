"""API serverless de MomioLab para Vercel."""

from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, urlparse

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

from pagina.server import (  # noqa: E402
    dashboard_payload,
    fixtures_payload,
    json_bytes,
    prediction_payload,
    prepare_runtime_state,
)

_STATE: dict | None = None
_STATE_LOCK = Lock()


def get_state() -> dict:
    """Carga el historial y entrena los modelos una sola vez por instancia."""
    global _STATE
    if _STATE is None:
        with _STATE_LOCK:
            if _STATE is None:
                _STATE = prepare_runtime_state()
    return _STATE


class handler(BaseHTTPRequestHandler):
    """Enruta /api/dashboard, /api/fixtures y /api/predict al backend compartido."""

    def do_GET(self) -> None:
        route = self._route()
        try:
            state = get_state()
            if route == "dashboard":
                self._send_json(dashboard_payload(state))
            elif route == "fixtures":
                self._send_json(fixtures_payload(state))
            else:
                self._send_json({"error": "Ruta API no encontrada."}, status=404)
        except Exception as error:
            self._send_json({"error": f"No se pudo cargar MomioLab: {error}"}, status=500)

    def do_POST(self) -> None:
        if self._route() != "predict":
            self._send_json({"error": "Ruta API no encontrada."}, status=404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 65_536:
                raise ValueError("La solicitud excede el tamaño permitido.")
            request = json.loads(self.rfile.read(size).decode("utf-8"))
            self._send_json(prediction_payload(get_state(), request))
        except (ValueError, KeyError, json.JSONDecodeError) as error:
            self._send_json({"error": str(error)}, status=400)
        except Exception as error:
            self._send_json({"error": f"No se pudo calcular la predicción: {error}"}, status=500)

    def _route(self) -> str:
        query = parse_qs(urlparse(self.path).query)
        return query.get("route", [""])[0].strip("/")

    def _send_json(self, payload: object, status: int = 200) -> None:
        body = json_bytes(payload)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        print("[MomioLab Vercel] " + (format % args))
