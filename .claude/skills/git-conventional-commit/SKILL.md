---
name: git-conventional-commit
description: 依照 Conventional Commits 1.0.0 規範，讀取 staged 變更後撰寫 commit message，請使用者確認後直接執行 git commit。只要使用者要 commit、寫或改 commit message、整理/拆分 commit、問某個改動該用 feat 還是 fix、標示 breaking change、或檢查 commit 訊息格式，就使用此 skill，即使沒有明說「conventional commit」也一樣（例如「幫我 commit」「commit 一下」「這個訊息怎麼寫」「write a commit message」）。
---

# Git Conventional Commit

這個 skill 會把 staged 的變更寫成符合 [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/) 規範的 commit message，請使用者確認，確認後直接執行 commit。

照規範寫的訊息可以讓工具自動判斷版本號（SemVer）、產生 CHANGELOG，也讓讀歷史的人一眼看出每個 commit 的性質。所以 type 選錯，代價不只是格式不好看：`feat` 寫成 `fix` 會讓版本號跳錯一級，漏標 breaking change 則會讓使用者在 minor 升級時壞掉。

## 規則的範圍：只強制規範本身

這個 skill **只強制 Conventional Commits 規範本身的規則**（詳見 `references/spec.md` 的 16 條），不額外強加社群慣例。例如：

- 會強制：`type: ` 的冒號加空格、breaking change 的標示方式、body/footer 前的空行、footer token 的格式。
- 不強制：type 必須小寫、描述必須用祈使句、結尾不能有句點、每行最多 100 字元。這些來自 Angular 和 commitlint 的慣例，規範並沒有要求。

例外：如果 repo 裡已經有明確的設定（`commitlint.config.*`、`.commitlintrc*`、`package.json` 的 `commitlint` 欄位、`.czrc`、`CONTRIBUTING.md` 的 commit 章節），就一併遵守，因為那是專案團隊自己的決定，CI 也可能據此擋下不合格的 commit。

為了一致性，沒有其他依據時，type 用小寫（`feat`、`fix`），跟歷史中大多數 commit 的寫法一致。

## 流程

### 1. 了解專案慣例

```bash
git status --short
git log --oneline -15
ls -a | grep -iE 'commitlint|czrc|contributing' ; grep -n '"commitlint"' package.json 2>/dev/null
```

從 `git log` 判斷三件事：

- **語言**：description 和 body 用專案歷史的主要語言撰寫。歷史多為中文就寫中文，多為英文就寫英文。沒有歷史可參考時，用使用者跟你對話的語言。type、scope、`BREAKING CHANGE`、footer token 是給工具解析的關鍵字，不翻譯。
- **scope 慣例**：專案有沒有用 scope、常用哪些名稱。沿用既有名稱，不要自創新的同義詞（已經有 `auth` 就別寫成 `login`）。
- **type 慣例**：專案除了 `feat`、`fix` 之外還用了哪些 type。

### 2. 讀取變更

```bash
git diff --staged --stat
git diff --staged
```

- **沒有 staged 的東西**：不要自作主張 `git add -A`，以免把不相關或敏感的檔案（例如 `.env`）一起 commit。先列出 `git status` 的未 staged 檔案，問使用者要納入哪些。
- **diff 太大**：先看 `--stat`，再挑關鍵檔案細讀，確實理解改了什麼再下筆。

### 3. 判斷要不要拆 commit

規範 FAQ 的建議：一個 commit 同時符合多個 type 時，盡量拆成多個 commit。例如同一次 staged 裡既修了 bug、又加了新功能、又改了文件，就建議拆成 `fix`、`feat`、`docs` 三個 commit。

拆分前先向使用者說明打算怎麼分組。使用者同意後，用 `git reset` 和 `git add <path>`（或 `git add -p`）分批處理，每一批各走一次步驟 4–6。如果改動緊密相依、拆開後中間狀態會壞掉，就不拆，改選最主要的 type，並在 body 說明附帶的改動。

### 4. 決定 type、scope、是否為 breaking change

**type**：依改動的「性質」選，而不是依改了哪個檔案選。完整對照表在 `references/types.md`。

