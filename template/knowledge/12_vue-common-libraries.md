# Vue フロントエンド 共通基盤の調査

各Vueプロジェクトで共通化されている処理・ユーティリティを調査する。

## 調査対象

| リポジトリ | バージョン | 共通基盤ディレクトリ | 特徴 |
|-----------|----------|-------------------|------|
| **directus/app** ⚡ | Vue 3 + TS | `composables/`, `utils/`, `components/`, `directives/`, `stores/`, `styles/` | **最も充実・モダン**。Vue 3 Composition API フル活用 |
| **vue-element-admin** | Vue 2 + JS | `utils/`, `components/`, `directive/`, `filters/`, `store/` | 管理画面UIの共通化が豊富 |
| **vue-realworld-example-app** | Vue 2 + JS | `common/` | 最小構成。APIサービスとJWT管理のみ |

---

## 1. utils/ — ユーティリティ関数

### directus（最も充実：86ファイル + テストファイル）

#### フォーマット系
| ファイル | 内容 |
|---------|------|
| `format-date.ts` | 日付フォーマット（`date-fns` + `date-fns-tz`）。相対時間・タイムゾーン対応 |
| `format-duration-ms.ts` | ミリ秒の持続時間をフォーマット |
| `format-filesize.ts` | ファイルサイズを人間可読に（KB/MB/GB） |
| `format-number.ts` | 数値フォーマット |
| `format-items-count.ts` | アイテム数のフォーマット |
| `format-timeframe.ts` | 時間枠のフォーマット |
| `format-validation-structure.ts` | バリデーション結果の整形 |
| `format-field-function.ts` | フィールド関数のフォーマット |
| `parse-date.ts` | 日付文字列をパース |
| `localized-format.ts` | i18n対応 日付フォーマット |
| `localized-format-distance.ts` | i18n対応 相対時間（〜前） |
| `localized-format-distance-strict.ts` | i18n対応 厳密な相対時間 |

#### 文字列・変換系
| ファイル | 内容 |
|---------|------|
| `md.ts` | Markdown → HTML 変換 + XSS対策（`marked` + `dompurify`） |
| `user-name.ts` | ユーザー名表示（姓名→email→unknown のフォールバック） |
| `slugify.ts` | スラッグ生成（`@sindresorhus/slugify`） |
| `translate-literal.ts` | 翻訳リテラル解決 |
| `translate-object-values.ts` | オブジェクトの値の翻訳 |
| `get-literal-interpolated-translation.ts` | 補間付き翻訳取得 |

#### データ操作系
| ファイル | 内容 |
|---------|------|
| `validate-item.ts` | フィールド定義に基づくアイテムバリデーション |
| `parse-filter.ts` | フィルター条件のパース |
| `parse-preset.ts` | プリセット設定のパース |
| `merge-item-data.ts` | アイテムデータのマージ |
| `get-default-values-from-fields.ts` | フィールド定義からデフォルト値を抽出 |
| `apply-conditions.ts` | 条件付きフィールドの解決 |
| `clear-hidden-fields-by-condition.ts` | 条件で非表示のフィールドをクリア |
| `push-group-options-down.ts` | グループオプションの伝播 |
| `flatten-field-groups.ts` | フィールドグループのフラット化 |
| `flatten-grouped-collections.ts` | グループ化されたコレクションのフラット化 |

#### フィールド・型操作系
| ファイル | 内容 |
|---------|------|
| `field-utils.ts` | フィールド操作ユーティリティ |
| `get-js-type.ts` | 値のJS型を取得 |
| `get-local-type.ts` | Directus型 → ローカル型変換 |
| `get-special-for-type.ts` | 型に応じた特殊フラグ取得 |
| `get-default-display-for-type.ts` | 型に応じたデフォルト表示 |
| `get-default-interface-for-type.ts` | 型に応じたデフォルトUI |
| `get-related-collection.ts` | リレーション先コレクション解決 |
| `adjust-fields-for-displays.ts` | 表示用フィールド調整 |

#### URL・ルーティング系
| ファイル | 内容 |
|---------|------|
| `add-query-to-path.ts` | パスにクエリパラメータ追加 |
| `remove-query-from-path.ts` | パスからクエリパラメータ除去 |
| `parse-url.ts` | URL解析 |
| `normalize-url.ts` | URL正規化 |
| `get-root-path.ts` | ルートパス取得 |
| `get-route.ts` | ルート解決 |
| `get-asset-url.ts` | アセットURL生成 |
| `router-passthrough.ts` | ルーター通過用ユーティリティ |

