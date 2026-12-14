# Kittygram

[![CI](https://github.com/alina-milto/kittygram/actions/workflows/main.yml/badge.svg)](https://github.com/alina-milto/kittygram/actions/workflows/main.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

A small social network for cat owners: users post their cats with a photo,
color, birth year and achievements. REST API on Django REST Framework,
React frontend, everything runs with one `docker compose` command.

> Kittygram started as a ready-made app (Django backend and React frontend)
> provided by Yandex Practicum for a deployment assignment. My work: the
> Docker setup and CI, backend fixes (ownership permissions, validation,
> atomic saves, N+1 queries), the admin site and the test suite.

## Highlights

- **Ownership rules** — anyone signed in can view cats, only the owner can
  change or delete them.
- **Atomic writes** — a cat and its achievements are saved in one
  transaction, so an error never leaves a half-saved cat.
- **No N+1 queries** — the cat list takes a fixed number of database queries,
  checked by a test.
- **Validation** — impossible birth years are rejected (added on top of the
  original hex-to-color-name conversion).
- **One-command setup** — migrations and static files are handled on
  container start; the backend waits for a healthy database.
- **CI** — flake8, pytest on PostgreSQL, frontend tests and a Docker Compose
  smoke test on every pull request.

## Tech stack

Python 3.13 · Django 5.2 · Django REST Framework · Djoser · PostgreSQL 17 ·
Gunicorn · Nginx · Docker Compose · pytest · GitHub Actions

## Quick start (Docker)

```bash
git clone https://github.com/alina-milto/kittygram.git
cd kittygram
cp .env.example .env   # then set SECRET_KEY and POSTGRES_PASSWORD
docker compose up --build -d
```

Open http://localhost:9000. To use the admin site at
http://localhost:9000/admin/, create a superuser:

```bash
docker compose exec backend python manage.py createsuperuser
```

## Run without Docker

The backend can run on SQLite for quick local development:

```bash
python -m venv venv
source venv/bin/activate        # Windows: source venv/Scripts/activate
pip install -r backend/requirements-dev.txt
cd backend
export USE_SQLITE=True DEBUG=True
python manage.py migrate
python manage.py runserver
```

The API is then available at http://127.0.0.1:8000/api/.

## Tests

```bash
pytest
```

Tests use SQLite locally and PostgreSQL in CI.

## API

All endpoints except registration and login need the header
`Authorization: Token <your_token>`.

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/users/` | Register |
| POST | `/api/token/login/` | Get a token |
| GET, POST | `/api/cats/` | List cats, add a cat |
| GET, PUT, PATCH, DELETE | `/api/cats/{id}/` | View a cat; change or delete your own cat |
| GET | `/api/achievements/` | List achievements |

Example of creating a cat:

```json
{
  "name": "Murka",
  "color": "#000000",
  "birth_year": 2021,
  "achievements": [{"achievement_name": "mouse hunter"}]
}
```

## Author

Alina Milto — [GitHub](https://github.com/alina-milto)