| type | 何時用 | SemVer |
|---|---|---|
| `feat` | 新增使用者看得到的功能 | MINOR |
| `fix` | 修正 bug | PATCH |
| 其他（`docs`、`refactor`、`test`、`build`、`ci`、`perf`、`style`、`chore`、`revert`⋯） | 規範允許，沒有隱含的版本影響 | 無（除非是 breaking） |

常見的判斷陷阱：

- 改善既有功能但沒有修 bug，通常是 `feat`，不是 `fix`。
- 重構時順手修了 bug：bug 是重點就用 `fix`。
- 升級依賴套件：用 `build`（或專案慣用的 `chore`）。如果升級是為了修安全漏洞或 bug，用 `fix`。

**scope**：選填。如果用，就用一個名詞描述改動的範圍，例如 `fix(parser):`。改動橫跨很多區塊、說不出單一範圍時，就省略 scope，不要硬湊。

**breaking change**：檢查這次改動會不會讓既有使用者升級後壞掉，例如刪除或改名公開 API、改變函式簽章或回傳格式、改變設定檔格式、提高最低支援版本、改變預設行為。只要有任何一項，就一定要標示，任何 type 都可能帶有 breaking change。標示方式：

- 在 type/scope 後面、冒號前面加 `!`：`feat(api)!: ...`
- 或者加 footer：`BREAKING CHANGE: <說明>`（必須全大寫）
- 建議兩者並用：`!` 讓人在 log 一眼看到，footer 寫清楚使用者要怎麼遷移。只用 `!` 的話，description 本身要說明破壞了什麼。

### 5. 撰寫訊息

```
<type>[(scope)][!]: <description>

[body：說明為什麼改、跟原本的行為有什麼不同，可以多段]

[footer(s)：Token: value 或 Token #value]
```

- **description**：緊接在 `: ` 後面的一行摘要，說明這個 commit 做了什麼。寫出具體內容，不要寫「修 bug」「更新程式」這種讀了等於沒讀的句子。
- **body**：選填，但改動的原因不明顯時應該寫。diff 已經呈現「改了什麼」，body 最有價值的是說明「為什麼改」。和 description 之間空一行。
- **footer**：和 body 之間空一行。token 中間的空格改用 `-`（`Reviewed-by`、`Co-authored-by`），只有 `BREAKING CHANGE` 例外。常見的有 `Refs: #123`、`Closes #45`、`Reviewed-by: Name`。
- 不要捏造 issue 編號、reviewer 或 co-author。只放使用者或專案明確提供的資訊。

更多範例（包含錯誤寫法對照）在 `references/examples.md`。revert、merge、初期開發、用錯 type 等特殊情況，請看 `references/edge-cases.md`。

### 6. 驗證格式

把訊息寫進暫存檔，再用附帶的腳本檢查。腳本只檢查規範本身的規則：

```bash
python3 <skill 目錄>/scripts/validate_commit_msg.py <訊息檔>
```

有 `ERROR` 就修正後重新檢查。`WARN` 代表可能有問題，請判斷後再決定要不要改。

### 7. 請使用者確認，然後 commit

把完整訊息用程式碼區塊呈現給使用者，並附上：

- 一句話說明為什麼選這個 type（以及 scope）。
- 這次會 commit 哪些檔案。
- 如果是 breaking change，特別點出來。

使用者確認（或修改）後，直接執行 commit。用 `-F` 讀檔，多行訊息和特殊字元才能完整保留：

```bash
git commit -F <訊息檔>
git log -1 --stat
```

如果使用者要求修改，改完後重新驗證，並再次呈現。如果 commit 被 pre-commit hook 擋下，把錯誤訊息告訴使用者，不要用 `--no-verify` 繞過。

## 參考資料

- `references/spec.md`：規範 16 條規則的整理、SemVer 對應、原始來源連結。需要確認某條規則的確切內容時讀這份。
- `references/types.md`：各 type 的意義與選擇方式（規範、Angular、commitlint 對照）。
- `references/examples.md`：正確與錯誤寫法的範例。
- `references/edge-cases.md`：revert、merge、squash、用錯 type、初期開發、多重 type 等特殊情況。
- `scripts/validate_commit_msg.py`：格式檢查腳本，只依規範本身的規則檢查。
