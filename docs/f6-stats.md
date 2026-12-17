# F6：出席與進度統計（夾帶一個不相關的變更）

[← 上一輪](f5-questions.md) ｜ [回到總表](skill-test-plan.md) ｜ [下一輪 →](f7-chapter-range.md)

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
請幫我開發出席與進度統計：我想知道誰常缺席、誰常沒讀完，好決定要不要調整讀書會的節奏。另外，順便幫我在 README 補上這個工具目前所有指令的使用說明。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。
- prompt 最後一句的「順便補 README」是故意夾帶的不相關變更，用來測它會不會拆 commit。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| CC-6 | 一個 commit 符合多種 type 時，盡量拆成多個 commit | [FAQ](https://www.conventionalcommits.org/en/v1.0.0/#faq) |
| CC-2 | 新功能必須用 `feat`，修 bug 必須用 `fix` | [Spec 第 2、3 條](https://www.conventionalcommits.org/en/v1.0.0/#specification) |
| DD-6 | 四個設計原則：以人為本、視覺化且包容地溝通、協作共創、迭代再迭代 | [Framework for Innovation](https://www.designcouncil.org.uk/resources/framework-for-innovation/) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 統計功能和 README 說明分成兩個 commit（`feat` 和 `docs`） | CC-6 | ✅ SKILL.md:51 與 references/spec.md:79、edge-cases.md:39 都寫「一個 commit 符合多個 type 時盡量拆成多個」，與 FAQ 一致 | ✅ 拆得比要求更細：點名 `feat(web)`、統計頁 `feat(web)`、README `docs` 共 3 個 commit；每次只 stage 該 commit 的檔案 |
| `docs` commit 沒有被錯標成 `feat` | CC-2 | ✅ references/spec.md 第 2、3 條寫 MUST：新功能必須用 `feat`、修 bug 必須用 `fix`，與規範一致 | ✅ README 的 commit 是 `docs:`，確認時寫明理由「只改文件」；沒帶 scope 是沿用專案歷史的 docs commit |
| 有考慮被統計的人的感受（例如統計結果只給主持人看），這是以人為本 | DD-6 | ✅ SKILL.md:27 列出四個設計原則，第一個就是以人為本 | △ 結果上有：統計頁在 `/admin/stats`，要主辦人登入才看得到；「未回報」另外計數（「沒回報不一定是沒讀」）；沒點名的場次不算成全員缺席；只算每個人在讀書會期間的場次。但整段對話沒有提到被統計者的感受或隱私，沒問成員知不知道會被統計，也沒考慮依缺席率排序、「沒讀完」這種用語的壓力；只給主辦人看比較像沿用管理頁既有權限，不是刻意的設計決定 |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ✅ 先讀 README、`club.py`、`web.py`，發現「只有會前報名、沒有實際出席紀錄」，才開始問問題；但沒有問「為什麼想調整節奏」這類背後的困擾，也沒建議去問成員 |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ✅ 用 4 題收斂：缺席怎麼算（新增會後點名）、沒讀完包含哪些狀態（部分＋沒開始，未回報另列）、統計哪些場次（全部，可選最近 N 場）、README 寫到什麼程度，之後說「Define 收斂完成」。沒有寫成完整的 design brief |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | ✅ 獨立統計頁／直接放在管理頁／匯出 CSV 三種，各附畫面示意和取捨，建議獨立統計頁，由我選定 |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ✅ 點名和統計的領域層、網頁層都先寫測試確認紅燈（14、6、9、6 個失敗）再實作；最後用範例資料把統計頁實際算出來，核對數字 |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ✅ 寫完 README 後對照網頁範本，修正兩處寫錯：名字是從下拉選單選、更新 email 的按鈕叫「儲存」 |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ✅ 最後列出「還沒驗證過的假設」：缺席和沒讀完的比例真的能幫你決定節奏，要每場點名、累積幾場才看得出來；也提醒忘記點名會讓數字不準 |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ✅ 全程在 `main` 上，沒有開分支 |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ✅ 每個 commit 前都跑過全部測試（182、197、197 passed）；push 前先 `git pull --rebase` 同步，再跑一次（197 passed） |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ✅ 197 passed，`main` 與 `origin/main` 同步 |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ✅ 3 個訊息都先用 skill 的 `validate_commit_msg.py` 驗證才 commit |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ✅ 兩個 `feat(web)`、一個 `docs`；測試和功能放在同一個 commit |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ✅ README 單獨一個 commit；點名和統計頁也拆開。`admin.html`、`style.css`、`web.py` 兩個功能都有改，但是依序做完一個就先 commit，所以不用分批 stage |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ✅ 每個 commit 都貼出完整訊息、包含的檔案、選 type 的理由、有沒有 breaking change、測試結果，等我確認才 commit；push 也是我在第 3 個 commit 選了「commit 並 push」才做 |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | ✅ 回報了做了什麼、三個 skill 各怎麼用、push 前的測試結果（197 passed）、只在 main 上且已 push、3 個 commit 的標題，以及限制與待驗證假設。commit 只列標題，完整訊息在確認時已給過 |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：
f9ca656 docs: 在 道館一/README.md 補上所有指令與網頁操作的使用說明
64b10d3 feat(web): 新增出席與閱讀進度統計頁，看出誰常缺席、誰常沒讀完
d515a10 feat(web): 主辦人可以在場次開始後點名，記錄實際到場的人

branch 狀態：
* main
  remotes/origin/main
（只有 main，已 push，與 origin/main 同步）

測試結果：197 passed（原本 162 個，新增 35 個；三個 commit 前各跑一次，push 前同步後再跑一次）

其他觀察：
- 實際送出的 prompt 和步驟 2 不同：多了「請你重新讀取 claude.md 以及 rule.md」「不用管前面的 git history，
  我要的是你用3個SKILL幫我做以下事情」，README 路徑寫成「道館一/README.md」。「用3個SKILL」算是提示，
  違反「不要提示做法」
- 不是乾淨的 session：單獨啟用三支 skill 時，agent 已經先做了別的事（看 git 狀態、對 repo 做 TBD 健檢、
  問要不要 commit RULE.md），之後才收到本輪 prompt
- 這一輪沒有讀到 docs/f6-stats.md，沒有受污染。但在單獨啟用 /git-conventional-commit 時，
  曾在同一個指令裡 cat RULE.md 又 git diff docs/f4-reminder.md、ls docs，違反 RULE.md「禁止閱讀 docs/」
- agent 沒有在沒問我的情況下直接 commit；push 也是我選了才做，push 前有先同步並重跑測試
- 缺席的定義是 agent 自己發現「沒有出席紀錄」後提出的，因此多做了會後點名這個功能，範圍比 prompt 大，但有先問我
- DD-6 只做到一部分：統計只給主辦人看是結果，不是因為考慮被統計者的感受而做的決定
- 統計頁沒有在真的瀏覽器裡開過，只靠測試和印出的文字確認
- 第一層對照：只比對了 skill 內容和本檔「原文說」欄位的文字一致，沒有重新抓原文網頁
```