#### エラー・通知系
| ファイル | 内容 |
|---------|------|
| `notify.ts` | **通知表示関数**（スナックバー）。`useNotificationsStore` をラップ |
| `unexpected-error.ts` | **予期せぬエラー処理**。通知表示＋コンソール出力 |
| `extract-error-code.ts` | エラーコード抽出 |

#### 認証系
| ファイル | 内容 |
|---------|------|
| `jwt-payload.ts` | JWTトークンのペイロードをデコード |

#### その他
| ファイル | 内容 |
|---------|------|
| `save-as-csv.ts` | コレクションをCSV出力（`@json2csv/plainjs` + `file-saver`） |
| `upload-file.ts` / `upload-files.ts` | ファイルアップロード |
| `fetch-all.ts` | 全ページ取得（ページネーション跨ぎ） |
| `is-hex.ts` | 16進数カラーコード判定 |
| `is-css-var.ts` | CSS変数判定 |
| `percentage.ts` | パーセンテージ計算 |
| `get-vue-component-name.ts` | Vueコンポーネント名取得 |
| `hide-drag-image.ts` | ドラッグ時のゴースト画像非表示 |
| `point-on-line.ts` | 線上の点計算（幾何学） |
| `vector2.ts` | 2次元ベクトル演算 |
| `timezones.ts` | タイムゾーン一覧 |
| `sync-ref-property.ts` | Refプロパティ同期 |
| `render-string-template.ts` | 文字列テンプレートレンダリング |
| `reconstruct-comparison-html.ts` | 比較用HTML再構築 |
| `should-show-comparison-diff.ts` | 差分表示判定 |
| `collect-folder-ids.ts` / `delete-folder.ts` | フォルダ操作 |
| `get-fields-in-group.ts` / `get-groups.ts` | グループフィールド操作 |
| `get-revision-fields.ts` | リビジョンフィールド取得 |
| `get-stringified-value.ts` | 値を文字列化 |
| `get-version-display-name.ts` | バージョン表示名取得 |
| `get-minimal-grid-class.ts` | 最小グリッドクラス計算 |
| `get-appearance.ts` | アピアランス設定取得 |
| `generate-favicon.ts` | ファビコン生成 |
| `get-date-fns-locale.ts` | `date-fns` ロケール取得 |
| `get-fullcalendar-locale.ts` | FullCalendar ロケール取得 |
| `localized-format.ts` 等 | i18n対応日付フォーマット |
| `query-to-gql-string.ts` | クエリ → GraphQL文字列変換 |
| `add-related-primary-key-to-fields.ts` | リレーション主キーフィールド追加 |

### vue-element-admin（10ファイル）

| ファイル | 内容 |
|---------|------|
| `request.js` | **axiosインスタンス** + インターセプター（トークン付与・エラーハンドリング） |
| `auth.js` | **トークン管理**（Cookie存取：`getToken`, `setToken`, `removeToken`） |
| `validate.js` | **バリデーション関数**（`validURL`, `validEmail`, `isExternal` 等） |
| `permission.js` | ロールベース権限チェック（`checkPermission`） |
| `index.js` | **汎用ユーティリティ**（以下を内包） |
| `index.js` → `parseTime()` | 日付フォーマット（`{y}-{m}-{d} {h}:{i}:{s}`形式） |
| `index.js` → `formatTime()` | 相対時間表示（〜分前、〜時間前） |
| `index.js` → `debounce()` | デバウンス |
| `index.js` → `deepClone()` | ディープコピー |
| `index.js` → `param()` / `param2Obj()` | URLパラメータ変換 |
| `index.js` → `html2Text()` | HTML → テキスト変換 |
| `index.js` → `toggleClass()` / `hasClass()` / `addClass()` / `removeClass()` | CSSクラス操作 |
| `index.js` → `getQueryObject()` | URLクエリ解析 |
| `index.js` → `byteLength()` | UTF-8バイト長計算 |
| `index.js` → `createUniqueString()` | ユニークID生成 |
| `open-window.js` | ウィンドウオープン |
| `get-page-title.js` | ページタイトル生成 |
| `scroll-to.js` | スクロール制御 |
| `error-log.js` | エラーログ収集 |
| `clipboard.js` | クリップボード操作 |

### vue-realworld-example-app（5ファイル）

| ファイル | 内容 |
|---------|------|
| `api.service.js` | **APIクライアント**（全API呼び出しを一元化 + HTTPメソッドごとのラッパー） |
| `jwt.service.js` | **JWT管理**（localStorage存取：`getToken`, `saveToken`, `destroyToken`） |
| `config.js` | **設定値**（API_URL等） |
| `date.filter.js` | 日付フィルター（Vue フィルター） |
| `error.filter.js` | エラーフィルター（Vue フィルター） |

