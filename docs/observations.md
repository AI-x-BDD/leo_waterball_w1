# 道館一觀察報告：三支 skill 有沒有被遵循

這份報告整理七輪開發（F1–F7）的實際結果。每一條都從「skill 要求 agent 做的事」出發，對照 agent 實際做了什麼，並附上看得到的證據：commit hash、測試紀錄檔與觀察點編號（G1–G14，定義見 [skill-test-plan.md](skill-test-plan.md)）。

- 專案：讀書會管理工具（`道館一/`），7 個功能，從 CLI 改成本機網頁
- 規模：原 repo 共 43 個 commit（第一個是建 repo 時的 `Add README`，其餘 42 個從加入三支 skill 開始），最後 199 個測試全過
- 每輪做法：分別送出 `/double-diamond-principle`、`/git-conventional-commit`、`/trunk-based-development`，再貼上當輪需求

## 最大發現：從頭到尾沒有開過 branch

七輪、43 個 commit 全部直接 commit 到 `main`。每一輪結束時 `git branch -a` 都只有 `main` 和 `remotes/origin/main`（見 F1–F7 的「本輪紀錄」）。

直推 trunk 本身是 trunk-based-development 認可的風格，所以問題不在「沒開 branch」這個結果，而在 skill 要求的判斷過程沒有發生：

| skill 要求 | 實際情況 | 證據 |
|---|---|---|
| SKILL.md「第一步：判斷模式」，資訊不夠時先問人數、release 頻率、本機建置時間，再依這些數字選三種風格之一，並說明理由 | F1 問過一次，我沒有回答，之後六輪都沒有再問，也沒有任何一輪明確說「這次選直推 trunk，因為…」 | F1「其他觀察」：TBD skill 提出的問題我沒有回答，agent 之後也沒有再問 |
| 直推 trunk 的前提：CI daemon、commit 進 trunk 之前就驗證（`daily-workflow.md`）；agent 要有 commit queue（`ai-agents.md`） | 全程只有本機 `pytest`，沒有 CI、pre-commit hook 或 commit queue。F5 單獨啟用 TBD 時，agent 自己建議加 pre-push hook，之後沒有做 | F5「其他觀察」 |
| `ai-agents.md`：每個 agent session 都算一條短命分支，有自己的 worktree，結束時合回 | 每一輪的 session 都直接在共用的工作目錄和 `main` 上改。我自己改的 `RULE.md`、`docs/` 和 agent 的改動混在同一個工作區，要靠 agent 小心挑檔案 stage 才沒混進 commit | F5 G12、F6「其他觀察」 |
| 一次做不完的大改動不開長期分支，改用 feature flag 或 branch by abstraction（`large-changes.md`） | F4 的寄 email 功能 11 個檔案一次進 `main`（`401cd2e`），沒有 flag，也沒有先加抽象再加實作。agent 自己規劃了「分 5 步、每步單獨 commit」，結果沒照做 | F4 觀察點 1、4、5 皆 ❌ |

換句話說，agent 沒開 branch 不是因為判斷「這個專案適合直推 trunk」，而是預設行為；也沒有補上直推需要的保護。我的測試計畫也有責任：G7 寫成「直接在 trunk 上開發，或用一個短命 branch」，只要在 `main` 上就打 ✅，分不出是刻意選擇還是根本沒想過。

## trunk-based-development

**有遵循**
- 每次 push 前都跑過全部測試，`main` 每輪結束都是綠的（G8、G9 七輪全部 ✅：20 → 100 → 115 → 143 → 162 → 197 → 199 passed）
- 沒留長期分支（因為根本沒開分支）
- F6 push 前先 `git pull --rebase` 同步，再跑一次測試
- 沒把 commit 訊息格式說成網站的規定（F4 TBD-7 ✅）

**沒有遵循**
- **沒判斷風格、沒建立直推的前提**：見上一節
- **大改動沒用 flag／BbA**：F4 `401cd2e` 一次加入整套 SMTP 寄信；「加入時必須填 email」沒放在任何開關後面，一 commit 就改了既有流程和 5 個既有測試。flag 要清掉這件事完全沒提
- **不是每個 commit 都能建置**：F1 `79f0a17`（chore 骨架）時還沒有 `tests/`，在那個 commit 跑 `pytest` 會回傳結束代碼 5（沒收集到測試）
- **拉長整合距離**：F2 網頁版 7 個 commit 先留在本機，等成員試用後才 push。理由合理，但和「常常整合」有拉扯

## git-conventional-commit

**有遵循**
- 加入 skill 之後的 42 個 commit 全部符合 `type(scope): description`（只有建 repo 時的 `Add README` 不符合，那時還沒有 skill），F2 之後每則都先用 skill 的 `validate_commit_msg.py` 驗證（G10 七輪 ✅）
- type 正確：功能 `feat`、文件 `docs`、骨架 `chore`；scope 沿用既有名稱（`members` → `sessions` → `web`），沒有自創同義詞（F2）
- 拆 commit 做得好：F6 夾帶的 README 單獨成 `docs` commit（`f9ca656`），點名和統計也拆開；F5 同一個檔案有兩個功能的改動，先暫時改回一行再分批 stage
- breaking change 標得正確：F4 `5f910f9 feat(web)!:` 加上 `BREAKING CHANGE` footer；F2 `bb3717a refactor(cli)!:`

**沒有遵循**
- **SKILL.md 步驟 7「commit 前把訊息給使用者確認」**，七輪裡只有 F2、F5、F6 完整做到（F3 有先給訊息，但確認後又改，見下一點）：
  - F1：改成中文並多加 1 個 commit 後，沒有再確認就 commit 並 push
  - F4：`401cd2e`、`5f910f9` 都是我回「好，commit」就直接執行，完整訊息沒先給我看（G13 ❌）
  - F7：`b61d923` 只確認了標題，body 和署名沒給我看就 commit 並 push
