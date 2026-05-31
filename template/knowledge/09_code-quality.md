# コード品質（Lint / Format）

## 1. Python コード品質ツール

| ツール              | 採用リポジトリ                    | 用途                                              |
| ---------------- | -------------------------- | ----------------------------------------------- |
| **ruff** ⚡       | **Styleguide**, **netbox** | Lint + Format（Python）                           |
| **mypy**         | **Styleguide**             | 型チェック（django-stubs / djangorestframework-stubs） |
| **pre-commit** ⚡ | **Styleguide**, **netbox** | Gitフックによる自動チェック                                 |
| **flake8**       | taiga（setup.cfg に設定）       | Lint（レガシー）                                      |
| **isort**        | Styleguide（ruff内蔵）         | import順自動整列                                     |

**推奨:** **ruff** + **mypy** + **pre-commit**（Styleguide, netbox の両方が採用する現代的構成）

## 2. ruff 設定パターン

### Styleguide 式（pyproject.toml）

```toml
[tool.ruff]
line-length = 120
indent-width = 4
target-version = "py312"
exclude = ["migrations", ".venv", "node_modules"]

[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "I"]
ignore = ["E722"]

[tool.ruff.lint.isort]
case-sensitive = true

[tool.ruff.format]
quote-style = "double"
indent-style = "space"
```

### netbox 式（pyproject.toml）

```toml
[tool.ruff]
exclude = [".eggs", ".git", ".venv", "__pypackages__"]

[tool.pyright]
include = ["apps"]
exclude = ["**/node_modules", "**/__pycache__"]
reportMissingImports = true
reportMissingTypeStubs = false
```

## 3. mypy 設定（Styleguide）

```toml
# mypy.ini または pyproject.toml
[tool.mypy]
python_version = "3.12"
plugins =
    "mypy_django_plugin.plugin",
    "mypy_drf_plugin.plugin",

[tool.django-stubs]
django_settings_module = "config.settings.local"
```

## 4. pre-commit 設定

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.8.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.13.0
    hooks:
      - id: mypy
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
```

## 5. エディタ設定

### .editorconfig（directus, vue-element-admin が採用）

```ini
# .editorconfig
root = true

[*]
indent_style = space
indent_size = 4
end_of_line = lf
charset = utf-8
trim_trailing_whitespace = true
insert_final_newline = true

[*.md]
trim_trailing_whitespace = false
```

### .vscode/settings.json（directus が採用）

```json
{
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.fixAll.eslint": "explicit"
  },
  "typescript.tsdk": "node_modules/typescript/lib",
  "[python]": {
    "editor.defaultFormatter": "charliermarsh.ruff"
  }
}
```

## 6. フロントエンド コード品質（directus）

| ツール | 採用リポジトリ | 用途 |
|-------|--------------|------|
| **ESLint** ⚡ | directus, vue-element-admin, vue-realworld | JavaScript/TypeScript Lint |
| **Prettier** ⚡ | directus | コードフォーマッター |
| **Stylelint** | directus | SCSS/CSS Lint |
| **vue-tsc** ⚡ | directus | Vue SFC の型チェック |

### ESLint + Prettier 設定（directus 式）

```javascript
// eslint.config.js
// directus は flat config 形式（eslint 9.x）

// .prettierrc.json
{
  "semi": true,
  "singleQuote": false,
  "trailingComma": "all",
  "printWidth": 120,
  "tabWidth": 4
}
```

## 7. .gitignore 共通パターン

全リポジトリで共通する `.gitignore` の内容。

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
.venv/
venv/
*.sqlite3

# Node
node_modules/
dist/

# IDE
.idea/
.vscode/
*.swp

# Environment
.env
.env.local

# OS
.DS_Store
Thumbs.db

# Docker
.docker/
```

## 8. 推奨ツールチェーン

| レイヤー | ツール | 理由 |
|---------|-------|------|
| Python Lint | **ruff** | 高速。Formatも兼ねる。Styleguide/netbox実績 |
| Python 型 | **mypy** + **django-stubs** | Styleguideで採用。大規模開発で型安全が有効 |
| Git hook | **pre-commit** | コミット前に自動チェック。両リポジトリ実績 |
| Frontend Lint | **ESLint** (flat config) + **Prettier** | directus/vue-element-admin実績 |
| Frontend 型 | **vue-tsc** | Vue SFCの型チェック |
| CSS Lint | **Stylelint** | SCSSの品質維持 |
| Editor | **EditorConfig** + **VS Code settings** | チーム全体で一貫した設定 |