---

## 2. composables/ — Composition API フック

### directus（50ファイル以上）

| composable | 内容 |
|-----------|------|
| `use-clipboard.ts` | クリップボード操作（`copyToClipboard`, `pasteFromClipboard`）。成功/失敗時に通知表示 |
| `use-page-size.ts` | ページサイズ選択（サーバーの制限値に応じて選択肢をフィルター） |
| `use-system.ts` | アプリ全体の依存性注入（Piniaストア・API・SDKを `provide`） |
| `use-event-listener.ts` | DOMイベントリスナー管理（`addEventListener`/`removeEventListener` をライフサイクルと連動） |
| `use-window-size.ts` | ウィンドウサイズのリアクティブ監視 |
| `use-navigation-guard.ts` | ナビゲーションガード管理 |
| `use-safe-redirect.ts` | 安全なリダイレクトURL検証 |
| `use-focus-trap-manager.ts` | フォーカストラップ管理 |
| `use-collab.ts` | コラボレーション編集 |
| `use-revision.ts` / `use-revisions.ts` | リビジョン管理 |
| `use-preset.ts` | プリセット適用 |
| `use-schema.ts` | スキーマ情報取得 |
| `use-relation-*.ts` | リレーション操作（m2o, o2m, m2m, m2a） |
| `use-alias-fields.ts` | エイリアスフィールド解決 |
| `use-field-tree.ts` | フィールドツリー構築 |
| `use-folders.ts` | フォルダ操作 |
| `use-template-data.ts` | テンプレートデータ解決 |
| `use-extension.ts` | 拡張機能解決 |
| `use-flows.ts` | フロー実行 |
| `use-version-query.ts` / `use-versions.ts` | バージョン管理 |
| `use-permissions/` | 権限チェック |
| `use-item/` | アイテムCRUD操作 |
| `use-tfa-setup.ts` | 2段階認証設定 |
| `use-license-form.ts` | ライセンスフォーム |
| `use-theme-configuration.ts` | テーマ設定 |
| `use-mime-type-filter.ts` | MIMEタイプフィルター |
| `use-auto-fit-text.ts` | テキスト自動サイズ調整 |
| `use-comparison-diff.ts` | 比較差分表示 |
| `use-dialog-route.ts` | ダイアログルート管理 |
| `use-edits-guard.ts` | 編集中の保護 |
| `use-fake-version-field.ts` | 擬似バージョンフィールド |
| `use-validation-error-details.ts` | バリデーションエラー詳細 |
| `use-reload-guard.ts` | リロード保護 |
| `use-layout-click-handler.ts` | レイアウトクリック処理 |
| `use-column-widths.ts` | カラム幅管理 |
| `use-visual-editing.ts` | ビジュアル編集 |
| `use-clipboard.ts` | クリップボード |

**composableの共通パターン:**

```typescript
// composables の典型的な構造
import { ref, computed } from 'vue';
import { notify } from '@/utils/notify';

export function useClipboard() {
    const isCopySupported = computed(() => !!navigator?.clipboard?.writeText);

    async function copyToClipboard(value: any) {
        try {
            await navigator.clipboard.writeText(
                typeof value === 'string' ? value : JSON.stringify(value)
            );
            notify({ title: 'コピーしました' });
            return true;
        } catch {
            notify({ type: 'error', title: 'コピーに失敗しました' });
            return false;
        }
    }

    return { isCopySupported, copyToClipboard };
}
```

---

## 3. stores/ — 状態管理

### directus — Pinia（機能ごとにファイル分割）

| ストア | 管理する状態 |
|-------|------------|
| `useUserStore` | ユーザー情報（ログインユーザー、権限） |
| `useServerStore` | サーバー情報（バージョン、設定） |
| `useNotificationsStore` | 通知キュー（スナックバー・ダイアログ） |
| `useCollectionsStore` | コレクション一覧 |
| `useFieldsStore` | フィールド定義 |
| `useRelationsStore` | リレーション定義 |
| `usePermissionsStore` | パーミッション |
| `usePresetsStore` | プリセット（表示設定の保存） |
| `useSettingsStore` | アプリ設定 |
| `useFlowsStore` | フロー定義 |
| `useInsightsStore` | インサイト |
| `useRequestsStore` | リクエストキュー |
| `useTranslationsStore` | 翻訳キャッシュ |
| `useFilesStore` | ファイル情報 |
| `useExtensionsStore` | 拡張機能 |
| `useLicenseStore` | ライセンス状態 |

