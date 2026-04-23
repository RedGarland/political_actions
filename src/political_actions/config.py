from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


@dataclass(frozen=True)
class Settings:
    project_root: Path
    database_url: str
    scoring_version: str = "mvp_v2"



def get_project_root() -> Path:
    return Path(os.getenv("POLITICAL_ACTIONS_ROOT", Path.cwd())).resolve()



def get_settings() -> Settings:
    root = get_project_root()
    default_db = root / "data" / "political_actions.db"
    database_url = os.getenv("POLITICAL_ACTIONS_DATABASE_URL", f"sqlite:///{default_db.as_posix()}")
    return Settings(project_root=root, database_url=database_url)
