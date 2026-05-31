# API ドキュメント

## 1. APIドキュメント生成ツール

| ツール                         | 採用リポジトリ                    | 特徴                                                                   |
| --------------------------- | -------------------------- | -------------------------------------------------------------------- |
| **drf-spectacular** ⚡       | **netbox**                 | OpenAPI 3.0 スキーマ自動生成。ViewSet/Serializerから自動生成。Swagger UI / Redoc 両対応 |
| **DRF Docstrings / Manual** | taiga, realworld, tutorial | 手動ドキュメント（大規模ではメンテナンス困難）                                              |

**推奨:** **`drf-spectacular`**（netbox のみの採用だが、DRFエコシステムで最もメンテナンスが活発）

## 2. drf-spectacular 設定

### settings.py

```python
# settings/base.py
INSTALLED_APPS = [
    # ...
    "drf_spectacular",
    "drf_spectacular_sidecar",  # Swagger/Redoc UI のローカルホスト（オプション）
]

REST_FRAMEWORK = {
    # ...
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}

SPECTACULAR_SETTINGS = {
    "TITLE": "My API",
    "DESCRIPTION": "API documentation for My Project",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
```

### urls.py

```python
# config/urls.py（netbox 式）
from django.urls import path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # API スキーマ（JSON）
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    # Swagger UI
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    # Redoc
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
```

### エンドポイントへのメタデータ付与

```python
from drf_spectacular.utils import extend_schema, extend_schema_view

# ViewSet 単位でのスキーマ拡張
@extend_schema_view(
    list=extend_schema(
        summary="ユーザー一覧を取得",
        description="ページネーションとフィルターに対応",
    ),
    create=extend_schema(
        summary="新規ユーザーを作成",
        request=UserInputSerializer,
        responses=UserOutputSerializer,
    ),
)
class UserViewSet(ModelViewSet):
    ...

# APIView 単位でのスキーマ拡張
class UserCreateApi(APIView):
    @extend_schema(
        request=UserInputSerializer,
        responses={201: UserOutputSerializer},
    )
    def post(self, request):
        ...
```

## 3. CORS 設定

**全DRFプロジェクト** が `django-cors-headers` を採用。フロントエンドとバックエンドの分離開発に必須。

```python
# settings/base.py
INSTALLED_APPS = [
    # ...
    "corsheaders",
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",  # できるだけ先頭に配置
    # ...
]

CORS_ALLOW_CREDENTIALS = True

# settings/local.py（開発用）
CORS_ALLOW_ALL_ORIGINS = True

# settings/production.py（本番）
CORS_ALLOW_ALL_ORIGINS = False
CORS_ORIGIN_WHITELIST = env.list("CORS_ORIGIN_WHITELIST", default=[])
```

| リポジトリ | CORS設定 |
|-----------|---------|
| **Styleguide** | ✅ 開発: `ALLOW_ALL_ORIGINS=True` / 本番: ホワイトリスト指定 |
| **netbox** | ✅ 設定あり |
| **taiga** | ✅ 設定あり |
| **realworld** | ✅ 設定あり |

## 4. 推奨ドキュメント構成

| エンドポイント | 説明 |
|--------------|------|
| `/api/schema/` | OpenAPI スキーマ（JSON） |
| `/api/docs/` | Swagger UI（操作可能なドキュメント） |
| `/api/redoc/` | Redoc（読むことに特化したドキュメント） |
