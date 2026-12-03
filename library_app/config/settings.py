import os
import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]


@dataclass(frozen=True, slots=True)
class Settings:
    database_url: str


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    load_dotenv(BASE_DIR / ".env")
    legacy = BASE_DIR / "library.db"
    user_dir = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "LibraryManager"
    default = legacy if legacy.exists() and not getattr(sys, "frozen", False) else user_dir / "library.db"
    path = Path(os.environ.get("LIBRARY_DB_PATH") or default).expanduser().resolve()
    return Settings(f"sqlite:///{path.as_posix()}")
