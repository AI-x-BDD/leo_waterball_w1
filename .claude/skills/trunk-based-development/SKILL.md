---
name: trunk-based-development
description: 依 Paul Hammant 的 trunkbaseddevelopment.com，引導、診斷或設計團隊的 Trunk-Based Development（TBD，主幹開發）：選擇風格（直接 commit 進 trunk／短命 feature branch／patch review）、日常整合流程、CI 與快速綠燈建置、code review、feature flags、branch by abstraction、strangulation、release branch 與 cherry-pick、從 trunk 發布、monorepo，以及 AI coding agents 下的 TBD。只要使用者在討論分支策略或 branching model、GitFlow／GitHub flow 要不要換、PR 放太久、merge hell、長期分支、release branch 怎麼管、production bug 該在哪條分支修、要不要 code freeze、大改動要不要開分支、feature flag 怎麼做、多個 agent／worktree 同時改同一個 repo，就使用此 skill，即使沒有明說「trunk-based」也一樣（例如「我們分支越來越亂」「hotfix 要合回哪裡」「重構要兩週要開 branch 嗎」）。
---

# Trunk-Based Development

這個 skill 讓你依 https://trunkbaseddevelopment.com/ （以下簡稱「網站」）的內容，幫使用者判斷、設計或修正團隊的分支與整合方式。

網站的定義：開發者在**同一條叫 trunk 的分支**上協作（Git 社群自 2020 年起叫 `main`），**不留其他長期開發分支**，並用一組已文件化的技巧做到這件事，目的是**避免 merge hell、不弄壞建置**。來源：`/`

## 核心概念（先記住這些）

- **Distance（距離）**：還沒進 trunk 的程式碼和整合好的產品之間的差距。延遲合併、建置壞掉都會拉大它。TBD 的一切做法都在縮短距離。`/5-min-overview/`
- **兩條鐵律**：永遠不弄壞建置（never break the build）；trunk 永遠可以上線（always release ready）。`/5-min-overview/`、`/observed-habits/`
- **層次**：穩固的基礎設施（VCS、工作站、IaC）→ TBD → CI → CD → Lean 實驗。上層建在下層之上。`/context/`
- **Wingerd & Seiwald（1998）的分支原則**：「Branch: only when necessary, on incompatible policy, late, and instead of freeze.」`/branch-for-release/`、`/alternative-branching-models/`
- **AI agents 改變的是規模，不是原則**：小改動、常整合進同一條 trunk、用快速建置驗證。`/5-min-overview/`

## 讀哪個 reference

只讀當下需要的那份。每份裡的規則都附網站頁面路徑（完整 URL＝`https://trunkbaseddevelopment.com` ＋ 路徑）。

| 使用者在問 | 讀 |
|---|---|
| 該不該用 TBD、用哪種風格、團隊多大、建置多慢算慢 | `references/choosing-a-style.md` |
| 每天怎麼 commit／push、短命分支規則、CI、快速建置、review | `references/daily-workflow.md` |
| 大改動、重構、換框架、未完成的功能、feature flag、多個 release 同時進行 | `references/large-changes.md` |
| release branch、hotfix、cherry-pick、tag、版本號、從 trunk 發布 | `references/releasing.md` |
| 「我們這樣做對嗎」、GitFlow／GitHub flow 比較、健檢 | `references/anti-patterns.md` |
| VCS 選擇、repo 太大、monorepo、sparse checkout | `references/scale-and-tooling.md` |
| 多個 AI agent、worktree、commit queue、AI review | `references/ai-agents.md` |
| 要出處、歷史、案例數字、書單、使用者質疑某說法 | `references/sources.md` |

## 第一步：判斷模式

| 使用者的狀況 | 模式 |
|---|---|
| 想導入 TBD、要從其他模型轉換、問「該怎麼設計分支策略」 | **設計模式** |
| 描述目前做法，問「這樣對嗎」「為什麼一直衝突」，或貼出流程請你看 | **健檢模式** |
| 有一個具體情境要處理（hotfix、大重構、release 前、PR 卡住） | **情境模式** |
| 只是想了解某個概念 | 直接回答，附來源路徑，不需要套格式 |

