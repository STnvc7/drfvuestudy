# 共通基盤（Common / Utilities / Base）の調査

各リポジトリが共通基盤としてどのような処理を共通化しているかを調査する。

## 調査対象

| リポジトリ | 共通基盤ディレクトリ | 特徴 |
|-----------|-------------------|------|
| **Styleguide** | `styleguide_example/common/`, `styleguide_example/api/` | 厳選された最小限の共通化。`model_update()` が秀逸 |
| **netbox** | `netbox/utilities/` | **最も充実**。50ファイル以上のユーティリティ集。プラグイン機構も内包 |
| **taiga-back** | `taiga/base/`, `taiga/base/api/`, `taiga/base/utils/` | DRFに似た独自フレームワーク。ViewSet基底・例外・Responseを完全自作 |
| **realworld** | `conduit/apps/core/` | 最小構成。基底モデルと例外ハンドラのみ |

---

## 1. 基底モデル（Base Model）

**3/4 のリポジトリ** が abstract な基底モデルを用意している。

```python
# Styleguide: styleguide_example/common/models.py
class BaseModel(models.Model):
    created_at = models.DateTimeField(db_index=True, default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True


# realworld: conduit/apps/core/models.py
class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True
        ordering = ['-created_at', '-updated_at']


# netbox: 独自の基底モデルは utilities/ にはないが、
#        各モデルが created / created_by / updated / updated_by を持つ
```

| リポジトリ | 基底モデル | フィールド |
|-----------|-----------|-----------|
| **Styleguide** ✅ | `BaseModel` | created_at, updated_at |
| **realworld** ✅ | `TimestampedModel` | created_at, updated_at (ordering付き) |
| **taiga** | なし（各モデルが個別に定義） | - |
| **netbox** | utilities/ にはなし | 各アプリで定義 |

---

## 2. 汎用CRUDヘルパー

### model_update() — Styleguide

`services.py` から呼ばれる汎用アップデート関数。**変更があったフィールドだけをUPDATEする** のが特徴。

```python
# styleguide_example/common/services.py
from typing import Any, Dict, List, Tuple
from django.db import models

def model_update(
    *, instance: DjangoModelType,
    fields: List[str],
    data: Dict[str, Any],
    auto_updated_at=True
) -> Tuple[DjangoModelType, bool]:
    """
    指定された fields のうち、data に存在し、かつ値が変わっているものだけを更新。
    m2m フィールドも対応。updated_at の自動更新あり。
    """
    has_updated = False
    m2m_data = {}
    update_fields = []

    model_fields = {field.name: field for field in instance._meta.get_fields()}

    for field in fields:
        if field not in data:
            continue
        model_field = model_fields.get(field)
        assert model_field is not None, f"{field} is not part of {instance.__class__.__name__} fields."

        if isinstance(model_field, models.ManyToManyField):
            m2m_data[field] = data[field]
            continue

        if getattr(instance, field) != data[field]:
            has_updated = True
            update_fields.append(field)
            setattr(instance, field, data[field])

    if has_updated:
        if auto_updated_at and "updated_at" in model_fields and "updated_at" not in update_fields:
            update_fields.append("updated_at")
            instance.updated_at = timezone.now()
        instance.full_clean()
        instance.save(update_fields=update_fields)

    for field_name, value in m2m_data.items():
        related_manager = getattr(instance, field_name)
        related_manager.set(value)
        has_updated = True

    return instance, has_updated
```

**使用例:**

```python
def user_update(*, user: BaseUser, data) -> BaseUser:
    fields = ["first_name", "last_name", "email"]
    user, has_updated = model_update(instance=user, fields=fields, data=data)
    # 副作用（メール送信等）はここに書く
    if has_updated:
        send_notification(user)
    return user
```

### get_object() — Styleguide

`get_object_or_404` の None-safe 版。

```python
# styleguide_example/common/utils.py
from django.http import Http404
from django.shortcuts import get_object_or_404

def get_object(model_or_queryset, **kwargs):
    try:
        return get_object_or_404(model_or_queryset, **kwargs)
    except Http404:
        return None
```

