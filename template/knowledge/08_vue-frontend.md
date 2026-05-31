# Vue フロントエンド

## 1. フレームワークバージョン

| リポジトリ | Vue | 主要技術スタック |
|-----------|-----|----------------|
| **directus/app** ⚡ | **Vue 3** + TypeScript + Vite | Pinia, Vue Router, axios, SCSS, vue-i18n, Vitest |
| **vue-element-admin** | **Vue 2** + JavaScript + Vue CLI | Vuex, Vue Router, axios, Element UI, SCSS, Jest |
| **vue-realworld-example-app** | **Vue 2** + JavaScript + Vue CLI | Vuex, Vue Router, axios, SCSS, Jest |

**推奨:** **Vue 3 + TypeScript + Vite**（directus/app が最新かつ最も完成度が高い）

## 2. プロジェクト構成パターン

### directus/app 式（推奨）

```
frontend/
├── index.html
├── package.json
├── vite.config.ts          # Vite設定 + APIプロキシ
├── tsconfig.json
├── env.d.ts
├── src/
│   ├── main.ts             # エントリ: Pinia/Router/I18n 初期化
│   ├── App.vue             # ルートコンポーネント
│   ├── router/
│   │   └── index.ts        # ルート定義 + ナビゲーションガード
│   ├── api/                # APIクライアント集約（axios）
│   │   ├── client.ts       # axiosインスタンス + インターセプター
│   │   ├── auth.ts         # 認証API
│   │   └── users.ts        # ユーザーAPI
│   ├── stores/             # Pinia ストア（機能ごとに分割）
│   │   ├── auth.ts         # 認証状態
│   │   ├── user.ts         # ユーザー情報
│   │   └── app.ts          # アプリ共通状態
│   ├── composables/        # Composition API フック
│   │   ├── use-auth.ts     # 認証ロジック
│   │   └── use-notification.ts
│   ├── views/              # ページコンポーネント（機能ごとにディレクトリ）
│   │   ├── login/
│   │   ├── dashboard/
│   │   └── users/
│   ├── components/         # 共通コンポーネント
│   ├── layouts/            # レイアウトコンポーネント
│   ├── utils/              # ユーティリティ関数
│   ├── types/              # TypeScript 型定義
│   ├── styles/             # グローバルSCSS
│   └── assets/             # 静的アセット
```

### vue-element-admin 式（Vue 2）

```
src/
├── api/                    # API呼び出し集約
├── assets/
├── components/             # 共通コンポーネント
├── directive/              # カスタムディレクティブ
├── filters/                # フィルター
├── icons/                  # SVGアイコン
├── layout/                 # レイアウト（Sidebar, Navbar, AppMain）
├── router/                 # ルーター
├── store/                  # Vuex（modules/ で分割）
│   ├── modules/
│   │   ├── app.js
│   │   ├── user.js
│   │   ├── permission.js
│   │   └── settings.js
│   ├── getters.js
│   └── index.js
├── styles/
├── utils/
├── views/                  # ページコンポーネント
├── App.vue
├── main.js
└── permission.js           # ナビゲーションガード（ルート権限制御）
```

## 3. ルーター設計

### directus/app 式 ⚡

```typescript
// src/router/index.ts
import { createRouter, createWebHistory } from "vue-router";

export const routes = [
  {
    path: "/",
    redirect: "/dashboard",
  },
  {
    name: "login",
    path: "/login",
    component: () => import("@/views/login/LoginView.vue"),
    meta: { public: true },    // ← 認証不要のルート
  },
  {
    name: "dashboard",
    path: "/dashboard",
    component: () => import("@/views/dashboard/DashboardView.vue"),
    meta: { requiresAuth: true },  // ← 認証必須
  },
];

export const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

// ナビゲーションガード
router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore();

  if (to.meta.public) {
    return next();  // 公開ルートはそのまま
  }

  if (!authStore.isAuthenticated) {
    return next({ name: "login", query: { redirect: to.fullPath } });
  }

  return next();
});
```

### vue-realworld-example-app 式（Vue 2、遅延ロード）

