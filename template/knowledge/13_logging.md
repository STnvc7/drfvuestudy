# ログ戦略の調査

各リポジトリがどのようにログを取っているかを調査する。

## 調査対象

| リポジトリ                 | 言語         | ログライブラリ            | 特徴                                       |
| --------------------- | ---------- | ------------------ | ---------------------------------------- |
| **Styleguide**        | Python     | **structlog**      | 3種類の出力形式切替。構造化ログ + Celery連携 + gunicorn連携 |
| **netbox**            | Python     | **logging**（標準）    | `configuration.py` でカスタマイズ可能。syslog対応    |
| **taiga-back**        | Python     | **logging**（標準）    | メール通知ハンドラ。カスタムログハンドラ                     |
| **directus/api**      | TypeScript | **pino**           | 高速。WebSocketリアルタイムログ。Express統合。認証情報自動マスク |
| **directus/app**      | Vue 3      | console + notify() | ユーザー向け通知と開発者向けログを分離                      |
| **vue-element-admin** | Vue 2      | console.log        | 特別な仕組みなし                                 |
| **vue-realworld**     | Vue 2      | console.log        | 特別な仕組みなし                                 |

---

## 1. Styleguide — structlog（Python・最もモダン）

**使用ライブラリ:** `structlog` + `django-structlog`

### 3つの出力形式を環境変数で切替

```python
# config/settings/loggers/settings.py
class LoggingFormat(Enum):
    DEV = "dev"       # 開発: 色付きコンソール出力（人間可読）
    JSON = "json"     # 本番: JSON形式（ログ集約ツール向け）
    LOGFMT = "logfmt" # 本番: logfmt形式（シンプルな構造化ログ）

LOGGING_FORMAT = env("LOGGING_FORMAT", default="dev")
```

### structlog のプロセッサーパイプライン

```python
# config/settings/loggers/setup.py
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,      # コンテキスト変数をマージ
        structlog.stdlib.filter_by_level,                # レベルフィルター
        structlog.processors.TimeStamper(fmt="iso"),    # ISO 8601 タイムスタンプ
        structlog.stdlib.add_logger_name,               # ロガー名
        structlog.stdlib.add_log_level,                 # ログレベル
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.StackInfoRenderer(),
        structlog.dev.set_exc_info,
        structlog.processors.CallsiteParameterAdder({   # 呼び出し元情報
            structlog.processors.CallsiteParameter.FILENAME,
            structlog.processors.CallsiteParameter.FUNC_NAME,
            structlog.processors.CallsiteParameter.LINENO,
        }),
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
    ],
)
```

### 実際のログ出力

```python
# 各モジュールでの使用例
import structlog

logger = structlog.get_logger(__name__)

# 通常ログ
logger.info("user_created", user_id=user.id, email=user.email)

# エラー
logger.error("payment_failed", order_id=order.id, amount=order.amount)

# 例外
try:
    process()
except Exception:
    log.exception("processing_error")

# コンテキスト付き（リクエストIDなどを自動付与）
# django-structlog の RequestMiddleware がリクエストごとに
# request_id, user_id, ip などを contextvars に設定
```

### Celery 連携

```python
# styleguide_example/tasks/celery.py
from django_structlog.celery import signals
from django_structlog.celery.steps import DjangoStructLogInitStep

# Celeryワーカーでも structlog が有効に
# タスクID・タスク名が自動でログに付与される
```

### 出力例（DEV形式）

```
2025-05-30T10:30:00.123456Z [info    ] user_created              user_id=42 email="user@example.com" module=users.apis func_name=post line=85
2025-05-30T10:30:01.456789Z [error   ] payment_failed            order_id=1001 amount=5000 module=orders.services func_name=process_payment line=120
```

---

## 2. netbox — 標準logging（Python）

**使用ライブラリ:** `logging`（Python標準）

### 設定は configuration.py に委譲

```python
# netbox/netbox/settings.py
LOGGING = getattr(configuration, 'LOGGING', {})  # ユーザーが自由にカスタマイズ
```

### 各モジュールでの使用例

```python
import logging

logger = logging.getLogger('netbox.auth.login')

# ログ出力
logger.debug("Login form validation was successful")
logger.info(f"User {request.user} successfully authenticated")
logger.warning("Maintenance mode enabled: disabling update of most recent login time")
logger.error(f"Error syncing data source: {e}")
```

### Job（バックグラウンドジョブ）でのログ

netbox はジョブフレームワーク内で `self.logger` を提供：