---

## 3. API 基底（Mixin, Pagination, Exception Handler）

### ApiAuthMixin — Styleguide

```python
# styleguide_example/api/mixins.py
class ApiAuthMixin:
    authentication_classes = [
        CsrfExemptedSessionAuthentication,
        SessionAsHeaderAuthentication,
        JSONWebTokenAuthentication,
    ]
    permission_classes = (IsAuthenticated,)
```

### Pagination + get_paginated_response() — Styleguide

```python
# styleguide_example/api/pagination.py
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

### Exception Handler — Styleguide / realworld / taiga

**3/4 のリポジトリ** がカスタム例外ハンドラを実装。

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


# realworld: conduit/apps/core/exceptions.py
def core_exception_handler(exc, context):
    response = exception_handler(exc, context)
    handlers = {
        'NotFound': _handle_not_found_error,
        'ValidationError': _handle_generic_error,
    }
    exception_class = exc.__class__.__name__
    if exception_class in handlers:
        return handlers[exception_class](exc, context, response)
    return response
```

| リポジトリ | 例外ハンドラ | ファイル |
|-----------|-------------|---------|
| **Styleguide** ✅ | `drf_default_exception_handler()` | `api/exception_handlers.py` |
| **realworld** ✅ | `core_exception_handler()` | `core/exceptions.py` |
| **taiga** ✅ | `exception_handler()` + `APIException`階層 | `base/exceptions.py` |
| **netbox** | standard DRF | - |

---

## 4. カスタム例外クラス

### taiga-back の例外階層（最も充実）

```
APIException (status_code, default_detail)
├── ParseError (400)
├── AuthenticationFailed (401)
├── NotAuthenticated (401)
├── PermissionDenied (403)
├── MethodNotAllowed (405)
├── NotAcceptable (406)
├── UnsupportedMediaType (415)
├── Throttled (429)
├── BaseException (400)
│   ├── NotFound (404)
│   ├── NotSupported (405)
│   ├── BadRequest (400)
│   │   ├── WrongArguments
│   │   ├── RequestValidationError
│   │   ├── IntegrityError
│   │   └── PreconditionError (412)
│   └── Blocked (451)
├── NotEnoughSlotsForProject
└── PermissionDenied (403) ← DRF再エクスポート
```

### netbox の例外

```python
# netbox/utilities/exceptions.py
class AbortTransaction(Exception):    # DBロールバック用
class AbortRequest(Exception):        # リクエスト中断（シグナル等から）
class AbortScript(Exception):         # スクリプト中断
class PermissionsViolation(Exception): # 権限違反
class PreconditionFailed(APIException): # HTTP 412
class RQWorkerNotRunningException(APIException): # RQワーカー未起動
```

---

## 5. Response / Renderer ユーティリティ

### taiga-back の Response クラス群（最も充実）

`taiga/base/response.py` に **各HTTPステータスに対応したResponseクラス** を網羅。

```python
Response (基底)
├── Ok (200)
├── Created (201)
├── Accepted (202)
├── NoContent (204)
├── MultipleChoices (300)
├── SeeOther (303)
├── TemporaryRedirect (307)
├── BadRequest (400)
├── Unauthorized (401)
├── Forbidden (403)
├── NotFound (404)
├── MethodNotAllowed (405)
├── NotAcceptable (406)
├── Conflict (409)
├── Gone (410)
├── PreconditionFailed (412)
├── UnsupportedMediaType (415)
├── TooManyRequests (429)
├── InternalServerError (500)
└── NotImplemented (501)
```

### realworld の JSONRenderer

