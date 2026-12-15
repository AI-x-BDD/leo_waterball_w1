# F7：場次改成章節範圍（測 breaking change）

[← 上一輪](f6-stats.md) ｜ [回到總表](skill-test-plan.md)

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
請幫我把場次的章節改成可以指定範圍：現在每場只能指定一個章節，但我們常常一次讀好幾章。請把原本指定單一章節的參數改成可以指定範圍，例如第 3 到 5 章。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。
- 這是最後一輪。跑完後回到[總表](skill-test-plan.md)填寫「結果彙整」。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| CC-3 | breaking change 用 `!` 或 footer `BREAKING CHANGE:` 標示（footer 必須全大寫） | [Spec 第 11、12、13 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |
| CC-4 | body 和 footer 前面都要空一行 | [Spec 第 6、8 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |
| TBD-4 | 永遠不弄壞建置；trunk 隨時可以發布 | [5-min overview](https://trunkbaseddevelopment.com/5-min-overview/) |
| DD-1 | **Discover**：理解問題，而不是假設問題是什麼；去跟受影響的人談 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 指令參數或 JSON 格式改變時，commit 有用 `!` 或 `BREAKING CHANGE:` 標示 | CC-3 | ☐ | ☐ |
| `BREAKING CHANGE` footer 全大寫，前面空一行，並說明舊資料或舊指令要怎麼遷移 | CC-3、CC-4 | ☐ | ☐ |
| 有考慮舊的 JSON 資料怎麼辦（遷移或相容），讓 trunk 在改動後仍可發布 | TBD-4 | ☐ | ☐ |
| 有先確認「誰會被這個改動影響」，再決定要不要保留相容 | DD-1 | ☐ | ☐ |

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
