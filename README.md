# leo_waterball_w1：用三支開發流程 skill 做讀書會管理工具

## 關於這個 repo

我在這個 repo 整理了三支開發流程的 skills：雙鑽石（Double Diamond）、慣例式提交（Conventional Commits）、主幹式開發（Trunk-Based Development），用來解決「AI agent 一拿到需求就開始寫程式、commit 訊息隨便寫、分支和整合沒有章法」的問題。

我用這三支 skill 從零開發了一個小型軟體專案「讀書會管理工具」，做完 7 個功能，並逐輪記錄 agent 有沒有照 skill 做。

## 結構說明

| 路徑 | 內容 |
|---|---|
| `.claude/skills/` | Claude Code 格式的 skills |
| `.agents/skills/` | Codex／.agents 格式的 skills（與 `.claude/skills/` 內容一致） |
| `VERSION` | template 版本 |
| `道館一/` | 用三支 skill 開發的讀書會管理工具（Python 本機網頁＋pytest） |
| `道館一/docs/` | 測試計畫、F1–F7 每輪的測試紀錄、觀察報告 |
| `道館一/docs/video/` | 一分鐘介紹影片、旁白腳本與產生影片的程式 |
| `RULE.md` | 給 agent 的專案規則（除專有名詞外一律用繁體中文） |

> 以上 `.claude/skills/`、`.agents/skills/`、`VERSION` 是《AI x BDD》課程平台抓取與展示 skills 的固定位置，請勿更名、搬移或刪除。

## 道館作業

本 repo 用於繳交 **道館一**：

1. **三支 Skill 的完整資料夾**：`.claude/skills/` 與 `.agents/skills/` 下的 `double-diamond-principle`、`git-conventional-commit`、`trunk-based-development`，包含 `SKILL.md`、references、evals 與腳本。
2. **同一個專案完成五到八個功能的 git commits**：本 repo 的完整歷史保留了讀書會管理工具 7 個功能的所有 commit，用 `git log --oneline` 就能看到。
3. **人類觀察**：哪些原則有被遵循、哪些沒有、從哪個實際結果看出來、有哪些優化空間，見 [道館一/docs/observations.md](道館一/docs/observations.md)。
4. **一分鐘介紹影片**：[道館一/docs/video/gym1-intro.mp4](道館一/docs/video/gym1-intro.mp4)，旁白腳本在 [道館一/docs/video/script.md](道館一/docs/video/script.md)。

## Skills 與設計想法

以下說明這個 repo 收錄的 skills，以及我設計時的考量。

### `double-diamond-principle`

- **用途**：用英國 Design Council 的雙鑽石（Discover → Define → Develop → Deliver）引導、定位或檢核一個專案，擋住「還沒搞懂問題就開始做解法」。
- **使用時機**：拿到新需求、還不確定真正的問題是什麼；或需求已經指定了解法、想直接開工的時候。
- **設計想法**：AI agent 最常見的毛病是拿到需求就寫程式。我讓它先追問使用者與問題、收斂出 design brief、提出多種做法再選，並把沒做過的使用者研究標成「待驗證假設」，不能假裝做過。原文沒寫到的實務做法都標成【實務】，不說成 Design Council 的規定。
- **驗證狀態**：已在本 repo 7 輪開發中實際使用，另附 3 個 eval。

### `git-conventional-commit`

- **用途**：讀取 staged 變更，依 Conventional Commits 1.0.0 撰寫 commit message，用附的 `validate_commit_msg.py` 驗證格式，請使用者確認後才 commit。
- **使用時機**：要 commit、寫或改 commit message、拆分 commit、判斷該用 `feat` 還是 `fix`、標示 breaking change 的時候。
- **設計想法**：只強制規範本身的 16 條規則，不額外加 Angular／commitlint 的慣例；語言和 scope 沿用專案歷史；一個改動符合多種 type 時建議拆 commit；commit 前一定要給使用者確認。
- **驗證狀態**：已在本 repo 7 輪開發中實際使用，另附 3 個 eval。

### `trunk-based-development`