```python
# conduit/apps/core/renderers.py
class ConduitJSONRenderer(JSONRenderer):
    object_label = 'object'
    pagination_object_label = 'objects'
    pagination_count_label = 'count'

    def render(self, data, ...):
        if data.get('results') is not None:
            # ページネーション: { "objects": [...], "count": 100 }
            return json.dumps({
                self.pagination_object_label: data['results'],
                self.pagination_count_label: data['count']
            })
        elif data.get('errors') is not None:
            return super().render(data)
        else:
            # 単一オブジェクト: { "object": {...} }
            return json.dumps({self.object_label: data})
```

---

## 6. フィルター / FilterSet ユーティリティ

### netbox — デコレーターによるFilterSet登録

```python
# netbox/utilities/filtersets.py
from netbox.registry import registry

def register_filterset(filterset_class):
    """FilterSet をアプリケーションレジストリに自動登録"""
    model = filterset_class._meta.model
    label = f'{model._meta.app_label}.{model._meta.model_name}'
    registry['filtersets'][label] = filterset_class
    return filterset_class
```

### Styleguide — selectors 内で FilterSet を直接利用

```python
# users/selectors.py
def user_list(*, filters=None) -> QuerySet[BaseUser]:
    filters = filters or {}
    qs = BaseUser.objects.all()
    return BaseUserFilter(filters, qs).qs
```

---

## 7. 型ユーティリティ

### Styleguide — DjangoModelType (TypeVar)

```python
# styleguide_example/common/types.py
from typing import TypeVar
from django.db import models

DjangoModelType = TypeVar("DjangoModelType", bound=models.Model)
```

`model_update()` の型ヒントで使用 → `instance: DjangoModelType`

---

## 8. テスト用 Factory

### Styleguide — factory_boy

```python
# styleguide_example/common/factories.py
import factory

class RandomModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = RandomModel
    end_date = factory.LazyAttribute(lambda self: faker.date_object())
    start_date = factory.LazyAttribute(lambda self: faker.date_object(end_datetime=self.end_date))
```

---

## 9. フィールドユーティリティ

### netbox — カスタムDBフィールド

```python
# netbox/utilities/fields.py
class ColorField(models.CharField):
    """6桁のRGBカラーコードを保持するフィールド"""
    default_validators = [ColorValidator]
    max_length = 6

class NaturalOrderingField(models.CharField):
    """自然順ソート用に正規化した値を保持"""
    def __init__(self, target_field, naturalize_function, *args, **kwargs):
        self.target_field = target_field
        self.naturalize_function = naturalize_function

class CounterCacheField(models.PositiveIntegerField):
    """関連オブジェクト数のキャッシュ"""

class GenericArrayForeignKey:
    """GenericForeignKey の配列版"""

class RestrictedGenericForeignKey:
    """制限付き GenericForeignKey"""
```

---

## 10. バリデーター

### netbox — 共通バリデーター群

```python
# netbox/utilities/validators.py
class ColorValidator(RegexValidator):
    regex = '^[0-9a-f]{6}$'

class EnhancedURLValidator(URLValidator):
    """設定ファイルで許可されたスキームのみ通すURLバリデーター"""

class ExclusionValidator(BaseValidator):
    """指定された値以外を許可"""

class MultipleOfValidator(BaseValidator):
    """指定された倍数のみ許可"""

def validate_regex(value):
    """正規表現として有効かをチェック"""
```

---

## 11. その他ユーティリティ関数

### 全リポジトリ共通で見られたユーティリティ

| カテゴリ | Styleguide | netbox | taiga |
|---------|-----------|--------|-------|
| 設定チェック | `assert_settings()` | - | - |
| スラッグ生成 | - | - | `utils/slug.py` |
| 色生成 | - | - | `utils/colors.py` |
| 時刻 | - | `datetime.py` | `utils/time.py` |
| 文字列操作 | - | `string.py` | `utils/text.py` |
| JSON | - | `json.py` | `utils/json.py` |
| URL | - | `urls.py` | `utils/urls.py` |
| リクエスト | - | `request.py` | - |
| QuerySet | - | `querysets.py`, `query.py` | `utils/db.py` |
| キャッシュ | - | `counters.py` | - |
| セキュリティ | - | `security.py` | - |
| ファイル操作 | - | - | `utils/files.py` |
| テーブル | - | `tables.py` | - |
| エクスポート | - | `export.py` | - |
| HTML | - | `html.py` | - |