```javascript
// src/router/index.js
import Vue from "vue";
import Router from "vue-router";

Vue.use(Router);

export default new Router({
  routes: [
    {
      path: "/",
      component: () => import("@/views/Home"),
      children: [
        { path: "", name: "home", component: () => import("@/views/HomeGlobal") },
        { path: "tag/:tag", name: "home-tag", component: () => import("@/views/HomeTag") },
      ],
    },
    { name: "login", path: "/login", component: () => import("@/views/Login") },
    { name: "article", path: "/articles/:slug", component: () => import("@/views/Article"), props: true },
  ],
});
```

## 4. 状態管理パターン

### Pinia（directus 式） ⚡

```typescript
// src/stores/auth.ts
import { defineStore } from "pinia";
import { authApi } from "@/api/auth";

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(localStorage.getItem("access_token"));

  const isAuthenticated = computed(() => !!token.value);

  async function login(email: string, password: string) {
    const response = await authApi.login(email, password);
    token.value = response.access_token;
    localStorage.setItem("access_token", response.access_token);
  }

  async function logout() {
    token.value = null;
    localStorage.removeItem("access_token");
    router.push("/login");
  }

  return { token, isAuthenticated, login, logout };
});
```

### Vuex（vue-element-admin / vue-realworld 式）

```javascript
// store/modules/user.js（Vuex）
const state = {
  token: getToken(),
  name: "",
  avatar: "",
  roles: [],
};
```

## 5. APIクライアントパターン

### axios + インターセプター（全Vueプロジェクト共通）

```typescript
// src/api/client.ts
import axios from "axios";
import { useAuthStore } from "@/stores/auth";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  headers: { "Content-Type": "application/json" },
});

// リクエストインターセプター: トークン自動付与
apiClient.interceptors.request.use((config) => {
  const authStore = useAuthStore();
  if (authStore.token) {
    config.headers.Authorization = `Bearer ${authStore.token}`;
  }
  return config;
});

// レスポンスインターセプター: 401でログアウト
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore();
      authStore.logout();
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

## 6. Vite プロキシ設定（directus 式）

```typescript
// vite.config.ts
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 8080,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        changeOrigin: true,
      },
    },
  },
  resolve: {
    alias: {
      "@": "/src",
    },
  },
});
```

## 7. テスト構成（directus 式）

```typescript
// vitest.config.ts（または vite.config.ts 内）
test: {
  globals: true,
  environment: "happy-dom",        // jsdom より高速
  include: ["src/**/*.test.ts"],
}
```

テストファイルはテスト対象の隣に配置（directus 式）
```
stores/
├── auth.ts
├── auth.test.ts        # ← テスト対象の隣に配置
├── user.ts
└── user.test.ts
```

## 8. i18n（directus 式の vue-i18n）

```typescript
// src/lang/index.ts
import { createI18n } from "vue-i18n";
import en from "./en.json";
import ja from "./ja.json";

export const i18n = createI18n({
  locale: "ja",
  fallbackLocale: "en",
  messages: { en, ja },
});
```

## 9. 推奨パッケージ一覧

| カテゴリ | パッケージ | 用途 |
|---------|-----------|------|
| フレームワーク | `vue` ^3.5 | UIフレームワーク |
| 言語 | `typescript` ^5.6 | 型安全 |
| ビルド | `vite` ^6.0 | 高速ビルド |
| ルーティング | `vue-router` ^4.5 | SPAルーティング |
| 状態管理 | `pinia` ^3.0 | 状態管理 |
| HTTP | `axios` ^1.7 | APIクライアント |
| UIライブラリ | `primevue` ^4.0 または `element-plus` ^2.9 | コンポーネント |
| CSS | `sass` ^1.80 | SCSS記述 |
| フォーム | `vee-validate` ^4.15 + `zod` ^3.23 | バリデーション |
| i18n | `vue-i18n` ^11.0 | 国際化 |
| テーブル | `@vueuse/core` ^12.0 | 便利なComposables集 |
| テスト | `vitest` ^3.0 + `happy-dom` ^17.0 | 単体テスト |
| Lint | `eslint` ^9.0 + `prettier` ^3.0 | コード品質 |