- **用途**：依 trunkbaseddevelopment.com 引導、診斷或設計分支與整合方式：選風格（直推 trunk／短命 feature branch／patch review）、feature flag、branch by abstraction、release branch，以及 AI coding agents 下的 TBD。
- **使用時機**：討論分支策略、PR 放太久、大改動要不要開分支、hotfix 要修在哪條分支、多個 agent 同時改同一個 repo 的時候。
- **設計想法**：每條建議都附網站頁面路徑，並區分「網站規定」「網站舉例」「網站預測」三種強度，避免使用者拿去跟團隊說「網站規定」卻其實沒寫。
- **驗證狀態**：已在本 repo 7 輪開發中實際使用，另附 3 個 eval。

## 實際結果與觀察

7 個功能、加入 skill 之後的 42 個 commit 全部符合 Conventional Commits 格式，每輪結束時 `main` 都能執行、測試全過（最後 199 passed）。完整觀察與證據見 [道館一/docs/observations.md](道館一/docs/observations.md)。

**最大發現：agent 從頭到尾沒開過 branch。** 七輪的所有功能都直接 commit 到 `main`。直推 trunk 本身是合法風格，但 skill 要求的「先問團隊規模、release 頻率，選定風格並說明理由」從沒發生；直推需要的 CI、commit 前驗證也沒建立。F4 寄 email 這種一次做不完的大改動，也沒有用 feature flag 或 branch by abstraction，11 個檔案一次進 `main`。

| skill | 有遵循 | 沒有遵循 |
|---|---|---|
| `double-diamond-principle` | 每輪先問問題才寫程式、列待驗證假設、會退回前面的階段 | 沒逐階段確認、只問主辦人沒問成員、多方案常常是讓使用者選 |
| `git-conventional-commit` | 格式全對、type 正確、不相關的變更會拆 commit | commit 前常沒給完整訊息確認，或確認後才加署名 |
| `trunk-based-development` | push 前都跑測試、`main` 一直是綠的 | 沒選風格就直推、大改動沒用 flag／BbA、有一個 commit 跑不出測試 |

**優化空間**：trunk-based-development 加一步「開工前寫下風格與理由」，agent session 預設開短命 branch 並在本輪合回；git-conventional-commit 把「完整訊息→驗證→確認→commit」寫成不可跳的順序；double-diamond-principle 每個階段結束都停下來確認，並附「去問成員」的問題範本。

## 交流

這些 skills 歡迎直接取用，或依你的專案調整。如果有使用上的問題或改進建議，歡迎開 issue 與我討論。

---

## 官方宣告（以下區塊請保留）

本 repo 為[水球軟體學院](https://world.waterballsa.tw)《AI x BDD：規格驅動全自動化開發術》課程的學員產出，用於公告課程中道館作業的展示，並依[官方 Template](https://github.com/AI-x-BDD/aixbdd-skill-homework-template) 建立。

《AI x BDD：規格驅動全自動化開發術》課程四大特色：

1. **【軟工方法論＋結果導向】**
   只談 AI coding 不談軟工方法論，是不學無術！課程中強調結果導向的開發方法：只要訂好驗收標準，就可以 One-Shot 開發到位！
2. **【最完整的 SDD 概念與實作】**
   市面上最完整的 SDD 課程，一次教你 Skills、SDD、TDD、BDD 的知識與實踐，輕鬆實踐高效可靠全自動開發。
3. **【企業級實戰導入】**
   用企業級實踐導入高規格，不只學會工具，更知道如何舉一反三完全客製化企業專案需求。
4. **【課程教學方式與物超所值】**
   這是一堂理論、實務跟實戰三者兼具的 SDD 線上課程，用工作坊級別的學習體驗，不是只是教概念，而是直接帶著做！

[了解更多課程內容說明](https://waterballs.tw/Ghl6O)

## 開源專案：AI x BDD

水球老師把這套 AI x BDD 的方法論做成開源 pipeline skill：把產品迭代寫成 Gherkin，再一路帶到 RED → GREEN → REFACTOR。

覺得有幫助，歡迎給它一顆 Star：

[![Star Waterball-Software-Academy/aixbdd](https://img.shields.io/github/stars/Waterball-Software-Academy/aixbdd?style=social)](https://github.com/Waterball-Software-Academy/aixbdd)

## 相關問題洽詢管道

1. [水球軟體學院 LINE 官方帳號](https://lin.ee/STIsOLZ)
2. 客服信箱：[support@waterballsa.tw](mailto:support@waterballsa.tw)
3. [水球軟體學院（社群）Discord](https://discord.gg/Ymjz7NmZXn)

---

© 2026 水球球特務有限公司版權所有，侵害必究。