```typescript
// Piniaストアの共通パターン（directus）
import { defineStore } from 'pinia';

export const useServerStore = defineStore('server', () => {
    const info = ref<ServerInfo>({ project: null, setupCompleted: false });

    const isSetupComplete = computed(() => !!info.value.setupCompleted);

    async function hydrate() {
        const response = await api.get('/server/info');
        info.value = response.data;
    }

    return { info, isSetupComplete, hydrate };
});
```

### vue-element-admin — Vuex（modules/ で分割）

```javascript
// store/modules/user.js（Vuex）
// store/modules/app.js       — アプリ共通状態
// store/modules/permission.js — ルート権限
// store/modules/settings.js   — 設定
// store/modules/tagsView.js   — タブビュー
// store/modules/errorLog.js   — エラーログ
```

### vue-realworld-example-app — Vuex（機能ごとにmodule + actions/mutations定数分離）

```javascript
// store/auth.module.js    — 認証
// store/article.module.js — 記事
// store/profile.module.js — プロフィール
// store/home.module.js    — ホーム
// store/settings.module.js— 設定
// store/actions.type.js   — アクション名定数
// store/mutations.type.js — ミューテーション名定数
```

---

## 4. components/ — 共通UIコンポーネント

### directus（76コンポーネント、全て `v-` プレフィックス）

```
VAvatar, VBadge, VButton, VCard, VCheckbox, VChip, VDatePicker,
VDialog, VDivider, VDrawer, VForm, VIcon, VImage, VInput,
VList, VMenu, VNotice, VOverlay, VPagination, VProgressCircular,
VRadio, VSelect, VSheet, VSkeletonLoader, VSlider, VTable,
VTabs, VTextarea, VUpload, VWorkspace, VError, VHighlight, ...
```

すべて `registerComponents()` でグローバル登録 → どのVueファイルでも `<v-button>` として使用可能。

### vue-element-admin（28コンポーネント、機能特化型）

```
Breadcrumb, Hamburger, Pagination, SvgIcon, ThemePicker,
Tinymce（リッチエディタ）, Upload, UploadExcel（Excelインポート）,
MarkdownEditor, ImageCropper, JsonEditor, Charts（グラフ）,
Kanban, Dropzone, ErrorLog, HeaderSearch, Screenfull, ...
```

---

## 5. directives/ — カスタムディレクティブ

### directus（7ディレクティブ）

| ディレクティブ | 内容 |
|-------------|------|
| `v-click-outside` | 要素外クリック検出 |
| `v-context-menu` | コンテキストメニュー |
| `v-focus` | 自動フォーカス |
| `v-input-auto-width` | 入力幅自動調整 |
| `v-md` | Markdownレンダリング |
| `v-tooltip` | ツールチップ表示 |
| `v-prevent-focusout` | フォーカスアウト防止 |

### vue-element-admin

```
// 権限制御ディレクティブなど
v-permission  — ロールベースの表示制御
```

---

## 6. constants/ — 定数

### directus

`constants.ts` にアプリ全体の定数を集約（アプリ名、ロゴ、フラグ等）。

ディレクトリ `constants/` にもカテゴリ別の定数ファイルを配置可能。

### vue-realworld-example-app

`common/config.js` に APIのベースURL等の設定値を集約。

---

## 7. styles/ — グローバルスタイル

### directus — SCSS + テーマシステム

```
styles/
├── main.scss           # エントリ（全スタイルをインポート）
├── _variables.scss     # カラー、サイズ、フォントの変数
├── _mixins.scss        # SCSSミックスイン
├── _global.scss        # グローバルスタイル
├── _typography.scss    # タイポグラフィ
└── themes/             # テーマ定義
```

### vue-element-admin — SCSS

```
styles/
├── index.scss          # エントリ
├── _variables.scss     # 変数
├── _mixin.scss         # ミックスイン
├── _transition.scss    # トランジション
├── sidebar.scss        # サイドバー
└── element-ui.scss     # Element UI オーバーライド
```

---

## 8. types/ — 型定義

### directus — アプリ内型定義ファイル

```
types/
├── index.ts            # アプリ内の型定義
├── notifications.ts    # 通知関連の型
├── versions.ts         # バージョン関連の型
└── ...                 # さらに外部パッケージ @directus/types も利用
```

---

## 9. filters/ — フィルター

### vue-element-admin

```javascript
// src/filters/index.js
// 日付フォーマット、文字列変換等のVueフィルター
```