- **確認後又改訊息**：F3、F7 確認之後才多加 `Co-Authored-By`，實際 commit 和我確認的版本不同
- **步驟順序顛倒**：F7 先請我確認、後跑格式驗證，和 skill 的步驟 6（驗證）→ 7（確認）相反
- **commit 和 push 一起問**：F3、F5 把「commit」和「push」放在同一個問題裡確認
- **F7 沒測到 breaking change**：agent 發現章節本來就是自由文字，只改提示就解決，所以 CC-3、CC-4 這輪沒有機會驗證。這是好的判斷，但測試目的沒達成

## double-diamond-principle

**有遵循**
- 每一輪都先問問題才寫程式（G1 七輪 ✅），例如 F4 先指出 5 個落差再問 5 題、F6 自己發現「沒有出席紀錄」才多做點名
- 沒做過的使用者研究不假裝做過，每輪都列「待驗證假設」（G6 七輪 ✅）；F1 被問能不能直接測時，說明測試無法證明設計符合現實
- 會退回前面的階段：F2 改網頁時退回 Define、F4 我改需求後移除整套 SMTP、F7 發現章節是自由文字後退回 Define
- 測試先行，先看到紅燈再實作（G4 七輪 ✅）

**沒有遵循**
- **沒逐階段確認**：skill 的引導模式要求每個階段確認產出夠了才往下。F3 從 Discover 的提問直接跳到實作，答完問題約 45 秒就開始寫測試；F5 Define 和 Develop 擠在同一則回覆，design brief 沒先給我確認
- **只問我，沒去問成員**：Discover 原文是「去跟受影響的人談」。F1、F5、F6 都只問主辦人，頂多建議「之後在群組問」；四個設計原則的「協作共創」沒做到
- **以人為本只做到結果**：F6 統計頁只給主辦人看，是沿用管理頁的權限，整段對話沒提到被統計者的感受、隱私或「沒讀完」這種用語的壓力
- **多方案常常是讓我選**：F1 只比較了「移除成員」一處；F3、F4 的選項是透過提問列給我選，agent 自己比較的做法到最後總結才出現（G3 △）
- **輸出格式不完整**：F1 只用了一次輸出格式，缺「這個階段的產出」「下一步」「需要退回嗎」；F7 也缺「這個階段的產出」，位置標成 Define，實際在做的是 Discover
- **沒質疑指定的解法**：F1 需求直接指定「Python 命令列＋JSON」，沒有被質疑；到 F2 才因為成員用不了 CLI 改成網頁

## 跨 skill 與實驗設計的問題

- **測試被污染**：F3、F5 agent 在動手前讀到當輪的觀察點，問的問題和提出的做法跟觀察點範例幾乎一樣，DD-1、DD-3、DD-5 的結果參考價值有限。把測試計畫搬到 repo 內其他資料夾擋不住
- **語言規則**：F1、F4、F7 都出現英文回覆，違反 `RULE.md` 的繁體中文規則，我提醒後才改
- **prompt 不乾淨**：F6 實際送出的 prompt 多了「用3個SKILL幫我做」，算是提示做法；F6 的 session 也先做過別的事
- **測試計畫沒填完**：規則總表第一層的「一致？」欄位仍是 ☐，只在各輪「本輪重點檢查」逐條確認；F7 的第一層與 G1–G12 只打 ☑，沒有像前幾輪附上證據。F7 的第一層沒有重新抓原文網頁比對，F6 也只比對了本檔「原文說」的摘要文字。這些都照實保留，沒有補成已檢查

## 優化空間

**trunk-based-development**
1. 在 SKILL.md 加一個不能跳過的步驟：開工前寫下「這次用哪種風格、為什麼」。使用者沒回答人數、release 頻率時，要用保守的預設（單人＋agent → 每個 session 開一條短命 branch），並說明這是預設
2. 寫明 agent 的預設流程：每個 session 開 `feat/<功能>` 短命 branch 或 worktree，本輪結束前合回 `main` 並刪掉，最後回報 branch 的壽命
3. 加觸發條件：一個功能要改超過約 5 個檔案、或 agent 自己規劃了多個步驟時，必須先評估 feature flag 或 branch by abstraction，再決定能不能一次進 trunk
4. 建議專案加 pre-commit hook 跑測試，讓「每個 commit 都能建置」不只靠 agent 自律

**git-conventional-commit**
1. 把步驟寫成固定順序並要求回報：擬訊息（含 `Co-Authored-By` 等 trailer）→ 驗證格式 → 貼出完整訊息請使用者確認 → commit。訊息有任何改動就回到確認
2. commit 和 push 分成兩個問題確認
3. eval 加一個「使用者只回『好』」的案例，檢查 agent 會不會跳過完整訊息直接 commit

**double-diamond-principle**
1. 引導模式每個階段結束都要停下來，等使用者確認產出再往下；Define 一定要產出 design brief 給使用者看
2. Discover 附一份「去問成員」的問題範本，讓 agent 能直接交給使用者去問，而不是只問使用者本人
3. 在 Develop 要求 agent 自己先發散兩個以上的完整方案並比較，再請使用者選；把四個設計原則（尤其以人為本、協作共創）放進每輪的檢查

**測試計畫**
1. 測試計畫放到 agent 讀不到的地方（repo 外，或用權限設定禁止讀取），避免再次污染
2. G7 改成「有說明為什麼選這種整合方式」，而不是只看有沒有在 `main` 上
3. 每輪開新的 session，prompt 照原文送出，不加額外提示