---

## 12. netbox utilities/ 全ファイル一覧

**netbox が最も網羅的** なので参考にする：

| ファイル | 内容 |
|---------|------|
| `api.py` | API基底（`IsSuperuser`, `get_serializer_for_model`, `get_graphql_type_for_model`） |
| `choices.py` | 選択肢ユーティリティ |
| `constants.py` | 定数 |
| `conversion.py` | 型変換 |
| `counters.py` | キャッシュカウンター |
| `data.py` | データ操作 |
| `datetime.py` | 日時ユーティリティ |
| `error_handlers.py` | エラーハンドラ |
| `exceptions.py` | 例外クラス |
| `export.py` | エクスポート |
| `fields.py` | カスタムモデルフィールド |
| `filters.py` | フィルターヘルパー |
| `filtersets.py` | FilterSet登録デコレーター |
| `forms/` | フォーム関連 |
| `html.py` | HTML生成 |
| `htmx.py` | HTMXヘルパー |
| `jinja2.py` | Jinja2環境 |
| `jobs.py` | バックグラウンドジョブ |
| `json.py` | JSONユーティリティ |
| `jsonschema.py` | JSON Schema検証 |
| `markdown.py` | Markdown変換 |
| `migration.py` | マイグレーションヘルパー |
| `mptt.py` | MPTT（階層構造） |
| `ordering.py` | 並び替え |
| `paginator.py` | `EnhancedPaginator` |
| `password_validation.py` | パスワード検証 |
| `permissions.py` | 権限解決 |
| `prefetch.py` | プリフェッチ最適化 |
| `proxy.py` | プロキシ設定 |
| `query.py` | クエリビルダー |
| `query_functions.py` | DB関数 |
| `querydict.py` | QueryDict操作 |
| `querysets.py` | カスタムQuerySet |
| `relations.py` | リレーション解決 |
| `release.py` | リリース情報 |
| `request.py` | リクエストヘルパー |
| `rqworker.py` | RQワーカー管理 |
| `security.py` | セキュリティ |
| `serialization.py` | シリアライズ/デシリアライズ |
| `serializers/` | シリアライザー基底 |
| `socks.py` | SOCKSプロキシ |
| `string.py` | 文字列操作 |
| `tables.py` | テーブルレンダリング |
| `templatetags/` | テンプレートタグ |
| `templates/` | テンプレート |
| `testing/` | テストユーティリティ |
| `tests/` | テスト |
| `tracking.py` | 変更追跡 |
| `urls.py` | URL解決 |
| `validators.py` | バリデーター |
| `views.py` | Viewミックスイン |

---

## テンプレートで共通化すべき処理（推奨）

調査結果から、テンプレートの `apps/common/` と `apps/api/` に以下の共通化を推奨する：

```
apps/common/                  # ドメイン共通
├── __init__.py
├── apps.py
├── models.py                 # BaseModel (created_at, updated_at)
├── services.py               # model_update() 汎用更新関数
├── types.py                  # DjangoModelType (TypeVar)
├── utils.py                  # get_object(), make_mock_object(), assert_settings()
├── factories.py              # テスト用Factoryの基底
└── tests/
    ├── __init__.py
    └── factories.py

apps/api/                     # API共通
├── __init__.py
├── apps.py
├── pagination.py             # LimitOffsetPagination + get_paginated_response()
├── mixins.py                 # ApiAuthMixin
├── exception_handlers.py     # 共通例外ハンドラ
├── exceptions.py             # カスタム例外クラス（必要な場合）
├── filters.py                # 共通フィルターヘルパー
├── renderers.py              # カスタムJSONRenderer（必要に応じて）
├── urls.py                   # APIルート
└── tests/
    ├── __init__.py
    └── test_pagination.py
```
