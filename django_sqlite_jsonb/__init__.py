from __future__ import annotations

import sqlite3

import django
from django.core.exceptions import ImproperlyConfigured

MIN_DJANGO_VERSION = (6, 1)
MIN_SQLITE_VERSION = (3, 46, 0)


def ensure_supported_runtime(
    django_version: tuple[int, ...] | None = None,
    sqlite_version_info: tuple[int, ...] | None = None,
) -> None:
    current_django = django_version if django_version is not None else django.VERSION[:2]
    current_sqlite = (
        sqlite_version_info
        if sqlite_version_info is not None
        else sqlite3.sqlite_version_info[:3]
    )

    if current_django < MIN_DJANGO_VERSION:
        found = ".".join(map(str, current_django))
        raise ImproperlyConfigured(
            f"django-sqlite-jsonb requires Django >= 6.1 (found {found})."
        )

    if current_sqlite < MIN_SQLITE_VERSION:
        found = ".".join(map(str, current_sqlite))
        raise ImproperlyConfigured(
            f"django-sqlite-jsonb requires SQLite >= 3.46.0 (found {found})."
        )


ensure_supported_runtime()

try:
    from ._version import __version__
except ImportError:  # pragma: no cover
    __version__ = "0.0.0+unknown"

from .fields import SQLiteJSONBField

__all__ = [
    "MIN_DJANGO_VERSION",
    "MIN_SQLITE_VERSION",
    "SQLiteJSONBField",
    "__version__",
    "ensure_supported_runtime",
]
