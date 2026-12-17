# type 與 scope 的選擇

## 三個來源的定位

| 來源 | 地位 | 內容 |
|---|---|---|
| [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) | **本 skill 強制遵守** | 只定義 `feat`、`fix`，其他 type 允許但不限定 |
| [Angular commit 規範](https://github.com/angular/angular/blob/22b96b9/CONTRIBUTING.md#-commit-message-guidelines) | 參考 | `build` `ci` `docs` `feat` `fix` `perf` `refactor` `style` `test`，revert 另外處理 |
| [@commitlint/config-conventional](https://github.com/conventional-changelog/commitlint/tree/master/%40commitlint/config-conventional) | 參考（專案有用 commitlint 時才強制） | Angular 的清單再加上 `chore`、`revert` |

規範沒有限制 type 清單，因此以下的常用 type 是「建議詞彙」。專案歷史有自己的慣用 type 時，以專案為準。

## 常用 type 對照

| type | 意義（綜合 Angular 與 commitlint 的定義） | SemVer | 例子 |
|---|---|---|---|
| `feat` | 新功能 | MINOR | 新增匯出 CSV 功能 |
| `fix` | 修正 bug | PATCH | 修正時區造成的日期錯誤 |
| `docs` | 只改文件 | — | 修正 README 錯字 |
| `style` | 不影響程式碼意義的改動（空白、格式、分號） | — | 跑 formatter |
| `refactor` | 既不是修 bug 也不是加功能的程式碼改動 | — | 抽出共用函式 |
| `perf` | 提升效能的程式碼改動 | — | 加上快取 |
| `test` | 新增缺少的測試，或修正既有測試 | — | 補上邊界條件測試 |
| `build` | 建置系統或外部依賴的改動（例如 npm、gulp） | — | 升級 webpack |
| `ci` | CI 設定檔與腳本的改動（例如 GitHub Actions） | — | 新增 lint workflow |
| `chore` | 其他不動到原始碼或測試的雜項 | — | 更新 .gitignore |
| `revert` | 撤銷先前的 commit | — | 見 `edge-cases.md` |

注意：`style` 指的是**程式碼格式**，不是 CSS 或 UI 樣式。修改畫面外觀是使用者看得到的變化，依情況用 `feat` 或 `fix`。

## 判斷流程

1. 這個改動會讓既有使用者升級後壞掉嗎？會的話，不論選哪個 type，都要加 `!` 或 `BREAKING CHANGE` footer。
2. 修正了原本不符合預期的行為？選 `fix`。
3. 使用者多了以前做不到的事？選 `feat`。
4. 以上皆非，就依改動的性質從其他 type 挑：只動文件選 `docs`，只動測試選 `test`，只動 CI 選 `ci`，依此類推。
5. 一個 commit 同時符合好幾項？優先考慮拆 commit（見 SKILL.md 步驟 3）。

### 容易混淆的情況

| 情境 | 建議 | 理由 |
|---|---|---|
| 改善既有功能的行為（不是 bug） | `feat` | 使用者得到新的能力 |
| 加上缺少的錯誤處理，避免當機 | `fix` | 原本的行為是錯的 |
| 升級依賴以修補安全漏洞 | `fix` | 重點是修正問題；也可以用 `build`，但 `fix` 才會觸發 PATCH 發布 |
| 純粹升級依賴版本 | `build`（或專案慣用的 `chore`） | 對使用者沒有功能變化 |
| 修正文件裡錯誤的範例程式碼 | `docs` | 只動文件 |
| 修正測試本身的錯誤 | `test` | 產品程式碼沒有 bug |
| 刪除公開 API | 任意 type 加 `!` | breaking change 與 type 無關 |

## scope

- 規範要求：scope 必須是括號裡的一個**名詞**，描述程式碼的某個區塊。
- 用專案既有的 scope 名稱（從 `git log` 找）。Angular 用套件名稱當 scope（`core`、`router`、`forms`）。一般專案常用模組或目錄名稱（`auth`、`api`、`parser`）。
- 改動橫跨多個區塊、說不出單一範圍時，就省略 scope。
- 規範和 commitlint 預設都沒有規定 scope 的大小寫。
