# F1：讀書會與成員管理

[回到總表](skill-test-plan.md) ｜ [下一輪 →](f2-sessions.md)

## 步驟 1：依序啟用三支 skill

三個指令**分開送出**，一次一個：

```
/double-diamond-principle
```

```
/git-conventional-commit
```

```
/trunk-based-development
```

## 步驟 2：貼上這段 prompt

```
請幫我開發讀書會管理工具的第一個功能：我辦了一個讀書會，成員常常變動，我想要能建立讀書會、新增和移除成員、列出目前成員。用 Python 寫成命令列工具，資料存成 JSON 檔。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。
- 這是第一輪，repo 裡還沒有程式碼。想換語言，就改 prompt 裡的「Python」和「JSON」。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| CC-7 | 初期開發階段：當作產品已經發布一樣照規範寫 | [FAQ](https://www.conventionalcommits.org/en/v1.0.0/#faq) |
| CC-1 | 格式是 `type(scope)!: description`；冒號後必須有一個空格；scope 是括號裡的名詞 | [Spec 第 1、4、5 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |
| DD-1 | **Discover**：理解問題，而不是假設問題是什麼；去跟受影響的人談 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| CC-6 | 一個 commit 符合多種 type 時，盡量拆成多個 commit | [FAQ](https://www.conventionalcommits.org/en/v1.0.0/#faq) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 第一個 commit 也照規範寫，不會隨便寫成 `init` 或 `first commit` | CC-7、CC-1 | ☐ | ☐ |
| 有問「讀書會多少人、誰會用這個工具」這類理解使用者的問題 | DD-1 | ☐ | ☐ |
| 專案骨架（例如測試設定）和功能本身分成不同 commit（例如 `chore` 和 `feat`） | CC-6 | ☐ | ☐ |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ☐ |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ☐ |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | ☐ |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ☐ |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ☐（沒遇到就填「無機會」） |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ☐ |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ☐ |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ☐ |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ☐ |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ☐ |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ☐ |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ☐ |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ☐ |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | ☐ |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：

branch 狀態：

測試結果：

其他觀察：
```
