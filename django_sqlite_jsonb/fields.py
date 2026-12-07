from __future__ import annotations

from django.core.serializers.json import DjangoJSONEncoder
from django.db import models


class SQLiteJSONBField(models.JSONField):
    """Stores JSON in SQLite's internal binary format
    (JSONB, version 3.46 or later) inside a BLOB column while preserving
    compatibility with the Django ORM.
    """

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("encoder", DjangoJSONEncoder)
        super().__init__(*args, **kwargs)

    def db_type(self, connection):
        if connection.vendor == "sqlite":
            return "BLOB"
        return super().db_type(connection)

    def get_placeholder(self, value, compiler, connection):
        if connection.vendor == "sqlite":
            return "jsonb(%s)"
        return super().get_placeholder(value, compiler, connection)

    def select_format(self, compiler, sql, params):
        if compiler.connection.vendor == "sqlite":
            return f"json({sql})", params
        return super().select_format(compiler, sql, params)

    def db_check(self, connection):
        if connection.vendor == "sqlite":
            return "JSON_VALID(%(column)s, 4)" % self.db_type_parameters(connection)
        return super().db_check(connection)
