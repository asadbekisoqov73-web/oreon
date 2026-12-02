"""Configuration loaded from environment."""
import os
from dataclasses import dataclass
from dotenv import load_dotenv
load_dotenv()
@dataclass(frozen=True)
class Settings:
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "")
    ADMIN_IDS: tuple[int, ...] = tuple(int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip().isdigit())
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./oreon.db")
settings = Settings()
