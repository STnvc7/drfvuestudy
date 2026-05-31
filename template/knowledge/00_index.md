# DRF + Vue テンプレート 共通知識マップ

## 概要

このディレクトリは、以下のリポジトリの調査から抽出した「共通して使われている機能・クラス・設定」をカテゴリ別にまとめたものです。
テンプレート作成時の設計判断に利用します。

## 調査対象リポジトリ

| # | リポジトリ | 種別 | 特徴 |
|---|-----------|------|------|
| 1 | **Django-Styleguide-Example** | Django DRF | ★最重要。HackSoftのスタイルガイド実装例。services/selectors分離、Input/OutputSerializer |
| 2 | **netbox** | Django DRF | 大規模Django+DRFプロジェクト。utilities集約、設定ファイル設計、プラグイン機構 |
| 3 | **taiga-back** | Django（独自API） | 大規模Djangoプロジェクト。ルーター集中管理、設定分離、アプリ構成パターン |
| 4 | **django-realworld-example-app** | Django DRF | シンプルなDRF構成例 |
| 5 | **rest-framework-tutorial** | Django DRF | DRF公式チュートリアル |
| 6 | **directus (app)** | Vue 3 + TypeScript | モダンVueフロントエンド。Pinia/Composables/Router設計 |
| 7 | **vue-element-admin** | Vue 2 | 管理画面テンプレート。APIレイヤー、Vuexモジュール |
| 8 | **vue-realworld-example-app** | Vue 2 | Vue標準構成例。ルート遅延ロード |

## カテゴリ一覧

| ファイル | カテゴリ | 主な対象リポジトリ |
|---------|---------|-------------------|
| [01_python-django-setup.md](01_python-django-setup.md) | Python/Django 共通セットアップ | Styleguide, netbox, taiga, realworld, tutorial |
| [02_drf-patterns.md](02_drf-patterns.md) | DRF 共通パターン | Styleguide, netbox, realworld, tutorial |
| [03_authentication.md](03_authentication.md) | 認証・認可 | Styleguide, netbox, taiga |
| [04_database.md](04_database.md) | データベース | taiga, Styleguide, netbox |
| [05_testing.md](05_testing.md) | テスト | Styleguide, netbox, taiga |
| [06_docker.md](06_docker.md) | Docker 開発環境 | Styleguide, taiga, netbox, directus |
| [07_async-tasks.md](07_async-tasks.md) | 非同期処理（Celery） | taiga, Styleguide |
| [08_vue-frontend.md](08_vue-frontend.md) | Vue フロントエンド | directus, vue-element-admin, vue-realworld |
| [09_code-quality.md](09_code-quality.md) | コード品質（Lint/Format） | Styleguide, netbox, directus |
| [10_api-documentation.md](10_api-documentation.md) | API ドキュメント | netbox |
| [11_common-libraries.md](11_common-libraries.md) | 共通基盤（Common/Utilities/Base） | Styleguide, netbox, taiga, realworld |
| [12_vue-common-libraries.md](12_vue-common-libraries.md) | Vue フロントエンド 共通基盤 | directus, vue-element-admin, vue-realworld |
| [13_logging.md](13_logging.md) | ログ戦略 | Styleguide, netbox, taiga, directus |

## 凡例

- ✅ 採用 / 利用あり
- ⚡ ベストプラクティス（テンプレートで推奨）
- 🔧 代替手段あり
