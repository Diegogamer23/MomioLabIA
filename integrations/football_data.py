"""Cliente pequeño para calendario y marcadores de football-data.org v4.

El token nunca se escribe en el código ni se devuelve en las respuestas del API
local. Se lee desde FOOTBALL_DATA_TOKEN o desde un archivo .env local.
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from threading import Lock
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


BASE_URL = "https://api.football-data.org/v4"
COMPETITION_CODE = "CL"
PROVIDER_NAME = "football-data.org"
CACHE_SECONDS = 60
LIVE_STATUSES = {"LIVE", "IN_PLAY", "PAUSED"}
STATUS_LABELS = {
    "LIVE": "En vivo",
    "IN_PLAY": "En juego",
    "PAUSED": "Descanso",
    "FINISHED": "Finalizado",
    "SCHEDULED": "Programado",
    "TIMED": "Programado",
    "POSTPONED": "Aplazado",
    "SUSPENDED": "Suspendido",
    "CANCELLED": "Cancelado",
    "CANCELED": "Cancelado",
    "AWARDED": "Resuelto por reglamento",
}


class FootballDataClient:
    """Consulta solo el torneo CL y conserva una copia breve en memoria."""

    def __init__(self, token: str = "", timeout: float = 8.0) -> None:
        self.token = token.strip()
        self.timeout = timeout
        self._lock = Lock()
        self._expires_at = 0.0
        self._cache: dict | None = None
        self._last_success: dict | None = None

    def get_champions_matches(self) -> dict:
        """Devuelve partidos en vivo, próximos y los cinco resultados recientes."""
        if not self.token:
            return {
                "state": "not_configured",
                "configured": False,
                "provider": PROVIDER_NAME,
                "matches": [],
                "message": "Configura el token gratuito para cargar el calendario actualizado.",
            }

        with self._lock:
            now = time.monotonic()
            if self._cache is not None and now < self._expires_at:
                return {**self._cache, "served_from_cache": True}

            try:
                payload = self._request()
                matches = self._normalize_and_select(payload)
                result = {
                    "state": "connected",
                    "configured": True,
                    "provider": PROVIDER_NAME,
                    "competition": "UEFA Champions League",
                    "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "served_from_cache": False,
                    "matches": matches,
                    "message": "Calendario y resultados cargados desde football-data.org.",
                }
                self._last_success = result
            except (HTTPError, URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as error:
                message = self._error_message(error)
                if self._last_success is not None:
                    result = {
                        **self._last_success,
                        "state": "stale",
                        "served_from_cache": True,
                        "message": message + " Se conserva la última respuesta disponible.",
                    }
                else:
                    result = {
                        "state": "error",
                        "configured": True,
                        "provider": PROVIDER_NAME,
                        "matches": [],
                        "message": message,
                    }

            self._cache = result
            self._expires_at = time.monotonic() + CACHE_SECONDS
            return dict(result)

    def _request(self) -> dict:
        request = Request(
            f"{BASE_URL}/competitions/{COMPETITION_CODE}/matches",
            headers={
                "X-Auth-Token": self.token,
                "Accept": "application/json",
                "User-Agent": "MomioLab-Champions-IA/1.0",
            },
        )
        with urlopen(request, timeout=self.timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, dict) or not isinstance(payload.get("matches"), list):
            raise ValueError("La respuesta de football-data.org no contiene una lista de partidos.")
        return payload

    @staticmethod
    def _normalize_and_select(payload: dict) -> list[dict]:
        """Adapta el esquema del proveedor a campos simples que usa el navegador."""
        normalized = []
        for match in payload.get("matches", []):
            competition = match.get("competition") or {}
            if competition.get("code") != COMPETITION_CODE:
                continue

            home = (match.get("homeTeam") or {}).get("name")
            away = (match.get("awayTeam") or {}).get("name")
            utc_date = match.get("utcDate")
            status = str(match.get("status") or "UNKNOWN").upper()
            if not home or not away or not utc_date:
                continue

            score = match.get("score") or {}
            home_goals = away_goals = None
            for period in ("fullTime", "regularTime", "halfTime"):
                period_score = score.get(period) or {}
                if period_score.get("home") is not None or period_score.get("away") is not None:
                    home_goals = period_score.get("home")
                    away_goals = period_score.get("away")
                    break

            normalized.append({
                "match_id": match.get("id"),
                "utc_date": utc_date,
                "status": status,
                "status_label": STATUS_LABELS.get(status, status.replace("_", " ").title()),
                "is_live": status in LIVE_STATUSES,
                "home_team": home,
                "away_team": away,
                "home_goals": home_goals,
                "away_goals": away_goals,
                "stage": match.get("stage") or "",
                "matchday": match.get("matchday"),
                "group": match.get("group") or "",
                "competition_code": COMPETITION_CODE,
            })

        now = datetime.now(timezone.utc)
        live = [match for match in normalized if match["is_live"]]
        upcoming = [
            match for match in normalized
            if match["status"] in {"SCHEDULED", "TIMED"} and _parse_date(match["utc_date"]) >= now
        ]
        finished = [
            match for match in normalized
            if match["status"] == "FINISHED" and _parse_date(match["utc_date"]) <= now
        ]

        live.sort(key=lambda match: match["utc_date"])
        upcoming.sort(key=lambda match: match["utc_date"])
        finished.sort(key=lambda match: match["utc_date"], reverse=True)
        selected = live + upcoming[:10] + finished[:5]
        return _unique_by_id(selected)

    @staticmethod
    def _error_message(error: Exception) -> str:
        if isinstance(error, HTTPError):
            if error.code in {401, 403}:
                return "football-data.org rechazó el token o el acceso a Champions. Revisa FOOTBALL_DATA_TOKEN."
            if error.code == 429:
                return "Se alcanzó el límite de consultas gratuitas; espera un minuto y vuelve a actualizar."
            return f"football-data.org respondió con HTTP {error.code}. Intenta actualizar más tarde."
        if isinstance(error, URLError):
            return "No se pudo conectar con football-data.org. Revisa tu conexión e intenta de nuevo."
        if isinstance(error, TimeoutError):
            return "football-data.org tardó demasiado en responder. Intenta actualizar más tarde."
        return str(error)


def _parse_date(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.astimezone(timezone.utc)


def _unique_by_id(matches: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for match in matches:
        key = match.get("match_id") or (match["utc_date"], match["home_team"], match["away_team"])
        if key not in seen:
            seen.add(key)
            unique.append(match)
    return unique
