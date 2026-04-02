import time
import requests
from src.config import Config


class TokenManager:
    def __init__(self):
        self._token: str | None = None
        self._expires_at: float = 0.0
        self._scopes: str = ""

    def get_token(self, scopes: str) -> str:
        now = time.time()
        if self._token and now < self._expires_at - 30 and self._scopes == scopes:
            return self._token

        resp = requests.post(
            f"{Config.STORE_URL}/admin-api/access_token",
            data={
                "client_id": Config.API_CLIENT_ID,
                "client_secret": Config.API_CLIENT_SECRET,
                "grant_type": "client_credentials",
                "scope": scopes,
            },
            timeout=15,
        )
        resp.raise_for_status()
        data = resp.json()
        self._token = data["access_token"]
        self._expires_at = now + data.get("expires_in", 3600)
        self._scopes = scopes
        return self._token


token_manager = TokenManager()