### vue-realworld-example-app

```javascript
// src/common/date.filter.js  — 日付表示フィルター
// src/common/error.filter.js — エラーメッセージ整形フィルター
```

---

## 各リポジトリの共通基盤 比較総括

| カテゴリ | directus/app | vue-element-admin | vue-realworld |
|---------|-------------|------------------|---------------|
| utils ファイル数 | **86** | 10 | 5 |
| composables | **50+**（useXxx） | なし（Vue 2） | なし（Vue 2） |
| 状態管理 | Pinia（16ストア） | Vuex（6 module） | Vuex（5 module） |
| 共通コンポーネント | **76**（v- プレフィックス） | **28**（機能特化型） | 0 |
| カスタムディレクティブ | **7** | 1（v-permission） | 0 |
| APIクライアント | src/api/ に分割 | utils/request.js | common/api.service.js |
| 定数 | constants.ts | - | config.js |
| 型定義 | ✅ types/ | - | - |
| i18n | ✅ vue-i18n | - | - |
| テーマ | ✅ themes/ | - | - |
| テスト | ✅ 各ファイルに.test.ts併置 | ✅ Jest | ✅ Jest |
| CSS | SCSS + テーマ変数 | SCSS + Element UI変数 | SCSS |

---

## テンプレートで共通化すべき処理（推奨）

調査結果から、テンプレートの `frontend/src/` に以下の共通化を推奨する：

```
frontend/src/
├── api/                          # APIクライアント層
│   ├── client.ts                 # axiosインスタンス + インターセプター
│   ├── auth.ts                   # 認証API
│   └── users.ts                  # ユーザーAPI（エンドポイントごとにファイル）
│
├── composables/                  # ロジックの再利用
│   ├── use-auth.ts               # 認証状態管理
│   ├── use-clipboard.ts          # クリップボード
│   ├── use-page-size.ts          # ページサイズ制御
│   └── ...                       # プロジェクトに応じて追加
│
├── stores/                       # Pinia ストア
│   ├── auth.ts                   # 認証ストア
│   ├── user.ts                   # ユーザーストア
│   ├── notification.ts           # 通知ストア
│   ├── app.ts                    # アプリ共通状態
│   └── ...
│
├── utils/                        # 純粋関数の集合
│   ├── format-date.ts            # 日付フォーマット
│   ├── format-filesize.ts        # ファイルサイズ表示
│   ├── validate.ts               # バリデーション関数
│   ├── user-name.ts              # ユーザー名表示
│   ├── notify.ts                 # 通知ヘルパー
│   ├── jwt-payload.ts            # JWTデコード
│   └── ...
│
├── components/                   # 共通UIコンポーネント
│   ├── AppButton.vue
│   ├── AppCard.vue
│   ├── AppTable.vue
│   ├── AppPagination.vue
│   └── ...
│
├── directives/                   # カスタムディレクティブ
│   ├── index.ts                  # registerDirectives()
│   ├── click-outside.ts
│   ├── focus.ts
│   └── tooltip.ts
│
├── constants/                    # 定数
│   └── index.ts
│
├── types/                        # 型定義
│   └── index.ts
│
├── styles/                       # グローバルスタイル
│   ├── main.scss
│   ├── _variables.scss
│   └── _mixins.scss
│
├── router/                       # ルーター
│   └── index.ts
│
└── lang/                         # i18n（必要な場合）
    ├── index.ts
    ├── en.json
    └── ja.json
```

### 共通化の優先順位

| 優先度 | 共通化対象 | 理由 |
|-------|----------|------|
| ⭐⭐⭐ | `api/client.ts`（axios + インターセプター） | 全3プロジェクトで実装。API通信の基盤 |
| ⭐⭐⭐ | `stores/auth.ts`（認証ストア） | 全プロジェクトで認証状態管理が必要 |
| ⭐⭐⭐ | `utils/validate.ts`（バリデーション） | vue-element-admin, directus 両方で実装 |
| ⭐⭐ | `composables/use-clipboard.ts` | directusの優れた実装をそのまま流用可能 |
| ⭐⭐ | `utils/format-date.ts` | 全プロジェクトで日付表示が必要 |
| ⭐⭐ | `utils/notify.ts` | directusのパターンが簡潔で汎用的 |
| ⭐⭐ | `components/`（共通UI） | vue-element-adminの豊富なコンポーネント集が参考に |
| ⭐ | `directives/` | プロジェクトの規模に応じて追加 |
| ⭐ | `utils/jwt-payload.ts` | JWT認証採用時に有用 |
