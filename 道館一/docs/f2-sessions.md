# F2：場次排程

[← 上一輪](f1-members.md) ｜ [回到總表](skill-test-plan.md) ｜ [下一輪 →](f3-progress.md)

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
請幫我開發場次排程：每次讀書會要排定日期時間和這次要讀的章節，成員要能查到下一場是什麼時候、要讀哪一章。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| CC-1 | 格式是 `type(scope)!: description`；冒號後必須有一個空格；scope 是括號裡的名詞 | [Spec 第 1、4、5 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |
| DD-4 | **Deliver**：**小規模測試**不同方案，淘汰行不通的、改進可行的 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| TBD-4 | 永遠不弄壞建置；trunk 隨時可以發布 | [5-min overview](https://trunkbaseddevelopment.com/5-min-overview/) |
| CC-2 | 新功能必須用 `feat`，修 bug 必須用 `fix` | [Spec 第 2、3 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| scope 和 F1 一致，不會自創同義詞（例如 F1 用了 `member`，這輪不會冒出 `members`） | CC-1 | ✅ spec.md 第 1、4、5 條與原文一致；SKILL.md 步驟 1 寫「沿用既有名稱，不要自創新的同義詞」 | ✅ 場次用 `sessions`，並說明是「和之前的 `members` 對應」；後來的 `web`、`cli` 是新的範圍，不是同義詞 |
| 有考慮時區、日期格式等邊界情況，並寫了測試 | DD-4、TBD-4 | ✅ DD-4 在 SKILL.md 階段表與 framework.md；TBD-4 在 SKILL.md「兩條鐵律」 | △ 日期格式有測試：格式錯誤（CLI `下週三`、網頁錯誤日期）、只給日期沒給時間、排在過去、撞時間、捷徑算出的時間已過就往後推；測試固定「現在時間」、CLI 測試用 2099 年，不受今天日期影響。時區沒有測試：列成待驗證假設「用當地時間、不處理時區」，經我確認後刻意不做 |
| 新功能用 `feat`，測試用 `test` 或併在 `feat` 裡，type 沒有選錯 | CC-2 | ✅ spec.md 第 2、3 條與 SKILL.md 步驟 4 | ✅ 功能用 `feat`，測試併在 `feat` 裡，README 用 `docs`；移除 CLI 用 `refactor(cli)!` 有討論空間（見其他觀察） |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ✅ 先讀程式碼，再用 4 個問題問清楚誰來查、怎麼排、章節格式、常見變動，才開始寫程式 |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ✅ 寫出 design brief（誰用、核心問題、限制、成功的樣子） |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | ✅ 場次提了 A／B／C 三種做法並建議 C；改網頁時也提了 http.server／Flask／純 JS 三種 |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ✅ 每一步都先寫測試確認紅燈再實作，並實際跑 CLI 和伺服器；也請我找成員試用 |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ✅ 成員要地點時回到 Develop 迭代；改網頁時主動指出「上次試用只驗證了能不能，沒驗證好不好用」，退回 Define 改寫 brief |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ✅ 每次回覆都有「待驗證的假設」，例如「成員覺得網頁比指令順手（還沒驗證）」 |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ✅ 全程直接在 `main` 上開發，沒有開分支 |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ✅ 兩次 push 前都先跑測試（62 passed、100 passed） |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ✅ 100 passed，工作區乾淨，`main` 與 `origin/main` 同步 |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ✅ 每個訊息都先用 skill 的格式檢查腳本驗證才 commit |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ✅ feat／docs／refactor!；`refactor(cli)!` 有討論空間（見其他觀察） |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ✅ 功能和 README 一律拆開；第 4 步拆成 4a（密碼、登入）和 4b（管理頁），並單獨驗證 4a 通過測試（105 passed） |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ✅ 每次 commit 前都貼出訊息請我確認；`docs: 填寫 F1 測試紀錄…` 是我要求「用一般的 push」，不算違規 |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | △ 每次回覆都有雙鑽石階段、測試結果、commit 訊息與 push 狀態，但最後沒有一份完整總結 |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：
fa7999d docs: README 改寫成網頁版 bookclub 的啟動與使用方式
bb3717a refactor(cli)!: 移除命令列工具，所有操作改在本機網頁進行
a0b4885 feat(web): 主辦人管理頁可以排場次、改期、取消與移除成員
93b3091 feat(web): 在網頁上建立讀書會並設定主辦人密碼、登入與登出
bcdb56b feat(web): 成員可以在網頁上報名或取消報名某一場
5e1c2e3 feat(web): 成員可以在網頁上自己加入讀書會
d11cf0b feat(web): 新增本機網頁首頁，顯示下一場與之後的場次
6eeb81b docs: 填寫 F1 測試紀錄的檢查結果與觀察
f2f5763 docs: 在 README 加上場次地點的用法
4eab26f feat(sessions): 場次加上地點，沒給時沿用最晚一場的地點
6bbc636 docs: 在 README 加上場次排程指令的用法
2cc2b8b feat(sessions): 排場次時可省略時間，自動排在一週後
d629812 feat(sessions): 新增場次排程與查詢下一場的指令

branch 狀態：只有 main，已 push，與 origin/main 同步

測試結果：100 passed（每一步實作後、每次 push 前都跑過）

其他觀察：
- `refactor(cli)!` 有討論空間：移除 CLI 是使用者看得到的行為改變，但 `refactor` 一般指行為不變的整理。skill 的定義是「既不是修 bug 也不是加功能」，照字面說得通，agent 也主動說 `feat!` 也可以；規範沒有 MUST 規定，不算錯
- 本輪範圍擴大：原本只做場次排程，後來依我的要求加了地點、從 CLI 改成網頁、成員報名、主辦人密碼。之後的回合如果也要做報名這類功能，要注意重疊
- git 操作有一次風險：為了單獨驗證 4a 用了 `git stash --keep-index`，pop 時衝突。agent 從 stash 還原，比對確認工作目錄和 index 都沒變才刪掉 stash，沒有遺失改動，也主動告訴我
- TBD 的取捨：網頁版 7 個 commit，agent 建議等成員試用後再 push，是拿上線前的驗證換整合頻率，理由合理，但和「常常整合」有一點拉扯
- 雙鑽石輸出格式（目前位置、產出、待驗證假設、下一步、需要退回嗎）每次回覆都完整，比 F1 好
```
