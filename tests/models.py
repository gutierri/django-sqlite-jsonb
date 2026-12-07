from django.db import models

from django_sqlite_jsonb import SQLiteJSONBField


class Document(models.Model):
    title = models.CharField(max_length=100)
    data = SQLiteJSONBField(default=dict)