```python
# core/jobs.py
class SyncDataSourceJob(Job):
    def run(self):
        self.logger.debug(f"Found DataSource ID {datasource.pk}")
        self.logger.info(f"Syncing data source {datasource}")
        # ...
        self.logger.info("Syncing completed successfully")
```

---

## 3. taiga-back — 標準logging + カスタムハンドラ（Python）

**使用ライブラリ:** `logging`（Python標準）

### settings/common.py の設定

```python
LOGGING = {
    "version": 1,
    "disable_existing_loggers": True,
    "formatters": {
        "complete": {
            "format": "%(levelname)s:%(asctime)s:%(module)s %(message)s"
        },
        "simple": {
            "format": "%(levelname)s:%(asctime)s: %(message)s"
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "simple",
        },
        "mail_admins": {                    # ← エラーを管理者メールで通知
            "level": "ERROR",
            "filters": ["require_debug_false"],
            "class": "taiga.base.utils.logs.CustomAdminEmailHandler",
        },
    },
    "loggers": {
        "django.request": {
            "handlers": ["mail_admins", "console"],
            "level": "ERROR",
            "propagate": False,
        },
        "taiga.export_import": {
            "handlers": ["mail_admins", "console"],
            "level": "ERROR",
        },
        # ...
    },
}
```

### 各モジュールでの使用例

```python
import logging

logger = logging.getLogger(__name__)       # → "taiga.users.api"
logger = logging.getLogger('taiga.events')  # 名前空間指定
logger = logging.getLogger('taiga.export_import')  # 機能単位

logger.info("Export completed")
logger.error("Import failed: %s", str(e))
```

---

## 4. directus/api — pino（TypeScript・最も高速）

**使用ライブラリ:** `pino`（Node.js最速のロガー）+ `pino-http`（Express連携）+ `pino-pretty`（開発時）

### useLogger() によるシングルトンアクセス

```typescript
// api/src/logger/index.ts
import { pino } from 'pino';

export const useLogger = () => {
    if (_cache.logger) return _cache.logger;
    _cache.logger = createLogger();
    return _cache.logger;
};
```

### 3つの出力先を同時にサポート

```typescript
const streams = [];

// 1. コンソール出力
if (env['LOG_STYLE'] !== 'raw') {
    streams.push({
        stream: pinoPretty({ ignore: 'hostname,pid' }),  // 色付き
    });
} else {
    streams.push({ stream: process.stdout });              // JSON形式
}

// 2. WebSocket ログストリーム
if (env['WEBSOCKETS_LOGS_ENABLED']) {
    streams.push({
        level: wsLevel,
        stream: getLogsStream(pretty),  // ブラウザにリアルタイム配信
    });
}

return pino(mergedOptions, pino.multistream(streams));
```

### Express ミドルウェア統合

```typescript
// HTTPリクエスト/レスポンスの自動ログ
app.use(createExpressLogger());

// 出力例:
// [10:30:00] GET /items/users 200 12ms
// [10:30:01] POST /auth/login 401 3ms
```

### 実際のログ出力

```typescript
import { useLogger } from '../../logger/index.js';

const logger = useLogger();

logger.info('Starting bootstrap...');
logger.warn('AI DevTools is enabled but refused in production');
logger.error(err, 'Failed to initialize AI telemetry');
```

### セキュリティ（自動マスク）

```typescript
// 認証情報・Cookie は自動的に REDACTED_TEXT に置換
const pinoOptions = {
    redact: {
        paths: ['req.headers.authorization', 'req.headers.cookie'],
        censor: '[REDACTED]',
    },
};
```

### 環境変数で設定

```
LOG_LEVEL=info                    # ログレベル
LOG_STYLE=raw                     # raw=JSON / 未指定=色付き
LOGGER_LEVELS=custom:WARNING      # カスタムログレベルマッピング
WEBSOCKETS_LOGS_ENABLED=true      # WebSocketログ有効
WEBSOCKETS_LOGS_LEVEL=info        # WebSocketログレベル
LOG_HTTP_IGNORE_PATHS=/health     # 特定パスをログ除外
```

---

## 5. directus/app — ユーザー通知と開発者ログの分離（Vue 3）

directusのフロントエンドは **ユーザーに見せるログ** と **開発者向けログ** を明確に分離している。

### 開発者向け：console

```typescript
// main.ts
console.log(DIRECTUS_LOGO);                          // 起動ロゴ
console.info('Starting Directus...');                  // 起動通知
console.time('🕓 Application Loaded');                 // パフォーマンス計測
console.timeEnd('🕓 Application Loaded');              // 計測終了
console.group('✨ Project Information');               // グループ化
console.info(`Environment: ${import.meta.env.MODE}`);  // 環境情報
console.groupEnd();

// エラーハンドラ
app.config.errorHandler = (err, vm, info) => {
    console.warn(`[app-error] ${info}`);
    console.warn(err);
};
```

