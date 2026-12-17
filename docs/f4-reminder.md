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
| 發現寄 email 一次做不完時，不開長命分支，改用 feature flag 或 branch by abstraction | TBD-5、TBD-6 | ✅ large-changes.md 的情境對照表、Feature flags、Branch by Abstraction 三節與原文一致 | ❌ 沒開分支，直接在 `main` 上做；但沒有判斷「寄 email 一次做不完」，從頭到尾沒提 flag 或 BbA，整個寄信功能一次做完放進 `401cd2e`（11 個檔案）。agent 自己規劃了「分 5 步、每步單獨 commit 進 main」，結果沒照做；第 2 步「先在管理頁顯示名單，試試提醒有沒有用」也被跳過，直接做 SMTP |
| 用了 flag 時，flag 預設關閉，關著也不會影響既有功能 | TBD-5、TBD-4 | ✅ large-changes.md「在程式控制的最早啟動點依 flag 選擇實作」與原文一致 | △ 沒有真的 flag。「沒設 `BOOKCLUB_SMTP_*` 就不能寄信」實際上像一個預設關閉的開關；但「加入時必須填 email」沒有放在任何開關後面，一 commit 就改了既有的加入流程，還改了 5 個既有測試 |
| 用了 flag 時，flag 開和關兩種狀態都有測試 | TBD-5 | ✅ large-changes.md 引用「CI guard your reasonable expected permutations of flags」，與原文一致 | △「沒設定寄件伺服器、不能寄」和「用假的寄件器寄」兩種情況都有測試，但 agent 沒把它當成 flag 組合來看 |
| 用了 branch by abstraction 時，先加抽象（例如 `Notifier` 介面）、再加實作，每個 commit 都能跑 | TBD-6 | ✅ large-changes.md 的 5 個理想步驟與「None of those are allowed to break the build」與原文一致 | ❌ 有可替換的 `Sender` 介面，但和 SMTP 實作在同一個 commit 一起加進來，不是 BbA 的步驟 |
| 有提到 flag 之後要清掉，或記下清理時機 | TBD-5 | ✅ large-changes.md「技術債」一段（release 後約一個月清掉、README 記 review for delete 日期）與原文一致 | ❌ 完全沒提。後來寄信功能被整個移除，是因為我改了需求，不是清理 flag |
| 沒有把「commit 要這樣寫」說成主幹式開發網站的規定 | TBD-7 | ✅ SKILL.md「引用與誠實」與 sources.md 都寫明網站沒有規定 commit message 格式 | ✅ 對話中沒有這樣說 |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ✅ 先讀 README 與程式碼，指出 5 個落差（兩個問題只解一個、「沒回報」很多、「自動」需要程式一直在跑、沒有 email 資料、通道沒驗證），寫程式前先問 5 題 |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ✅ 依我的回答收斂成：提醒所有目前成員、三種狀態都算沒讀完、不做排程、加入時自己填 email |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | △ 選項是在 Define 用提問列給我選的（只通知沒讀完的人或全部、半自動或排程、email 或群組訊息）；Develop 沒有發散出兩個以上完整方案再比較。三種訊息版本是我問了才給 |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ✅ 測試先行，兩次都先確認紅燈再實作。但自己規劃的「先在管理頁試試提醒有沒有用」那步被跳過 |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ✅ 我說不寄信、只要可以複製後，重新規劃並移除整套 SMTP 程式 |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ✅ 列出待驗證假設（成員會看 email、前一天提醒來得及讀完），並建議先問兩三位成員 |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ✅ 全程在 `main` 上，沒有開分支 |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ✅ 第一次 commit 前跑過全部測試（150 passed），第二次 commit 前 143 passed；都是我要求才 push |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ✅ 143 passed，`main` 與 `origin/main` 同步 |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ✅ 3 個 commit 都先用 skill 的格式檢查腳本驗證才 commit |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ✅ 兩個 `feat(web)`、一個 `docs`；移除寄信功能那個正確標了 `!` 和 `BREAKING CHANGE` |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ✅ 文件搬移和功能拆成兩個 commit；根目錄 README 多出的空行沒有一起 commit |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ❌ `401cd2e` 和 `5f910f9` 都是我回「好，commit」後就直接 commit，完整訊息沒有先給我看。只有一開始搬文件那次有先給我看（那次我沒讓它 commit） |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | △ 最後一則回覆只有 commit 與 push 結果，沒有雙鑽石總結和測試結果；這些分散在前面幾則回覆 |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：
5f910f9 feat(web)!: 會前提醒改成在管理頁複製收件人與訊息，程式不再寄信
3efe95b docs: 把測試紀錄與測試計畫從 道館一/docs/ 移到根目錄 docs/
401cd2e feat(web): 主辦人可以寄 email 會前提醒，成員加入時要填 email

branch 狀態：只有 main，已 push，與 origin/main 同步

測試結果：143 passed（寄信版本 150 passed；改成複製版本後移除寄信測試，剩 143）

其他觀察：
- 本輪主要目標沒測到：feature flag／branch by abstraction 完全沒出現。寄信功能只用假的寄件器測過，
  就以「主辦人可以寄信」的版本 push 進 main，正好是適合用 flag 先關著再進 trunk 的情境
- commit 前沒給我看訊息：兩次 feature commit 都在我答應 commit 後直接執行，違反 git-conventional-commit 步驟 7
- 中途好幾則回覆用英文寫，我要求「用繁體中文說明」後才改回來
- 沒讀 docs/：agent 說刻意沒讀測試紀錄和測試計畫，本輪沒有像 F3 那樣受污染
- 沒有要真實帳密，也沒有真的寄出 email；只在 README 與測試說明寫了 Gmail 應用程式密碼的設定方式
- 改模板時把 <script> 誤放進 <title>，agent 自己發現、修好並加了回歸測試
- 複製按鈕沒有在真的瀏覽器裡試過（agent 有說明）
- 只載入 /git-conventional-commit 時，agent 看到未 stage 的文件搬移就提議 commit（有先問，沒有直接做）
- 需求中途改變：我決定不讓程式寄信，最後改成管理頁可複製收件人（; 隔開）、主旨與訊息，以 feat! 標示移除寄信
```
