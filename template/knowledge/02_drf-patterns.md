# DRF 共通パターン

## 1. View / ViewSet パターン

### APIView ベース（Styleguide 式） ⚡ 推奨

`rest_framework.views.APIView` を基本とし、クラス内に入出力シリアライザーをネスト定義する。

```python
# styleguide_example/users/apis.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import serializers

class UserListApi(APIView):
    class Pagination(LimitOffsetPagination):
        default_limit = 10

    class FilterSerializer(serializers.Serializer):
        email = serializers.EmailField(required=False)

    class OutputSerializer(serializers.ModelSerializer):
        class Meta:
            model = BaseUser
            fields = ("id", "email", "is_admin")

    def get(self, request):
        filters_serializer = self.FilterSerializer(data=request.query_params)
        filters_serializer.is_valid(raise_exception=True)
        users = user_list(filters=filters_serializer.validated_data)
        return get_paginated_response(
            pagination_class=self.Pagination,
            serializer_class=self.OutputSerializer,
            queryset=users,
            request=request,
            view=self,
        )


class UserCreateApi(APIView):
    class InputSerializer(serializers.Serializer):
        email = serializers.EmailField()
        password = serializers.CharField()

    def post(self, request):
        serializer = self.InputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = user_create(**serializer.validated_data)
        data = UserDetailApi.OutputSerializer(user).data
        return Response(data)
```

**採用リポジトリ:**
- **Styleguide** ✅ — 全APIがこのパターン
- **netbox** 🔧 — ViewSetベース + カスタムアクション
- **realworld** 🔧 — ViewSet + `@action` デコレーター
- **tutorial** 🔧 — ViewSet + ModelViewSet
- **taiga** 🔧 — 独自の `ModelCrudViewSet`

| 方式 | メリット | デメリット |
|-----|---------|-----------|
| **APIView** ⚡ | シンプルでテスト容易。Serializerの入出力分離が明確。1エンドポイント1クラス | boilerplateが増えやすい |
| **ViewSet + Router** | ルーター自動登録、CRUDの自動マッピング | カスタマイズが複雑になりがち。1クラスに複数エンドポイントが混在 |
| **ModelViewSet** | ModelとのCRUDがほぼ自動生成 | 複雑なビジネスロジックの追加が困難 |

### ファイル命名規則

| リポジトリ            | ファイル名          | 意味                          |
| ---------------- | -------------- | --------------------------- |
| **Styleguide** ⚡ | **`apis.py`**  | APIエンドポイント特化（views.py ではない） |
| netbox           | `api/views.py` | 各アプリの `api/` 配下に配置          |
| realworld        | `views.py`     | 標準的なDjango命名規則              |
| taiga            | `api.py`       | APIエンドポイント定義                |

**推奨:** `apis.py`（Styleguide 式。APIであることを明示）

---

## 2. Serializer パターン

### InputSerializer / OutputSerializer 分離 ⚡ 推奨

1つのSerializerを入出力で兼用せず、APIごとに入力用と出力用を明示的に定義する。

**採用リポジトリ:**
- **Styleguide** ✅ — 全APIで採用
- **netbox** 🔧 — ViewSetの `serializer_class` は1つだが、ネストシリアライザーなどで実質的に分離
- **realworld** 🔧 — 入出力同一シリアライザー

```python
# 推奨パターン（Styleguide式）
class UserCreateApi(APIView):
    class InputSerializer(serializers.Serializer):
        email = serializers.EmailField()
        password = serializers.CharField()

    class OutputSerializer(serializers.ModelSerializer):
        class Meta:
            model = BaseUser
            fields = ("id", "email", "is_active")

    def post(self, request):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)
        user = user_create(**input_serializer.validated_data)
        return Response(self.OutputSerializer(user).data)
```

### ネストシリアライザーでの入出力分離

**netbox** では、ViewSetのシリアライザーとは別に、書き込み専用の `WritableSerializer` を定義するパターンもある。

---

## 3. Pagination パターン

### 共通パターン: LimitOffsetPagination

全DRFプロジェクトが `LimitOffsetPagination` または `PageNumberPagination` を採用。

**採用リポジトリ:**
- **Styleguide** ✅ — カスタム `LimitOffsetPagination` + `get_paginated_response()` ラッパー関数
- **netbox** ✅ — カスタムページネーター（`utilities/paginator.py`）

