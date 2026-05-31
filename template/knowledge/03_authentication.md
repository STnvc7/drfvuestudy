# 認証・認可

## 1. 認証方式の比較

| 方式 | 採用リポジトリ | 特徴 | 適した用途 |
|-----|--------------|------|-----------|
| **JWT** ⚡ | Styleguide（`django-rest-framework-jwt`）, netbox（独自実装） | ステートレス。トークンをAuthorizationヘッダに付与 | SPA + APIサーバー分離 |
| **セッション認証** | Styleguide（`CsrfExemptedSessionAuthentication`） | Cookieベース。Django標準の認証機構 | 同一ドメイン構成、CSRF考慮が不要なAPI |
| **Session as Header** | Styleguide（`SessionAsHeaderAuthentication`） | セッションIDをAuthorizationヘッダで渡す | Safari SameSite問題の回避策 |

## 2. JWT 認証の実装例

### Styleguide 式

```python
# config/settings/jwt.py
from datetime import timedelta

JWT_AUTH = {
    "JWT_ALLOW_REFRESH": True,
    "JWT_EXPIRATION_DELTA": timedelta(days=7),
    "JWT_REFRESH_EXPIRATION_DELTA": timedelta(days=30),
    "JWT_AUTH_COOKIE": "jwt_token",  # Cookieとしても設定
}
```

### netbox 式（独自実装）

netbox は独自の `APIView` と `api_token_*` ペッパー機構を持ち、リクエストヘッダ `Authorization: Token XXXXX` による認証を行う。

## 3. 認証ミックスインパターン ⚡ 推奨（Styleguide式）

```python
# apps/api/mixins.py
from importlib import import_module
from typing import Sequence, Type

from django.conf import settings
from django.contrib import auth
from rest_framework.authentication import BaseAuthentication, SessionAuthentication
from rest_framework.permissions import BasePermission, IsAuthenticated
from rest_framework_jwt.authentication import JSONWebTokenAuthentication


def get_auth_header(headers):
    value = headers.get("Authorization")
    if not value:
        return None
    auth_type, auth_value = value.split()[:2]
    return auth_type, auth_value


class SessionAsHeaderAuthentication(BaseAuthentication):
    """セッションIDをAuthorization: Session XXX で受け付ける"""

    def authenticate(self, request):
        auth_header = get_auth_header(request.headers)
        if auth_header is None:
            return None
        auth_type, auth_value = auth_header
        if auth_type != "Session":
            return None
        engine = import_module(settings.SESSION_ENGINE)
        SessionStore = engine.SessionStore
        session_key = auth_value
        request.session = SessionStore(session_key)
        user = auth.get_user(request)
        return user, None


class CsrfExemptedSessionAuthentication(SessionAuthentication):
    """API用にCSRFチェックを無効化したSessionAuthentication"""

    def enforce_csrf(self, request):
        return


class ApiAuthMixin:
    """このMixinを継承すると認証必須になる"""
    authentication_classes: Sequence[Type[BaseAuthentication]] = [
        CsrfExemptedSessionAuthentication,
        SessionAsHeaderAuthentication,
        JSONWebTokenAuthentication,
    ]
    permission_classes: Sequence[Type[BasePermission]] = (IsAuthenticated,)
```

## 4. パーミッション設計

| リポジトリ | デフォルト許可 | 認証必須化の方法 |
|-----------|--------------|----------------|
| **Styleguide** ⚡ | **全API公開**（AllowAny） | `ApiAuthMixin` を継承 |
| **taiga** | 各ViewSetの `permission_classes` で個別指定 | `permissions.py` に定義 |
| **netbox** | 認証必須が基本 | `ObjectPermissionMixin` でオブジェクト単位の権限制御 |
| **realworld** | エンドポイントごとに指定 | `IsAuthenticatedOrReadOnly` 等 |

### 推奨方針

1. `REST_FRAMEWORK` の `DEFAULT_PERMISSION_CLASSES` は `AllowAny`（デフォルト公開）
2. 認証が必要なAPIは `ApiAuthMixin` を継承

```python
# settings/base.py
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.AllowAny",
    ],
}
```

## 5. 認証エンドポイント設計

### Styleguide の認証API

| Method | Endpoint | 説明 |
|--------|----------|------|
| POST | `/api/auth/jwt/login/` | JWTログイン |
| POST | `/api/auth/jwt/logout/` | JWTログアウト |
| POST | `/api/auth/session/login/` | セッションログイン |
| GET | `/api/auth/me/` | 現在のユーザー情報 |
| GET/POST | `/api/auth/logout/` | セッションログアウト |

## 6. 認証方式の推奨

**テンプレートでは JWT 認証を基本とする。**
理由：
- SPAとAPIサーバーの分離開発に最適
- フロントエンドの状態管理（Pinia）にトークンを保持できる
- 多くのVueテンプレートがBearer Token方式を前提にしている

```python
# 推奨構成
INSTALLED_APPS = [
    # ...
    "rest_framework_simplejwt",  # djangorestframework-simplejwt（メンテナンス活発）
]

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ),
}

from datetime import timedelta
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    "ROTATE_REFRESH_TOKENS": True,
}
```
