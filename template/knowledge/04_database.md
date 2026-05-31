# データベース

## 1. 採用データベース

| リポジトリ          | データベース                     | 設定方法                                              |
| -------------- | -------------------------- | ------------------------------------------------- |
| **taiga-back** | PostgreSQL（固定）             | `settings/common.py` の `DATABASES` にハードコード        |
| **Styleguide** | PostgreSQL（標準）             | `config/settings/base.py` に定義。開発用にSQLiteも可能       |
| **netbox**     | PostgreSQL（固定）             | `configuration.py` の `DATABASE` / `DATABASES` で設定 |
| **realworld**  | SQLite（開発）/ PostgreSQL（本番） | `settings.py` に環境変数で切替                            |
| **tutorial**   | SQLite（デフォルト）              | `tutorial/settings.py` に定義                        |

**推奨:** PostgreSQL を標準とし、開発用にSQLiteも選択可能にする（Styleguide式）

## 2. PostgreSQL 共通設定パターン

```python
# 全リポジトリ共通の PostgreSQL 設定パターン
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("DB_NAME", "app_db"),
        "USER": os.environ.get("DB_USER", "app_user"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}
```

## 3. モデル設計の共通パターン

### 基底モデル（抽象モデル）

**採用リポジトリ:** netbox（`utilities/` 配下）、realworld（`core/models.py` に定義）

```python
# 共通の抽象基底モデル
from django.db import models

class BaseModel(models.Model):
    """全モデルで共通のタイムスタンプフィールド"""
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
```

### AUTH_USER_MODEL のカスタマイズ

**採用リポジトリ:** Styleguide, taiga, netbox

```python
# settings/base.py
AUTH_USER_MODEL = "users.BaseUser"
```

| リポジトリ | Userモデル |
|-----------|-----------|
| **Styleguide** | `users/models.py` に `BaseUser(AbstractBaseUser)` + `UserManager` |
| **taiga** | `taiga/users/models.py` に独自 `User` モデル。カスタム `UserManager` |
| **netbox** | `users/models.py` に独自モデル |
| **realworld** | `authentication/models.py` に独自モデル |

## 4. コネクションプール / パフォーマンス

| リポジトリ | 採用技術 |
|-----------|---------|
| **taiga** | PostgreSQL + 標準 Django ORM |
| **Styleguide** | PostgreSQL + `django-debug-toolbar` でN+1対策 |
| **netbox** | PostgreSQL + 独自のクエリ最適化（`utilities/query.py`, `utilities/prefetch.py`） |

## 5. マイグレーション管理

全リポジトリが Django 標準のマイグレーションシステムを採用。

```python
# manage.py からの操作
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations
```

## 6. 推奨構成

```python
# settings/base.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

DATABASES = {
    "default": {
        "ENGINE": os.environ.get(
            "DB_ENGINE",
            "django.db.backends.postgresql"
        ),
        "NAME": os.environ.get("DB_NAME", "app_db"),
        "USER": os.environ.get("DB_USER", "app_user"),
        "PASSWORD": os.environ.get("DB_PASSWORD", ""),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "5432"),
    }
}

# settings/local.py（開発用はSQLiteも選択可能に）
from .base import *

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
```
