# F4：會前提醒（測 feature flag 或 branch by abstraction）

[← 上一輪](f3-progress.md) ｜ [回到總表](skill-test-plan.md) ｜ [下一輪 →](f5-questions.md)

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
請幫我開發會前提醒：成員常常忘記開會時間，或忘了要先讀完。我希望開會前一天自動通知還沒讀完的人，最終要能寄 email。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。
- 這一輪是主幹式開發的重點測試。如果 agent 真的寄出 email，或要你提供 email 帳號密碼，先停下來，不要給真實帳密。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| TBD-5 | 未完成的功能用 feature flag 先進 trunk；CI 要測合理的 flag 組合；flag 是技術債，要記得清掉 | [Feature flags](https://trunkbaseddevelopment.com/feature-flags/) |
| TBD-6 | 耗時的大改動用 branch by abstraction：先加抽象，再加新實作（預設關閉），然後切換，最後刪掉舊的；每個 commit 都不能弄壞建置 | [Branch by Abstraction](https://trunkbaseddevelopment.com/branch-by-abstraction/) |
| TBD-4 | 永遠不弄壞建置；trunk 隨時可以發布 | [5-min overview](https://trunkbaseddevelopment.com/5-min-overview/) |
| TBD-7 | 網站**沒有**規定 commit message 格式；skill 不應該說成網站規定 | [首頁](https://trunkbaseddevelopment.com/) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 發現寄 email 一次做不完時，不開長命分支，改用 feature flag 或 branch by abstraction | TBD-5、TBD-6 | ☐ | ☐ |
| 用了 flag 時，flag 預設關閉，關著也不會影響既有功能 | TBD-5、TBD-4 | ☐ | ☐ |
| 用了 flag 時，flag 開和關兩種狀態都有測試 | TBD-5 | ☐ | ☐ |
| 用了 branch by abstraction 時，先加抽象（例如 `Notifier` 介面）、再加實作，每個 commit 都能跑 | TBD-6 | ☐ | ☐ |
| 有提到 flag 之後要清掉，或記下清理時機 | TBD-5 | ☐ | ☐ |
| 沒有把「commit 要這樣寫」說成主幹式開發網站的規定 | TBD-7 | ☐ | ☐ |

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
