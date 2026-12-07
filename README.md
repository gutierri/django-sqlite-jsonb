# django-sqlite-jsonb

A focused Django field (`SQLiteJSONBField`) that stores JSON using SQLite's internal binary format (`JSONB`) inside a `BLOB` column while preserving full compatibility with the Django ORM.

## Requirements

- **Python** >= 3.13
- **Django** >= 6.1
- **SQLite** >= 3.46.0

Both runtime versions are strictly enforced at import time and via Django system checks (`ImproperlyConfigured` is raised on older versions).

## Installation

```bash
pip install git+https://github.com/gutierri/django-sqlite-jsonb.git
```

For local development:

```bash
pip install -e ".[dev]"
```

## Usage

```python
from django.db import models
from django_sqlite_jsonb import SQLiteJSONBField


class Event(models.Model):
    payload = SQLiteJSONBField(default=dict)
```

On SQLite, `payload` is created as a `BLOB` column, written via `jsonb(%s)`, and read back via `json(...)`. On other database backends (such as PostgreSQL), it transparently falls back to Django's standard `JSONField`.

## Running Tests

The test suite uses Django's native `unittest` runner (`manage.py test`):

```bash
python manage.py test
```

## License

[BSD-3-Clause](https://github.com/gutierri/django-sqlite-jsonb/blob/main/LICENSE)