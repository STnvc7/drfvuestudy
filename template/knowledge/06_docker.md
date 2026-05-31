# Docker 開発環境

## 1. 共通パターン

全リポジトリが `docker-compose.yml` を採用し、開発環境をコンテナ化している。

| リポジトリ | 構成 |
|-----------|------|
| **taiga** | PostgreSQL + RabbitMQ + Django API |
| **Styleguide** | PostgreSQL + Redis + Django API（Celery連携） |
| **netbox** | PostgreSQL + Redis + NetBox（django） |
| **directus** | MySQL/PostgreSQL + MinIO + Directus API |

## 2. docker-compose.yml 共通パターン

```yaml
# 推奨構成
services:
  db:
    image: postgres:16-alpine
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: app_db
      POSTGRES_USER: app_user
      POSTGRES_PASSWORD: app_password
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build:
      context: .
      dockerfile: Dockerfile
    command: python manage.py runserver 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    env_file:
      - .env
    depends_on:
      - db
      - redis

  celery_worker:
    build:
      context: .
      dockerfile: Dockerfile
    command: celery -A config worker -l info
    volumes:
      - .:/app
    env_file:
      - .env
    depends_on:
      - db
      - redis

volumes:
  postgres_data:
```

## 3. Dockerfile パターン

```dockerfile
# 推奨マルチステージビルド
FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 依存関係のインストール
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ----------
FROM builder AS development

COPY . .

EXPOSE 8000
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]

# ----------
FROM builder AS production

COPY . .

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## 4. .dockerignore 共通パターン

```gitignore
**/__pycache__
**/*.pyc
*.egg-info
.git
.venv
.env
.idea
.vscode
__pycache__
*.sqlite3
```

## 5. 推奨開発フロー

```
# 開発環境の起動
docker compose up -d

# マイグレーション
docker compose exec api python manage.py migrate

# テスト実行
docker compose exec api pytest

# ログ確認
docker compose logs -f api

# 終了
docker compose down
```
