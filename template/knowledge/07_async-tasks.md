# 非同期処理（Celery）

## 1. 採用状況

| リポジトリ | 非同期処理 | メッセージブローカー | 用途 |
|-----------|-----------|-------------------|------|
| **taiga-back** | **Celery** ✅ | RabbitMQ（デフォルト）/ Redis | 非同期タスク、メール送信、タイムライン更新 |
| **Styleguide** | **Celery** ✅ + Celery Beat | Redis | 非同期タスク、定期実行ジョブ |
| **netbox** | **RQ**（Django RQ） | Redis | バックグラウンドジョブ、レポート実行 |
| **realworld** | なし | - | - |
| **tutorial** | なし | - | - |

**推奨:** Celery（taiga, Styleguide の両方が採用。エコシステムが充実）

## 2. Celery 共通設定パターン

### celery.py（taiga, Styleguide 共通）

```python
# config/celery.py
import os
from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

app = Celery("app")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
```

### settings.py でのCelery設定

```python
# settings/base.py
CELERY_ENABLED = True
CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0")
CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://redis:6379/0")
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = "Asia/Tokyo"
```

### タスク定義（共通パターン）

```python
# apps/users/tasks.py
from celery import shared_task

@shared_task
def send_welcome_email(user_id):
    from .models import User
    user = User.objects.get(id=user_id)
    # メール送信処理
    ...
```

## 3. Celery Beat（定期実行）

**Styleguide** のみ Celery Beat を採用。

```python
# settings/base.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    "cleanup-expired-sessions": {
        "task": "apps.users.tasks.cleanup_expired_sessions",
        "schedule": crontab(hour=3, minute=0),  # 毎日3時
    },
}
```

## 4. docker-compose での Celery 構成

```yaml
services:
  redis:
    image: redis:7-alpine

  api:
    # ... Django API サービス

  celery_worker:
    build: .
    command: celery -A config worker -l info
    depends_on:
      - redis
      - db

  celery_beat:
    build: .
    command: celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
    depends_on:
      - redis
      - db
```

## 5. 推奨構成

| 項目 | 推奨 |
|-----|------|
| 非同期処理フレームワーク | **Celery**（taiga, Styleguide 実績） |
| メッセージブローカー | **Redis**（Dockerで手軽。RabbitMQより導入が容易） |
| 結果バックエンド | Redis（ブローカーと共通化） |
| 定期実行 | Celery Beat または `django-celery-beat` |
| タスク配置 | 各アプリの `tasks.py`（`@shared_task` デコレーター） |
