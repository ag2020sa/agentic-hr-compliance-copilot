from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppSettings:
    app_env: str = "demo"
    storage_backend: str = "memory"
    database_url: str | None = None

    @classmethod
    def from_env(cls) -> "AppSettings":
        storage_backend = os.getenv("APP_STORAGE_BACKEND", "memory").lower()
        return cls(
            app_env=os.getenv("APP_ENV", "demo"),
            storage_backend=storage_backend,
            database_url=os.getenv("DATABASE_URL"),
        )

    @property
    def uses_postgres(self) -> bool:
        return self.storage_backend == "postgres"