```python
# Styleguide 式：共通ラッパー関数
def get_paginated_response(*, pagination_class, serializer_class, queryset, request, view):
    paginator = pagination_class()
    page = paginator.paginate_queryset(queryset, request, view=view)
    if page is not None:
        serializer = serializer_class(page, many=True)
        return paginator.get_paginated_response(serializer.data)
    serializer = serializer_class(queryset, many=True)
    return Response(data=serializer.data)


class LimitOffsetPagination(_LimitOffsetPagination):
    default_limit = 10
    max_limit = 50

    def get_paginated_response(self, data):
        return Response(OrderedDict([
            ("limit", self.limit),
            ("offset", self.offset),
            ("count", self.count),
            ("next", self.get_next_link()),
            ("previous", self.get_previous_link()),
            ("results", data),
        ]))
```

**推奨:** 共通の `pagination.py` に `LimitOffsetPagination` 派生クラス + `get_paginated_response()` ラッパーを定義。

---

## 4. Filter パターン

### django-filter の採用

| リポジトリ | 方式 | 詳細 |
|-----------|------|------|
| **Styleguide** ✅ | `django-filter` + `FilterSet` | `users/filters.py` に定義。`selectors.py` でFilterSetを利用 |
| **netbox** ✅ | 独自 `filtersets.py` | 各アプリに `filtersets.py` を配置。`FilterSet` を継承 |
| **realworld** ✅ | `django-filter` | 標準的な FilterBackend |
| **taiga** ✅ | 独自の `filters.py` | 各アプリに `filters.py` を定義 |

```python
# Styleguide 式
# users/filters.py
from django_filters import FilterSet
from .models import BaseUser

class BaseUserFilter(FilterSet):
    class Meta:
        model = BaseUser
        fields = ("id", "email", "is_admin")

# users/selectors.py
def user_list(*, filters=None):
    filters = filters or {}
    qs = BaseUser.objects.all()
    return BaseUserFilter(filters, qs).qs
```

---

## 5. Permission パターン

### デフォルトは AllowAny、必要なAPIだけ認証

```python
# Styleguide 式：ApiAuthMixin
class ApiAuthMixin:
    authentication_classes = [
        CsrfExemptedSessionAuthentication,
        SessionAsHeaderAuthentication,
        JSONWebTokenAuthentication,
    ]
    permission_classes = (IsAuthenticated,)

# 使用例
class UserDetailApi(ApiAuthMixin, APIView):
    ...
```

| リポジトリ | 方式 |
|-----------|------|
| **Styleguide** ✅ | `ApiAuthMixin` を継承するだけで認証必須に。デフォルトは全API公開 |
| **netbox** ✅ | `ObjectPermissionMixin` など詳細な権限システム。GlobalPreferences, ObjectLevel の2段階 |
| **realworld** ✅ | `IsAuthenticatedOrReadOnly` など標準パーミッション |
| **tutorial** ✅ | 標準パーミッション + カスタム `IsOwnerOrReadOnly` |

---

## 6. Exception Handler（共通エラーハンドリング）

**Styleguide** と **netbox** はアプリ全体の例外ハンドラを実装。

```python
# Styleguide: styleguide_example/api/exception_handlers.py
from rest_framework.views import exception_handler

def drf_default_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        response.data.clear()
        response.data["errors"] = []
        for field, value in response.data.items():
            ...
    return response
```

---

## 7. 推奨 API 共通基盤（apps/api/）

```
apps/api/
├── __init__.py
├── apps.py
├── pagination.py         # LimitOffsetPagination + get_paginated_response()
├── mixins.py             # ApiAuthMixin（認証）, CsrfExemptedSessionAuthentication 等
├── exception_handlers.py # 共通エラーハンドラ
├── filters.py            # 共通フィルターヘルパー
├── utils.py              # その他ユーティリティ
└── urls.py               # API ルートURL（/api/）
```

## 8. ルーター構成パターン

| リポジトリ | パターン |
|-----------|---------|
| **Styleguide** | `config/urls.py` → `styleguide_example/api/urls.py` → 各アプリの `urls.py` |
| **netbox** ⚡ | `api/dcim/`, `api/ipam/` のように各アプリの `api/urls.py` を include |
| **taiga** | 1つの `routers.py` に全ViewSetエンドポイントを集中管理 |
| **realworld** | 各アプリの `urls.py` を include |

**推奨:** netbox式の階層的ルーター構成
```
config/urls.py
  ├── api/  → apps/api/urls.py
  │   ├── users/  → apps/users/urls.py
  │   ├── posts/  → apps/posts/urls.py
  │   └── ...
  ├── admin/
  └── ...
```
