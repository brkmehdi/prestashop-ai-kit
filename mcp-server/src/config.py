import os
from dotenv import load_dotenv

load_dotenv(os.environ.get("DOTENV_PATH", ".env"))


class Config:
    STORE_URL: str = os.environ["PRESTA_STORE_URL"].rstrip("/")
    API_CLIENT_ID: str = os.environ["PRESTA_API_CLIENT_ID"]
    API_CLIENT_SECRET: str = os.environ["PRESTA_API_CLIENT_SECRET"]
    WS_KEY: str = os.environ["PRESTA_WS_KEY"]
    DB_HOST: str = os.environ.get("PRESTA_DB_HOST", "127.0.0.1")
    DB_PORT: int = int(os.environ.get("PRESTA_DB_PORT", "3306"))
    DB_NAME: str = os.environ["PRESTA_DB_NAME"]
    DB_USER: str = os.environ["PRESTA_DB_USER"]
    DB_PASS: str = os.environ["PRESTA_DB_PASS"]
    DB_PREFIX: str = os.environ.get("PRESTA_DB_PREFIX", "ps_")