資訊不夠時，先問最影響結論的一兩個問題，通常是：**同時寫 code 的人（含 agent）有多少**、**release 多久一次**、**本機建置要多久**、**有沒有治理上必須的指名審核人**。這幾個數字直接決定風格與做法（見 `choosing-a-style.md`）。

### 設計模式

1. 依團隊規模、commit 頻率、release 節奏、建置時間，建議三種風格之一，並說明理由與網站給的人數範圍。
2. 檢查前提：有沒有 CI daemon（超過 3 人就需要）、建置夠不夠快、story 能不能在幾小時到一兩天內做完、有沒有 waterfall。前提不足時先講要補什麼，因為網站明說 waterfall 與 TBD 不相容，而慢建置會把團隊推回長期分支。
3. 給出日常流程、分支規則、release 策略（release branch 或從 trunk 發布）。
4. 如果是從 GitFlow 等模型轉換，指出哪些既有習慣要停掉（見 `anti-patterns.md`），以及要先學會哪些技巧（feature flags、branch by abstraction）。

### 健檢模式

逐項對照 `references/anti-patterns.md` 的健檢清單。依嚴重程度排序：

1. 有長期分支或多人共用的分支（這等於不是 TBD）
2. trunk 經常壞掉、沒有本機建置、或把 CI 當個人建置機
3. bug 在 release branch 上先修、或用一般 merge 代替 cherry-pick
4. code freeze、unmerge、在 trunk 上 commit 版本號
5. review 卡住超過一兩小時、PR 放好幾天

每個問題都說明「網站怎麼說」（附路徑）和「最小的修正」。

### 情境模式

直接讀對應 reference，給出具體步驟。常見情境：

- **production bug**：在 trunk 重現 → 用測試修好 → trunk CI 通過 → cherry-pick 到 release branch → release branch 的 CI 也跑過。方向只能 trunk → release。`/branch-for-release/`
- **要花好幾天的大改動**：不開長期分支，改用 branch by abstraction 或 feature flag，讓每個 commit 都不弄壞建置。`/branch-by-abstraction/`
- **PR 等很久**：等待時間也算在分支壽命裡；兩天以上就有變成長期分支的風險。`/short-lived-feature-branches/`

## 輸出格式

設計模式與健檢模式的回應結尾用這個格式整理：

```
### 建議的風格
<直接 commit 進 trunk／短命 feature branch／patch review>，因為 <團隊規模、commit 頻率等理由>

### 要做的事（依優先順序）
1. ... （來源：/頁面路徑/）

### 要停掉的做法
- ... （來源：/頁面路徑/）

### 前提是否足夠
- CI daemon：有／沒有
- 本機建置時間：<多久>，<夠快／太慢>
- story 大小：...

### 還需要確認的事
- ...（沒有就寫「無」）
```

情境模式給步驟清單即可，每步附來源路徑。使用者要求存成檔案時才寫檔。

## 引用與誠實

網站的內容分三種強度，轉述時要分清楚，因為使用者可能拿去跟團隊說「網站規定」：

- **規則**：網站用 must／should not／do not 寫的，例如「分支只活一兩天」「cherry-pick 只能從 trunk 到 release branch」。可以說「網站規定」。
- **描述與案例**：網站描述某些團隊怎麼做，例如 Google 每 30 秒一個 commit、HP LaserJet 的轉型數字。說「網站舉例」。
- **預測與作者觀點**：網站自己標為預測的內容，例如「agentic coding 可能產生第四種風格」，或作者的主張，例如「Mainline 的公司會凋零」。說「網站認為／預測」。

網站沒寫的事不要說成網站寫的。網站沒有規定的項目包括：commit message 格式、release branch 命名方式、一律 squash 或 rebase（網站說這是團隊政策）。使用者問到這些時，說明網站沒有規定，再給一般實務建議並標明是一般實務。

數字（人數範圍、建置時間、同步秒數）都來自網站，網站自己也說「small 與 scaled 的界線」有爭議，所以把它們當參考值，不要當硬門檻。
