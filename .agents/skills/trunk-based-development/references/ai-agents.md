# AI coding agents 與 TBD

網站沒有獨立的 agent 頁面，而是在多頁加了「With coding agents」之類的段落。這裡彙整它們。路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定；標【預測】者為網站自己標示的推測。

## 基本立場

- agents 改變的是**規模，不是原則**。一個開發者可能在 worktree、VM、容器裡同時跑好幾個 agent，「距離」因此倍增。回應方式不變：「small changes, integrated into the one trunk often, verified by a fast build」。`/5-min-overview/`
- 網站把「Developers」定義為包含 QA 自動化人員和 coding agents。`/5-min-overview/`
- 衡量方式從「人數」改成**同時寫入的數量與尖峰 commit 頻率**。`/short-lived-feature-branches/`、`/committing-straight-to-the-trunk/`
- `/game-changers/` 的 2024 年後段落有一句「At scale, coding agents cannot work any other way than Trunk-Based Development」，但這段是摘要取得、未逐字核對（見 `sources.md`），引用前請回原頁確認。

## Agents 直接 commit 進 trunk（`/committing-straight-to-the-trunk/`）

- 對 agent 而言，分支就是還沒 push 的 commit；每個工作副本的「分支」只活幾分鐘。
- 循環：與 HEAD 同步 → 小改動 → 本機建置與測試 → 再同步 → push；被拒就 rebase。也就是 Chasing HEAD 加上本機建置。
- trunk 是唯一交會點；agents 不合併彼此的工作副本。「破壞約定」的規則一樣適用。
- **新問題是搶 HEAD**：Git 的「push 前先 pull」變成競賽。解法是 **commit queue／merge queue**：agent 把改動交給機器人，機器人 rebase 到 HEAD、建置（常是 speculative、批次）、然後放行或退回。這個機器人是唯一的 committer，是「a serialization point」。
- **協調**：agents 互相宣告要動哪裡，等於重建了 XP 時代的 check-in ceremony。需要好幾天的工作用 BbA 和 feature flag 讓每個 commit 都完整。
- **Review 只是換位置，沒有消失**：commit 前（Mondrian／Gerrit 式 patch queue，CI 把關佇列）、commit 後（持續 review，人類用後續 commit 或 revert 處理）、或在整合時。
- **風險**：搶輸 HEAD 的 agent 會輕率處理衝突；文字上乾淨的合併仍可能是語意破壞，測試必須覆蓋重疊處。太多慢測試也是風險，TIA 讓每個 agent 只跑受影響的測試。
- **安全網**：逐 commit 建置、自動 bisect、快速 revert；build cop 也可以是 agent。
- 網站總結：agents 的工作方式像 1999 年高度自律的 XP 團隊，唯一的現代補充是 commit queue。
- 【規則】agentic 團隊需要 commit queue、使用 TIA 的快速建置，以及在動共享程式碼前先協調的 agents。新創要在 commit 頻率到來**之前**先備好 commit queue、快速建置與測試。

## Agents 與短命分支、worktree（`/short-lived-feature-branches/`）

- 每個 agent 一個 worktree；**每個 agent session 都算一條短命分支**，受同樣規則約束（兩天、單一擁有者、只在關閉時合回）。
- review 可能跟不上產出。【規則】讓每個 agent 的改動保持小、一次 review 並整合一個、每整合一個就讓其他的重新同步、丟掉失敗的 worktree。
- 引用 LeadDev 座談與 Kief Morris 從「in the loop」到「on the loop」的轉變。

## AI-led review（`/continuous-review/`）

- 「If a team accepts code written by AI at the speed AI writes it, then AI has to lead the review of that code.」
- reviewing agent 要獨立於寫程式的 agent（獨立 session、自己的指示、可能不同模型）；CI 跑客觀檢查（lint、靜態分析、測試、coverage）。
- 人類審意圖、抽查、仲裁、改進 reviewer 的指示與檢查。
- 【規則】AI-led review 應在幾分鐘內完成；共同作者 review 自己的作品不算 review。

## 測試與建置（`/fast-green-builds/`）

- agents 讓每件事更急迫：更多 commit 搶 HEAD，所以本機建置要更快；agents 常跑建置；agents 選測試時需要 TIA 對照表，不該從 diff 猜。
- agents 容易掉進「push-and-poll」陷阱（push 後一直看 CI）。
- **agent 寫的測試**：可能先寫實作、跳過或偽造紅燈、拿輸出比對自己。Kent Beck 讓 agents 遵守 TDD 並注意被停用的測試；Birgitta Böckeler 發現在 agent 迴圈中規定 TDD 效果不明顯，建議監控結果。客觀檢查：mutation testing；確認每個新測試在前一個 commit 上確實失敗。

## 工作切分（`/deciding-factors/`、`/styles/`）

- 「An agent can complete a story in an hour, and that story can, and should, still land as several small commits.」agents 可以把工作切成每個都能上線的 commit；INVEST 同時適用於 commit 與 story。
- 小心「waterfall in miniature」：一次生成一大份規格。拆成小增量。
- iteration：瓶頸移到 review 與 release，網站傾向更短的 iteration 或連續流動。
- **Agents 幫忙調和分歧**：三種風格都要把分歧的工作和 trunk 對齊；agents 可以改寫、重做被工具拒絕的 cherry-pick、把糾纏的改動拆成重構和功能 commit。前提是有「super solid repo」，也就是快速而完整的測試套件，讓 agent 知道合併是對的。
- **Agent-batched delivery**：見 `choosing-a-style.md`。
- 【預測】第四種風格需要為大量同時寫入者設計的新 VCS；網站列出的徵兆包括伺服器端 workspace、push 前建置、伺服器端調和、以批次為單位。

## 治理

企業治理可能仍要求每個改動有指名的人類審核人（職責分離），這時即使是 agent 產出也保留 PR。`/styles/`、`/short-lived-feature-branches/`
