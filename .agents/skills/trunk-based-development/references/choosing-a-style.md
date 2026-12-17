# 選擇風格與決策因素

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定；標【數字】者為網站給的參考值。

## 三種日常 TBD 風格（`/styles/`）

網站說選擇取決於團隊大小、release 節奏、想要的 commit 頻率。

| 風格 | 適用的「同一個 repo 活躍 committer 數」 | 怎麼進 trunk | 主要取捨 |
|---|---|---|---|
| 直接 commit 進 trunk（Committing straight to the trunk） | 1–100 | 本機完整建置通過後直接 push | 吞吐量最高；但每個人都要「extremely sure」不會弄壞建置。壞了就手動或自動 revert；有團隊會公布 known-good commit hash，包裝 git pull 只拉到那裡 |
| 短命 feature branch（Short-Lived Feature Branches） | 2–1000 | PR，經過有優先處理的 code review 後合併 | reviewer 要及時回應；review 慢會讓 story 拖超過一天；PR 裡的 commit 常比直推時多 |
| 綁定式 patch review（Coupled "Patch Review" System） | 2–40,000 | commit 進 trunk 之前先經 review 系統（Google Mondrian 2006、Gerrit、Rietveld、Phabricator） | review 存在版本控制之外 |

**AI agents**：agents 使用的仍是這三種風格。網站另外描述了「agent-batched delivery」：一個開發者交給 agent 多個任務，agent 依序做或分給在不同 worktree／clone 裡的 sub-agents，自己和 trunk 對齊、跑建置，再整批交付。【規則】整批要以**小而各自可建置的 commits** 落地，讓人能 review、壞了能單獨 revert；未完成的部分放在 flag 或 branch by abstraction 後面；一批的大小應像一個 story，而不是一份規格書。網站**預測**可能出現第四種風格，但需要新的 VCS 支援，並自己標明這是預測。`/styles/`

### 什麼時候從「直推」換成「短命分支」

- 【數字】沒有 AI agents 時：「it is now up to 15 people. With 16 or more, the team is more productive with short-lived feature branches.」`/short-lived-feature-branches/`
- 【數字】2000 年代曾有多達 100 人直推的團隊（靠快速 revert、鎖 trunk、「check-in ceremony」）；現在非 AI 團隊直推通常少於 16 人。`/committing-straight-to-the-trunk/`
- 【數字】歷來的經驗界線：100 人（有經驗的 XP 團隊），或 10 人、2 人（PR 團隊）。`/styles/`
- 有 agents 時：改算**同時寫入的數量和尖峰 commit 頻率**，不是人數。改用 PR 會把瓶頸移到人類 review，除非 review 由 AI 主導；另一個選擇是直推 trunk 但前面放 commit queue。`/short-lived-feature-branches/`
- 新創與快速成長公司：治理上通常較少需要 PR，直推 trunk ＋ commit queue ＋ AI-led review 是自然的起點，前提是測試和建置跟得上。`/committing-straight-to-the-trunk/`、`/short-lived-feature-branches/`
- 例外：企業治理可能要求每個改動都要有指名的人類審核人（職責分離），這時不論團隊大小都保留 PR。`/styles/`、`/short-lived-feature-branches/`

### 建置時間與 commit 頻率的關係（`/styles/`）

- 「If your build is 10 seconds… and there is one commit every five minutes, then you are in a good position.」
- 「If your build is five minutes and your team's commits arrive every ten seconds, then you're in hell.」
- 【數字】Google：每 30 秒一個 commit；網站提到 Anthropic：「one every three seconds」。

### `/styles/` 列出的取捨清單

monorepo 的建置範圍（Bazel 不會建全部）、push／pull 瓶頸、建置中位數時間 vs. commit 頻率、建置基礎設施跟不跟得上、不要拿建置自動化當拐杖、用後續 commit 修正、把重構和功能 commit 分開、push 後才 review、每個開發者同時跑幾個 agent、人類 vs. AI review、有沒有 commit／merge queue。

### 本機建置的重要性（`/styles/`）

【規則】團隊在 commit／push 之前先在本機跑完整建置（compile、unit tests、integration tests），「do not **at all** use build automation as a crutch」。

## 決策因素（`/deciding-factors/`）

### Release 節奏

- **Iteration 長度**：一到三週或沒有 iteration。四週以上且長度隨 release 遠近變動的 iteration 會讓 CD 很難。有 agents 時瓶頸移到 review 與 release，網站傾向更短的 iteration 或連續流動。
- **Waterfall**：【規則】與「不弄壞建置」不相容。有 agents 時小心「waterfall in miniature」：一次生成一大份規格，應拆成小增量。
- **Story 大小**：【規則】「Trunk-Based Development needs you to have small stories/tasks」，理想是幾小時內就能推去 review。超過「a couple of days」的 story 會給團隊開分支的壓力。「An agent can complete a story in an hour, and that story can, and should, still land as several small commits.」INVEST 對 commit 和 story 一樣適用。
- **建置時間**：【數字】幾分鐘可以維持高 commit 頻率；「30 minutes or worse」就只剩一天幾個 commit。

### VCS 技術選擇

- 【數字】同步：已是最新時「less than three seconds」；trunk 比本機新時「no more than fifteen seconds」。舊的 ClearCase、PVCS Dimensions 要 30–45 分鐘，使 TBD 不可能。
- **Binary 放 repo**：Perforce 可處理 TB 級；Git 需要 Git-LFS。
- 【數字】**Repo 大小**：Git／Mercurial 歷史（不含 LFS）不應超過「1GB」。對策：封存後開新 repo、`--shallow-since` 淺 clone、partial clone。

### 尖峰 commit 頻率

純 Git 會有「race to push」（被同事的 push 擋住）。GitHub Merge Queue（2023 年 7 月 GA）可自動化合併到忙碌的分支。極高頻率仍會有競爭；VFS for Git（已進入維護模式）部分就是為此而做，現由 Scalar（Git 2.38 起內建）取代。

### Conway's Law

組織會做出反映自身結構的系統。如果組織不適合 monorepo，微服務可能更合適。

### 資料庫 migration

schema 變更要放在版本控制裡管理，包括欄位變動時的既有資料。網站指向 Ambler & Sadalage《Refactoring Databases》與《Continuous Delivery》。

### 共享程式碼

團隊通常有共同所有權規則、客觀的貢獻標準和及時 review。可以設目錄層級的寫入權限，但【規則】讀取絕不限制：「everyone can see everything」。

## 適用條件摘要

- 適用：任何在同一個應用或服務上工作的團隊（`/5-min-overview/`），規模從一人到數萬人（依風格而定）。
- 不適用或需要先改變的：waterfall；story 要做好幾天以上；建置 30 分鐘以上；VCS 同步很慢（`/deciding-factors/`）。
- 網站自己承認：「small」與「scaled」的界線取決於團隊大小與 commit 頻率，「open to debate」。`/`
