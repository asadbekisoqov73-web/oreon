"""Environment-backed configuration."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _admin_ids() -> tuple[int, ...]:
    return tuple(int(value.strip()) for value in os.getenv("ADMIN_IDS", "").split(",") if value.strip().isdigit())


@dataclass(frozen=True)
class Settings:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS: tuple[int, ...] = _admin_ids()
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./oreon.db")
    # Set this to the public HTTPS URL serving public/index.html, not a protected preview URL.
    MINI_APP_URL: str = os.getenv("MINI_APP_URL", "").strip().rstrip("/")


settings = Settings()
