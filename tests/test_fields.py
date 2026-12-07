from __future__ import annotations

from datetime import date
from decimal import Decimal

from django.core.exceptions import ImproperlyConfigured
from django.db import connection
from django.db.models import F, Func, Value
from django.test import TestCase

from django_sqlite_jsonb import (
    MIN_DJANGO_VERSION,
    MIN_SQLITE_VERSION,
    SQLiteJSONBField,
    ensure_supported_runtime,
)
from tests.models import Document


class RuntimeVersionGuardTests(TestCase):
    def test_accepts_minimum_supported_versions(self):
        ensure_supported_runtime(
            django_version=MIN_DJANGO_VERSION,
            sqlite_version_info=MIN_SQLITE_VERSION,
        )

    def test_rejects_django_below_6_1(self):
        with self.assertRaises(ImproperlyConfigured):
            ensure_supported_runtime(
                django_version=(6, 0),
                sqlite_version_info=(3, 46, 0),
            )

    def test_rejects_sqlite_below_3_46(self):
        with self.assertRaises(ImproperlyConfigured):
            ensure_supported_runtime(
                django_version=(6, 1),
                sqlite_version_info=(3, 45, 2),
            )


class SQLiteJSONBFieldTests(TestCase):
    def test_stores_binary_blob_and_roundtrips_json(self):
        doc = Document.objects.create(
            title="Binary Check",
            data={
                "active": True,
                "amount": Decimal("199.90"),
                "issued_on": date(2026, 12, 6),
                "tags": ["sqlite", "jsonb"],
            },
        )

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT typeof(data), json_valid(data, 4) FROM tests_document WHERE id = %s",
                [doc.id],
            )
            column_type, is_valid_jsonb = cursor.fetchone()

        self.assertEqual(column_type, "blob")
        self.assertEqual(is_valid_jsonb, 1)

        reloaded = Document.objects.get(id=doc.id)
        self.assertEqual(reloaded.data["active"], True)
        self.assertEqual(reloaded.data["amount"], "199.90")
        self.assertEqual(reloaded.data["issued_on"], "2026-12-06")
        self.assertEqual(reloaded.data["tags"], ["sqlite", "jsonb"])

    def test_nested_key_lookups_and_partial_jsonb_set(self):
        first = Document.objects.create(
            title="Store A",
            data={"store": {"code": "01", "enabled": True}, "scores": [10, 20]},
        )
        Document.objects.create(
            title="Store B",
            data={"store": {"code": "02", "enabled": False}, "scores": [5]},
        )

        qs = Document.objects.filter(
            data__store__code="01",
            data__store__enabled=True,
        )
        self.assertEqual(qs.count(), 1)
        self.assertEqual(qs.first().id, first.id)

        Document.objects.filter(id=first.id).update(
            data=Func(
                F("data"),
                Value("$.store.enabled"),
                Func(Value("false"), function="json"),
                function="jsonb_set",
                output_field=SQLiteJSONBField(),
            )
        )

        first.refresh_from_db()
        self.assertFalse(first.data["store"]["enabled"])
