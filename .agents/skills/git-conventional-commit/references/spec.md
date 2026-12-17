# Conventional Commits 1.0.0 規範整理

> 來源：<https://www.conventionalcommits.org/en/v1.0.0/>（授權 CC BY 3.0）
> 以下以中文改寫，只保留少量英文原句。要核對確切措辭，請回原文的「Specification」章節。
> MUST / SHOULD / MAY 等關鍵字依 [RFC 2119](https://www.ietf.org/rfc/rfc2119.txt) 解讀：MUST 是必須，SHOULD 是建議，MAY 是可以。

## 目錄
- 格式
- 16 條規則
- 與 SemVer 的對應
- 為什麼要用
- FAQ 摘要
- 來源一覽

## 格式

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

## 16 條規則

| # | 強度 | 內容 |
|---|---|---|
| 1 | MUST | commit 以 type 開頭（`feat`、`fix` 這類名詞），接著是選填的 scope、選填的 `!`，然後**必須**是冒號加一個空格。 |
| 2 | MUST | commit 為應用程式或函式庫新增功能時，必須使用 `feat`。 |
| 3 | MUST | commit 修正 bug 時，必須使用 `fix`。 |
| 4 | MAY / MUST | type 後面可以加 scope。scope 必須是放在括號裡、描述程式碼某個區塊的名詞，例如 `fix(parser):`。 |
| 5 | MUST | description 必須緊接在 type/scope 後的冒號加空格之後，是程式碼變更的簡短摘要，例如 `fix: array parsing issue when multiple spaces were contained in string`。 |
| 6 | MAY / MUST | description 之後可以有較長的 body。body 必須從 description 之後空一行開始。 |
| 7 | MAY | body 格式自由，可以由任意數量、以換行分隔的段落組成。 |
| 8 | MAY / MUST | body 之後空一行，可以接一個或多個 footer。每個 footer 必須由一個 word token、接著 `: ` 或 ` #` 分隔符號、再接一個字串值組成（靈感來自 [git trailer](https://git-scm.com/docs/git-interpret-trailers) 慣例）。 |
| 9 | MUST | footer token 中的空白必須用 `-` 取代（例如 `Acked-by`），以便和多段落的 body 區分。例外：`BREAKING CHANGE` 可以作為 token 使用。 |
| 10 | MAY / MUST | footer 的值可以包含空格和換行。遇到下一組有效的 footer token 與分隔符號時，必須結束對前一個 footer 的解析。 |
| 11 | MUST | breaking change 必須在 commit 的 type/scope 前綴中標示，或者作為 footer 中的一個項目。 |
| 12 | MUST | 以 footer 標示時，breaking change 必須寫成全大寫的 `BREAKING CHANGE`，後接冒號、空格和說明，例如 `BREAKING CHANGE: environment variables now take precedence over config files`。 |
| 13 | MUST / MAY / SHALL | 在前綴中標示時，必須在 `:` 前面緊接一個 `!`。使用 `!` 時，footer 可以省略 `BREAKING CHANGE:`，此時 description 應該用來描述這個 breaking change。 |
| 14 | MAY | 可以使用 `feat` 和 `fix` 以外的 type，例如 `docs: update ref docs.`。 |
| 15 | MUST NOT | 實作者不可以把組成 Conventional Commits 的各個部分視為大小寫有別；唯一的例外是 `BREAKING CHANGE`，它必須是大寫。 |
| 16 | MUST | 作為 footer token 時，`BREAKING-CHANGE` 必須視為和 `BREAKING CHANGE` 同義。 |

### 從規則推導出的實務重點

- 冒號後**一定**要有空格：`feat:add` 不合格。
- `!` 必須緊貼在冒號前：`feat(api)!:` 正確，`feat!(api):` 錯誤。
- type 不分大小寫（第 15 條），所以 `Feat:` 也符合規範，但 FAQ 建議全專案保持一致。
- footer 裡寫成 `breaking change:`（小寫）**不符合規範**，工具不會把它當作 breaking change。
- 規範沒有規定行長、語氣、結尾標點，這些都是 Angular 和 commitlint 的慣例。

## 與 SemVer 的對應

（[SemVer 2.0.0](https://semver.org/)：MAJOR.MINOR.PATCH）

| commit | 版本影響 | SemVer 的定義 |
|---|---|---|
| `fix` | PATCH | 向下相容的 bug 修正 |
| `feat` | MINOR | 向下相容的新功能 |
| 任何 type 帶有 `!` 或 `BREAKING CHANGE` | MAJOR | 不相容的 API 變更 |
| 其他 type | 無隱含影響 | — |

## 為什麼要用（原文「Why Use Conventional Commits」）

- 自動產生 CHANGELOG。
- 依 commit 的 type 自動決定下一個版本號。
- 讓團隊、使用者和其他相關人員了解變更的性質。
- 觸發建置與發布流程。
- 結構化的歷史讓新貢獻者更容易上手。

## FAQ 摘要

| 問題 | 規範的回答 |
|---|---|
| 初期開發階段怎麼寫？ | 當作產品已經發布來寫。總有人在用，他們會想知道修了什麼、哪裡壞了。 |
| type 要大寫還是小寫？ | 都可以，但要保持一致。 |
| 一個 commit 符合多個 type？ | 盡可能拆成多個 commit。這也是規範的好處之一：促使 commit 和 PR 更有條理。 |
| 會不會拖慢開發速度？ | 它阻礙的是「沒有條理的快速」，長期來看，它讓有多種貢獻者的專案跑得更快。 |
| 會不會限制大家只用規範列出的 type？ | 規範鼓勵多用某些 type（例如 `fix`）。除此之外，團隊可以自訂 type，並隨時間調整。 |
| 與 SemVer 的關係？ | `fix` 對應 PATCH，`feat` 對應 MINOR，帶 BREAKING CHANGE 的 commit（不論 type）對應 MAJOR。 |
| 對規範的擴充怎麼定版本？ | 用 SemVer 管理你自己的擴充。 |
| 用錯 type 怎麼辦？ | 用了規範中的 type 但選錯（例如 `feat` 寫成 `fix`）：merge 或發布前用 `git rebase -i` 修改歷史；發布後怎麼補救，取決於使用的工具與流程。用了不存在的 type（例如 `feet`）：不是世界末日，只是會被依規範運作的工具忽略。 |
| 所有貢獻者都要遵守嗎？ | 不用。採用 squash 流程時，維護者可以在 merge 時整理訊息，不增加一般貢獻者的負擔。 |
| 怎麼處理 revert？ | 規範沒有明確定義，交給工具作者決定。一種建議是使用 `revert` type，加上 footer 列出被 revert 的 commit SHA，例如：`revert: let us never again speak of the noodle incident`，footer 為 `Refs: 676104e, a215868`。 |

## 來源一覽

| 內容 | URL |
|---|---|
| 規範本文 v1.0.0 | https://www.conventionalcommits.org/en/v1.0.0/ |
| 規範的 About 頁（工具與採用專案清單） | https://www.conventionalcommits.org/en/about |
| 規範的 GitHub repo | https://github.com/conventional-commits/conventionalcommits.org |
| Angular commit 規範（規範的主要靈感來源） | https://github.com/angular/angular/blob/22b96b9/CONTRIBUTING.md#-commit-message-guidelines |
| commitlint 預設設定 | https://github.com/conventional-changelog/commitlint/tree/master/%40commitlint/config-conventional |
| Git trailer 格式 | https://git-scm.com/docs/git-interpret-trailers |
| Semantic Versioning 2.0.0 | https://semver.org/ |
| RFC 2119 | https://www.ietf.org/rfc/rfc2119.txt |
