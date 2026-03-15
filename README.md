# django_mailings

Django management command для импорта рассылок из XLSX-файла. Каждая строка файла — одно письмо. Команда читает файл, создаёт записи в БД, имитирует отправку (лог + задержка), выводит статистику. Поддерживает повторный импорт без дублирования (идемпотентность через `external_id`).

## Stack

- Python 3.12+
- Django 5.x
- openpyxl — XLSX parsing
- PostgreSQL (production) / SQLite (development)
- pytest + pytest-django + factory_boy
- ruff, mypy + django-stubs
- poetry
- Docker + docker-compose

## Local Setup (SQLite)

```bash
poetry install
poetry run python manage.py migrate
poetry run python manage.py import_mailings data/sample.xlsx
```

## Docker Compose (PostgreSQL)

```bash
cp .env.example .env
docker-compose up --build -d
docker-compose exec web poetry run python manage.py migrate
docker-compose exec web poetry run python manage.py import_mailings data/sample.xlsx
```

## Usage

```bash
# Import mailings
poetry run python manage.py import_mailings <path_to_file.xlsx>

# Dry run (read file without writing to DB)
poetry run python manage.py import_mailings <path_to_file.xlsx> --dry-run
```

### Output Example

```
Processing data/mailings.xlsx...
Row 2: Created mailing EXT-001 → user@example.com
Row 2: Send EMAIL to user@example.com: Welcome!
Row 3: Created mailing EXT-002 → admin@example.com
Row 3: Send EMAIL to admin@example.com: Update
Row 4: Skipped EXT-001 (already exists)
Row 5: Error in row 5: invalid email format

=== Import Results ===
Total processed: 4
Created: 2
Skipped (duplicates): 1
Errors: 1
```

## Testing

```bash
poetry run pytest --tb=short -q
```

## Linting

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run mypy . --strict
```
