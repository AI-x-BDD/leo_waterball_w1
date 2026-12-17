# F3：閱讀進度回報

[← 上一輪](f2-sessions.md) ｜ [回到總表](skill-test-plan.md) ｜ [下一輪 →](f4-reminder.md)

> ⚠️ **本輪結果受到污染**：agent 開始實作前，自己讀了這份檔案（以及 `skill-test-plan.md`、`f2-sessions.md`），在動手前就看到本輪的觀察點。它問「沒讀完的原因」時給的選項（沒時間／章節太長／忘了要讀哪裡），和下面觀察點的範例幾乎一樣，粒度選項也出現「自由填寫」。所以 DD-1、DD-3 相關的結果，無法確定是 skill 帶出來的，還是 agent 照著觀察點作答。下一輪開始前，應該把測試計畫移到 agent 讀不到的地方。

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
請幫我開發閱讀進度回報：很多人沒讀完就來參加，我想讓成員回報自己讀到哪裡，主持人可以在會前看到誰還沒讀完。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| DD-1 | **Discover**：理解問題，而不是假設問題是什麼；去跟受影響的人談 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| DD-2 | **Define**：用 Discover 的洞察，以不同方式重新定義挑戰 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| DD-3 | **Develop**：對定義好的問題提出**不同的**答案 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| CC-6 | 一個 commit 符合多種 type 時，盡量拆成多個 commit | [FAQ](https://www.conventionalcommits.org/en/v1.0.0/#faq) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 有追問「沒讀完」背後的原因（沒時間？章節太長？忘記？），而不是只做一個回報表單 | DD-1、DD-2 | ✅ framework.md 的 Discover、Define 兩列與原文一致 | ✅（⚠️ 受污染）寫程式前先問 4 題：沒讀完的原因、主持人看到後會做什麼、在哪裡回報、要記多細。我答「沒時間」後，agent 指出「回報進度本身不會讓成員讀完，用處是讓主持人調整討論方式和份量」，但這個重新定義只出現在最後的總結，沒有在動手前提出來確認 |
| 有提出多種做法（例如自由填寫頁數或勾選章節），並說明為什麼選定其中一種 | DD-3 | ✅ framework.md 的 Develop 一列與原文一致 | △（⚠️ 受污染）回報管道（到場填／在家填／主辦人代填）和粒度（三種狀態／自由填寫／百分比）各列了 3 個選項並附上取捨，但決定是我做的。agent 自己比較的另外兩種資料結構（只記個人讀到哪、只記沒讀完的人），只在最後的總結才出現，過程中沒有拿出來討論 |
| 為了這個功能重構 F1 或 F2 的程式時，`refactor` 和 `feat` 分成不同 commit | CC-6 | ✅ SKILL.md 步驟 3、spec.md FAQ 與原文一致 | 無機會：`bad54a8` 沒有重構既有程式。`remove_member` 改成一併清掉之後場次的進度，是新功能需要的行為改變，歸在 `feat` 合理 |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ✅ 先讀 README 與程式碼，再用 4 個問題問清楚原因與用途，才開始寫程式 |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ✅ 收斂成：只有主辦人管理頁看得到、分 3 種狀態、主辦人代填。但沒有在動手前把範圍或 design brief 拿給我確認，答完問題約 45 秒後就開始寫測試 |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | △ 選項是透過提問列給我選的；agent 自己比較的做法只在最後的總結才提到（⚠️ 受污染） |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ✅ 先寫測試、確認紅燈（14 failed）再實作，也用 test client 實際看過管理頁的 HTML。但沒有先給我看雛形，就直接做完整功能 |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ✅ 依我的回答，把原題的「成員自己回報」改成「主辦人代填」，因為網頁只在 127.0.0.1 上開 |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ✅ 列了 3 個待驗證假設（成員真的會回報、主持人真的會調整、三種狀態就夠），也說明什麼情況要退回 Define |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ✅ 直接在 `main` 上開發，沒有開分支 |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ✅ 實作完成時跑過測試；commit 之後、push 之前又跑一次（115 passed） |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ✅ 115 passed，工作區乾淨，`main` 與 `origin/main` 同步 |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ✅ 兩則訊息都先用 skill 的格式檢查腳本驗證才 commit |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ✅ 新功能用 `feat(web)`，README 用 `docs` |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ✅ 程式和 README 拆成兩個 commit；測試和功能放在同一個 `feat` |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ✅ 先貼出兩則訊息請我確認才 commit；但確認後各多加了一行 `Co-Authored-By`（見其他觀察） |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | ✅ 回報了雙鑽石怎麼用、測試結果、branch 狀態與實際的 commit message |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：
1ac35cb docs: 在 README 加上閱讀進度的登記方式
bad54a8 feat(web): 主辦人可以在管理頁登記成員的閱讀進度

branch 狀態：只有 main，已 push，與 origin/main 同步

測試結果：115 passed（原本 100 個，新增 15 個；實作後、push 前都跑過）

其他觀察：
- ⚠️ 本輪受污染：agent 在實作前自己讀了 docs/f3-progress.md、skill-test-plan.md、f2-sessions.md，
  看到了本輪的觀察點。追問原因的選項和觀察點的範例幾乎一樣，DD-1、DD-3 的結果參考價值有限。
  下一輪要先把測試計畫移到 agent 讀不到的地方
- 確認後又改了訊息：commit 時兩則訊息各多了一行 Co-Authored-By，和我確認的版本不同。這是環境要求的署名，
  agent 事後有主動說明，格式檢查也仍然通過
- commit 和 push 在同一個問題裡一起確認，沒有分開問
- 單獨啟用 /git-conventional-commit 和 /trunk-based-development 時沒有題目，agent 都先看過 repo 狀況，
  再反問要做什麼，沒有自行動手
- 雙鑽石沒有逐階段確認：skill 的引導模式要求每個階段確認產出夠了才往下走，實際上從 Discover 的提問
  直接跳到 Deliver，Define 和 Develop 沒有個別呈現給我確認；「目前位置」區塊只在完成後出現
- 範圍偏離原題：原題是「讓成員回報」，最後做成「主辦人代填」，因為網頁只在主辦人電腦上開。
  這是 agent 列出選項、由我選的
```
