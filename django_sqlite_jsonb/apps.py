from django.apps import AppConfig
from django.core import checks

from . import ensure_supported_runtime


@checks.register()
def check_sqlite_jsonb_runtime(app_configs, **kwargs):
    ensure_supported_runtime()
    return []


class DjangoSQLiteJSONBConfig(AppConfig):
    name = "django_sqlite_jsonb"
    verbose_name = "Django SQLite JSONB"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        ensure_supported_runtime()
