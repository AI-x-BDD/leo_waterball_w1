# 範例

## 規範官方範例

> 來源：<https://www.conventionalcommits.org/en/v1.0.0/#examples>

description 加上 breaking change footer：
```
feat: allow provided config object to extend other configs

BREAKING CHANGE: `extends` key in config file is now used for extending other config files
```

用 `!` 標示 breaking change：
```
feat!: send an email to the customer when a product is shipped
```

scope 加上 `!`：
```
feat(api)!: send an email to the customer when a product is shipped
```

`!` 和 BREAKING CHANGE footer 並用：
```
feat!: drop support for Node 6

BREAKING CHANGE: use JavaScript features not available in Node 6.
```

沒有 body：
```
docs: correct spelling of CHANGELOG
```

有 scope：
```
feat(lang): add Polish language
```

多段 body 加上多個 footer：
```
fix: prevent racing of requests

Introduce a request id and a reference to latest request. Dismiss
incoming responses other than from latest request.

Remove timeouts which were used to mitigate the racing issue but are
obsolete now.

Reviewed-by: Z
Refs: #123
```

## 中文專案的範例

專案歷史以中文為主時，description 和 body 用中文，關鍵字保留英文：

```
fix(購物車): 修正數量為 0 時仍可結帳的問題

原本只在前端檢查數量，直接呼叫 API 就能繞過。
改在後端的結帳流程中驗證每個品項的數量必須大於 0。

Refs: #87
```

```
feat(api)!: 訂單查詢改為分頁回傳

BREAKING CHANGE: GET /orders 不再一次回傳全部訂單，改為回傳
{ items, nextCursor }，呼叫端需要依 nextCursor 取得下一頁。
```

## 錯誤與修正對照

| 錯誤寫法 | 問題 | 修正 |
|---|---|---|
| `feat:add login` | 冒號後缺空格（第 1 條） | `feat: add login` |
| `feat : add login` | type 和冒號之間不能有空格 | `feat: add login` |
| `feat!(api): drop v1` | `!` 必須緊接在冒號前（第 13 條） | `feat(api)!: drop v1` |
| `fix(): typo` | scope 是空的 | `fix: typo` |
| `add login page` | 沒有 type | `feat: add login page` |
| `fix: bug` | 符合格式，但 description 沒有資訊量 | `fix: handle null user in profile page` |
| header 的下一行直接接 body | body 前要空一行（第 6 條） | 在 header 和 body 之間加空行 |
| `breaking change: remove X` | footer 中必須是大寫的 `BREAKING CHANGE`（第 12 條） | `BREAKING CHANGE: remove X` |
| `Reviewed by: Z` | footer token 的空格要用 `-` 取代（第 9 條） | `Reviewed-by: Z` |
| 刪除公開 API，卻寫成 `refactor: remove old api` | 漏標 breaking change（第 11 條） | `refactor!: remove old api`，加上 `BREAKING CHANGE:` 說明如何遷移 |
| `Revert "feat: add login"`（`git revert` 的預設訊息） | 不是以 type 開頭 | 見 `edge-cases.md` 的 revert 段落 |
