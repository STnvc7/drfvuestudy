# テスト

## 1. テストフレームワーク

| リポジトリ | フレームワーク | 設定ファイル | カバレッジ |
|-----------|--------------|-------------|-----------|
| **Styleguide** | **pytest** + pytest-django | `pytest.ini` | あり |
| **netbox** | unittest（Django標準） | `pyproject.toml` の `[tool.coverage]` | あり（coverage.py） |
| **taiga** | **pytest** | `pytest.ini` | あり（`codecov.yaml`） |
| **realworld** | 標準テスト | なし | なし |
| **tutorial** | 標準テスト | なし | なし |

**推奨:** **pytest** + pytest-django（最も多くのリポジトリが採用）

## 2. pytest 設定パターン

### pytest.ini（taiga, Styleguide）

```ini
# pytest.ini（Styleguide式）
[pytest]
DJANGO_SETTINGS_MODULE = config.django.local
python_files = tests.py test_*.py *_tests.py
testpaths = styleguide_example
```

### pyproject.toml に記述するパターン（netbox式）

```toml
[tool.coverage.run]
source = ["apps/"]
concurrency = ["multiprocessing"]
parallel = true
sigterm = true

[tool.coverage.report]
skip_covered = true
omit = [
    "*/migrations/*",
    "*/tests/*",
]
```

## 3. テスト用 Factory パターン

**Styleguide** のみ明確な Factory パターンを実装。

```python
# styleguide_example/common/factories.py
import factory
from factory.django import DjangoModelFactory

class UserFactory(DjangoModelFactory):
    class Meta:
        model = "users.BaseUser"

    email = factory.Sequence(lambda n: f"user{n}@example.com")
    password = factory.PostGenerationMethodCall("set_password", "testpass123")
```

**推奨:** `factory_boy` を採用。`apps/common/factories.py` に全アプリのFactoryを集約するか、各アプリの `tests/factories.py` に配置。

## 4. テスト構成パターン

### Styleguide 式（各アプリの tests/ ディレクトリ）

```
users/
├── tests/
│   ├── __init__.py
│   ├── factories.py       # UserFactory
│   ├── test_apis.py       # APIエンドポイントのテスト
│   └── test_services.py   # サービスクラスのテスト
│   # selectors_test.py    # セレクターのテスト
```

### netbox 式（tests/ ディレクトリにまとめるパターン）

```
dcim/
├── tests/
│   ├── __init__.py
│   ├── test_api.py
│   ├── test_filters.py
│   ├── test_models.py
│   └── test_views.py
```

### 推奨

各アプリの `tests/` ディレクトリに以下のファイルを配置：

| ファイル | テスト対象 | 例 |
|---------|-----------|-----|
| `test_apis.py` | APIView / ViewSet | エンドポイントへのリクエスト・レスポンス |
| `test_services.py` | services.py | ビジネスロジックのユニットテスト |
| `test_selectors.py` | selectors.py | クエリロジックのユニットテスト |
| `test_models.py` | models.py | モデル制約・シグナル |
| `factories.py` | factory_boy定義 | 全テストで使い回すFactory |

## 5. Fakes パターン（Styleguide 独自）

サービス層のテストで依存関係をモックする代わりに、実際の軽量実装（fake）を使うパターン。

```python
# styleguide_example/common/tests/
class FakeMailService:
    def send(self, to, subject, body):
        self.sent = True
        self.to = to
        self.subject = subject
        self.body = body
```

## 6. Django TestCase の共通使用

全プロジェクトが `django.test.TestCase` または `rest_framework.test.APITestCase` を継承したテストクラスを使用。

```python
from rest_framework.test import APITestCase

class UserApiTests(APITestCase):
    def test_list_users(self):
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, 200)
```

## 7. 推奨 pytest 設定

```toml
# pyproject.toml
[tool.pytest.ini_options]
DJANGO_SETTINGS_MODULE = "config.settings.local"
python_files = ["test_*.py", "*_tests.py"]
testpaths = ["apps"]

[tool.coverage.run]
source = ["apps/"]
omit = ["*/migrations/*", "*/tests/*"]
```