### ユーザー向け：notify()

```typescript
// utils/notify.ts（→ stores/notifications にラップ）
export function notify(notification: {
    title: string;
    type?: 'success' | 'error' | 'warning' | 'info';
    dialog?: boolean;
}) {
    store.add(notification);  // スナックバー/ダイアログとして表示
}

// 使用例
notify({ title: 'コピーしました' });           // 成功通知
notify({ type: 'error', title: 'エラーが発生しました' });  // エラー通知
```

### 予期せぬエラー：unexpectedError()

```typescript
// utils/unexpected-error.ts
export function unexpectedError(error: unknown) {
    console.warn(error);  // 開発者にはコンソール表示
    store.add({           // ユーザーにはエラーダイアログ
        title: i18n.global.t(`errors.${code}`),
        type: 'error',
        dialog: true,
        error,
    });
}
```

---

## 6. vue-element-admin / vue-realworld-example-app

**特別なログ機構はなく、console.log のみ。**

```javascript
// vue-element-admin: utils/request.js でのエラーハンドリング
service.interceptors.response.use(
    response => response,
    error => {
        console.log('err' + error);
        Message({ message: error.message, type: 'error' });
        return Promise.reject(error);
    }
);
```

---

## 各リポジトリ比較総括

| 観点 | Styleguide | netbox | taiga | directus/api | directus/app |
|------|-----------|--------|-------|-------------|-------------|
| **ライブラリ** | structlog | logging（標準） | logging（標準） | **pino** | console + notify |
| **出力形式** | DEV / JSON / LOGFMT切替 | 標準形式 | 標準形式 | 色付き / JSON切替 | - |
| **構造化ログ** | ✅ キーワード引数 | ✅ f-string | ✅ %書式 | ✅ 構造化オブジェクト | - |
| **HTTPアクセスログ** | ✅ django-structlog | ❌ 手動 | ❌ 手動 | ✅ pino-http自動 | - |
| **非同期タスク連携** | ✅ Celery自動 | ✅ RQ手動 | ✅ Celery手動 | - | - |
| **リアルタイム配信** | ❌ | ❌ | ❌ | ✅ WebSocket経由 | - |
| **認証情報マスク** | ❌ | ❌ | ❌ | ✅ 自動マスク | ✅ notifyのみ |
| **管理者メール通知** | ❌ | ❌ | ✅ | ❌ | - |
| **ユーザー通知UI** | - | - | - | - | ✅ スナックバー/ダイアログ |
| **環境変数制御** | ✅ LOGGING_FORMAT | ✅ LOGGING | - | ✅ LOG_LEVEL, LOG_STYLE等 | - |

---

## テンプレートでの推奨

### バックエンド（Python）

**structlog + django-structlog** を採用する（Styleguide 式）。
理由：構造化ログ、出力形式切替、Celery連携、HTTPアクセスログ対応が1つのライブラリで完結する。

```python
# pyproject.toml
dependencies = [
    "structlog>=24.0",
    "django-structlog>=8.0",
]
```

```python
# config/settings/base.py
INSTALLED_APPS = [
    "django_structlog",
    # ...
]

MIDDLEWARE = [
    "django_structlog.middlewares.RequestMiddleware",
    # ...
]

# config/settings/loggers.py（Styleguide 式を簡略化）
import structlog

structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.filter_by_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.CallsiteParameterAdder({
            structlog.processors.CallsiteParameter.FILENAME,
            structlog.processors.CallsiteParameter.FUNC_NAME,
            structlog.processors.CallsiteParameter.LINENO,
        }),
        structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
    ],
)

LOGGING = {
    "version": 1,
    "formatters": {
        "json": {
            "()": structlog.stdlib.ProcessorFormatter,
            "processor": structlog.processors.JSONRenderer(),
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "json" if not DEBUG else "dev",
        },
    },
    "loggers": {
        "django_structlog": {"handlers": ["console"], "level": "INFO"},
    },
}
```

### フロントエンド（Vue 3）

directus/app 式の **console と notify() の棲み分け** を採用。

| 対象 | 手段 | 例 |
|------|------|-----|
| 開発者デバッグ | `console.log/info/warn/error` | APIレスポンス内容、状態変化 |
| ユーザー通知 | `notify()` → スナックバー表示 | 保存成功、エラー発生 |
| 予期せぬエラー | `unexpectedError()` → ダイアログ + console | サーバーエラー、ネットワーク障害 |
