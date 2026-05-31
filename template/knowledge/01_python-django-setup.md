# Python / Django 共通セットアップ

## プロジェクト構成パターン

### manage.py（全リポジトリ共通）

全Djangoプロジェクトが標準の `manage.py` を使用。

| リポジトリ | パス | 設定モジュール |
|-----------|------|---------------|
| taiga-back | `manage.py` | `settings.common` |
| Styleguide | `manage.py` | 環境変数 `DJANGO_SETTINGS_MODULE` |
| realworld | `manage.py` | `conduit.settings` |
| tutorial | `manage.py` | `tutorial.settings` |
| netbox | `netbox/manage.py` | `netbox.settings`（ハードコード） |

### 設定ファイル構成

| 構成パターン | 採用リポジトリ | 特徴 |
|------------|--------------|------|
| **単一 settings.py** | realworld, tutorial | 小規模向け。シンプルだが環境ごとの切替が不便 |
| **common.py + config.py 分離** | taiga-back | `settings/common.py` + `config.py.dev.example` / `config.py.prod.example`。環境固有設定を外部ファイルに分離 |
| **config/settings/ ディレクトリ分割** ⚡ | Styleguide | `config/settings/` 配下に `django/`, `jwt.py`, `sessions.py`, `files_and_storages.py`, `debug_toolbar/` と機能/環境ごとにファイル分割 |
| **configuration.py 外出し** ⚡ | netbox | `settings.py` は読み取り専用。ユーザー設定は `configuration.py` に記述。`NETBOX_CONFIGURATION` 環境変数で切替 |

### 推奨構成：設定ファイル分割パターン

**Styleguide 式（推薦）**

```
config/
├── __init__.py
├── asgi.py
├── urls.py                # ルートURL: admin/, api/ など
├── wsgi.py
├── env.py                 # 環境変数読み込みユーティリティ
└── settings/
    ├── __init__.py
    ├── base.py            # 共通設定（INSTALLED_APPS, MIDDLEWARE, DATABASES 等）
    ├── local.py           # 開発環境（DEBUG=True, SQLite等）
    ├── production.py      # 本番環境（DEBUG=False, PostgreSQL, gunicorn等）
    ├── jwt.py             # JWT認証設定
    ├── sessions.py        # セッション認証設定
    ├── files_and_storages.py  # ファイルアップロード設定
    └── debug_toolbar/
        ├── __init__.py
        └── setup.py
```

```python
# config/settings/base.py （概念）
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Third party
    "rest_framework",
    "corsheaders",
    "django_filters",
    "drf_spectacular",
    # Local apps
    "apps.common",
    "apps.api",
    "apps.users",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    # ...
]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
    }
}

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
    "DEFAULT_PAGINATION_CLASS": "apps.api.pagination.LimitOffsetPagination",
    "DEFAULT_PAGE_SIZE": 10,
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}
```

## Python バージョン管理

| リポジトリ | Python | 管理方法 | ファイル |
|-----------|--------|---------|---------|
| taiga-back | 3.10 | requirements.txt の pip-compile | `.python-version` なし |
| Styleguide | 3.12 | pyproject.toml | `runtime.txt`（Heroku用） |
| netbox | 3.12+ | pyproject.toml | `pyproject.toml` の `requires-python` |
| tutorial | - | pyproject.toml + uv | `uv.lock` |
| realworld | - | なし | 未指定 |

**推奨:** Python 3.12+（Styleguide, netbox に合わせる）

## 依存関係管理

| 方式 | 採用リポジトリ | 特徴 |
|-----|--------------|------|
| **requirements.txt**（手動） | taiga, realworld | シンプルだがバージョン管理が曖昧 |
| **pip-compile**（pip-tools） ⚡ | taiga, Styleguide | `requirements.in` に直指定、`.txt` は自動生成。バージョン固定と依存関係のトレースが容易 |
| **pyproject.toml + uv** | tutorial | モダン。高速な依存解決 |
| **pyproject.toml**（プロジェクトメタデータ） | netbox, Styleguide | プロジェクト情報・ツール設定（ruff, mypy等）を一元管理 |

**推奨:** `pip-tools`（requirements.in → requirements.txt） + `pyproject.toml`（ツール設定のみ）

```
# requirements.in
django>=5.0,<5.1
djangorestframework>=3.15
django-filter>=24.0
django-cors-headers>=4.0
drf-spectacular>=0.28
gunicorn>=23.0
psycopg2-binary>=2.9
whitenoise>=6.0
celery>=5.5
# ...

# requirements.txt（自動生成: pip-compile requirements.in）
```

## ASGI / WSGI

| 方式 | 採用リポジトリ |
|-----|--------------|
| **WSGI**（`wsgi.py`） | taiga, Styleguide, realworld, tutorial, netbox |
| **ASGI**（`asgi.py`） | Styleguide, tutorial（両方対応） |

**推奨:** WSGI + ASGI 両対応（Styleguide に倣う）

## アプリ構成パターン

### apps/ または styleguide_example/ 配下に機能アプリを配置

| リポジトリ | アプリ配置ディレクトリ |
|-----------|---------------------|
| Styleguide ⚡ | `styleguide_example/users/`, `styleguide_example/common/`, `styleguide_example/api/` |
| netbox ⚡ | `netbox/dcim/`, `netbox/ipam/`, `netbox/extras/`（各アプリが独立） |
| taiga | `taiga/users/`, `taiga/projects/`（taiga/ がプロジェクトルート） |
| realworld ⚡ | `conduit/apps/articles/`, `conduit/apps/authentication/`（apps でグルーピング） |

### 推奨ディレクトリ構造

```
backend/
├── manage.py
├── pyproject.toml
├── requirements.in
├── requirements.txt
├── config/
│   ├── __init__.py
│   ├── urls.py
│   ├── wsgi.py
│   ├── asgi.py
│   └── settings/
│       ├── base.py
│       ├── local.py
│       └── production.py
├── apps/                    # ← 全アプリをここに集約
│   ├── __init__.py
│   ├── common/              # 基底モデル、ユーティリティ
│   ├── api/                 # API共通基盤（pagination, mixins, exceptions）
│   └── users/               # 機能アプリ
│       ├── __init__.py
│       ├── models.py
│       ├── apis.py          # APIViewベース
│       ├── serializers.py   # Input/OutputSerializer
│       ├── selectors.py     # 読み取りロジック
│       ├── services.py      # 書き込みロジック
│       ├── filters.py       # django-filter
│       ├── permissions.py
│       ├── urls.py
│       ├── admin.py
│       └── tests/
│           ├── __init__.py
│           ├── factories.py
│           ├── test_apis.py
│           └── test_services.py
└── docker-compose.yml
```

## 環境変数管理

| 方式 | 採用リポジトリ |
|-----|--------------|
| `os.environ.get()` | taiga, netbox |
| `.env` + `python-decouple` / `django-environ` | Styleguide（`config/env.py`） |
| 環境変数直接参照 | realworld, tutorial |

**推奨:** `.env` ファイル + `django-environ` で管理（Styleguide に倣う）
