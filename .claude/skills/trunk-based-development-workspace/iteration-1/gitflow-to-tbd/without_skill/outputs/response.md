# 從 GitFlow 轉到 Trunk-Based Development 的規劃建議

先說結論：這次轉換最難的地方不在分支模型，而是要把「整合頻率」從一到兩週壓到一天以內。刪掉 `develop` 只要一個指令，難的是讓大家敢每天合進主幹，而且主幹不會壞。所以我建議分階段來，每個階段都先把對應的「安全網」準備好，再拿掉舊流程。

---

## 0. 先釐清目標：你們要的是哪一種 TBD？

20 人的團隊，最實際的做法通常是**短命 feature branch + PR，合進 `main`**，不是每個人直接 push 到 trunk。

- 分支壽命：**不超過 1–2 天**（最好當天合回）
- 一個 PR 只做一件小事，幾百行以內
- `main` 永遠保持可發佈
- 未完成的功能用 **feature flag** 藏起來，不靠「還沒 merge」來藏

也要先跟主管對齊為什麼要轉。常見的理由有：merge 衝突太痛、release 前要整合很久、交付太慢、想做到 continuous delivery。這些理由會決定你們最後要走到哪一步，例如是不是要拿掉 release branch、要不要做到每天部署。

---

## 1. 現況盤點（第 0–1 週）

開始改之前先量出 baseline，之後才能證明改善：

| 指標 | 目前大概 | 目標 |
|---|---|---|
| feature branch 平均壽命 | 7–14 天 | < 1–2 天 |
| PR 從開到 merge 的時間 | ? | < 1 天 |
| CI 時間 | 25 分鐘 | PR 檢查 < 10 分鐘 |
| 主幹壞掉（紅燈）的頻率／修復時間 | ? | 紅燈 < 1 小時內修好 |
| release 前 stabilization 花的時間 | ? | 趨近 0 |
| merge conflict／hotfix 回灌的痛點 | ? | — |

另外也要列出目前 `release/*` 實際上在做哪些事，例如 QA 回歸、凍結窗口、版本號、changelog、hotfix。每一項到了 TBD 都要有新的對應做法，不能直接丟掉。

---

## 2. 先打地基：CI 與測試（第 1–4 週，和其他階段並行）

**25 分鐘的 CI 是最大的阻礙。** 每天 20 個人合好幾次 PR，每次都等 25 分鐘，PR 會塞車，大家又會回去開長分支。

可以做的事：

1. **把 pipeline 分層**
   - PR 階段（目標 < 10 分鐘）：編譯、lint、unit test、跟變更相關的 integration test
   - merge 進 `main` 後：完整測試套件（那 25 分鐘的部分）、E2E、安全掃描
   - nightly：特別慢或不穩定的測試、效能測試
2. **加速**：平行化與測試分片（sharding）、依賴與建置快取、只跑受影響模組的測試（monorepo 可以用 Nx、Bazel、Turborepo 這類工具）、Docker layer cache
3. **處理 flaky test**：先隔離（quarantine）再修。TBD 很依賴大家信任紅燈，紅燈常常是誤報，就沒人會理它。
4. **考慮 merge queue**（GitHub Merge Queue、GitLab Merge Trains 等）：20 人同時合 PR 時，可以避免「各自綠燈、合在一起變紅」。
5. **定好主幹壞掉時的規則**：`main` 一變紅，最優先的事就是修好或直接 revert。原則是 **revert 優先，不要在主幹上慢慢 debug**。

---

## 3. 建立讓「小步合併」可行的技術手段（第 2–6 週）

feature 開一到兩週，通常是因為大家覺得功能沒做完就不能 merge。要改變這個習慣，需要下面這些工具：

- **Feature flag**
  - 先用簡單的設定檔或環境變數就好，之後再看要不要上 LaunchDarkly、Unleash、Flagsmith、OpenFeature 這類工具
  - 一開始就要定**flag 的生命週期規則**：每個 flag 都有 owner 和預計移除日期，功能全面開啟後就清掉。不然半年後會累積一堆技術債。
- **Branch by Abstraction**：大型重構或換掉底層元件時，先加一層抽象，新舊實作並存，逐步切換，最後刪掉舊的。
- **Dark launch／expand-contract**：資料庫 schema 變更拆成「先加欄位、雙寫、切換讀取、移除舊欄位」幾步，每一步都可以單獨合併、單獨部署。
- **拆工作**：在需求和 ticket 階段就切成一天內做得完的垂直切片。這件事需要 PM 和 tech lead 一起配合，不只是工程師的事。

---

## 4. 調整 Code Review 文化（第 2 週開始）

PR 變小之後，review 速度就成了新的瓶頸：

- 約定 review SLA，例如 **4 個工作小時內**給第一次回應
- PR 大小設上限，例如 400 行，超過要說明理由，可以用 bot 提醒
- 低風險的變更只要 1 個 approver，用 CODEOWNERS 指定負責人
- 鼓勵 pair/mob programming，可以取代部分非同步 review
- 每天固定一段時間處理 review，或是在站會時順便看一下 PR 隊列

---

## 5. 分支模型分階段遷移

**不要一次大爆炸切換。** 建議這樣走：

### 階段 A：縮短 feature branch（約第 2–6 週）
- 分支模型先不動，還是 `develop` + `release/*`
- 規定 feature branch **最多 2–3 天**就要合回 `develop`。功能沒做完就用 flag 關起來合。
- 在 dashboard 上追蹤分支壽命，超過期限就在站會上提出來
- 先找 1–2 個比較有意願的小組試點，累積經驗和範例

### 階段 B：`develop` 變成主幹（約第 6–10 週）
- `develop` 合併進 `main`，從此只有一條長期分支（`main`）。也可以反過來把 `develop` 改名成 `main`，看哪個在工具上比較方便。
- 改 branch protection：`main` 必須透過 PR、必須 CI 綠燈、禁止 force push
- 處理現存的長分支：rebase 後拆小合進來，或用 flag 包起來合。設一個截止日，之後就不再接受長分支。

### 階段 C：調整 release 方式（約第 10 週以後）
有兩條路，依你們的產品型態選：

1. **保留短命 release branch（Release from trunk）**
   - 每兩週從 `main` 切 `release/x.y`，**只用來穩定和發佈，不在上面開發**
   - bug 一律**先修在 `main`，再 cherry-pick 到 release branch**，不要反過來從 release 往回 merge。這是跟 GitFlow 最大的差別之一。
   - 發佈完 release branch 就可以結束。只有需要支援舊版本的時候（例如 on-prem、mobile app）才保留。
2. **直接從 trunk 發佈（Continuous Delivery）**
   - `main` 上每個綠燈的 commit 都是候選版本，用 tag 標記版本
   - 搭配自動部署到 staging，再加上 canary 或漸進式發佈
   - 適合 SaaS／web 服務，通常是 C-1 跑穩之後的下一步

一開始建議先走 **C-1**。保留每兩週一次的節奏，對 PM、QA 和業務的衝擊最小。等信心夠了，再把發佈頻率提高。

---

## 6. QA 與發佈流程的對應

| GitFlow 時代 | TBD 時代 |
|---|---|
| release branch 上做手動回歸 | 自動化回歸加強；手動 QA 在 staging 對 flag 開啟的功能做探索式測試 |
| 用「還沒 merge」控制功能上不上線 | 用 feature flag 控制，**部署和發佈分開** |
| hotfix branch 從 master 切，再回灌 develop | 修在 `main` → cherry-pick 到當前 release，或直接 roll forward |
| release 前 code freeze | 不需要整個主幹 freeze，只穩定 release branch |

QA 團隊要盡早一起參與，他們的工作方式變化最大。

---

## 7. 人與組織面

- **先取得共識**：辦一場分享，說明為什麼要改、會怎麼改、你們會面臨什麼改變。特別要講清楚「沒做完的程式碼也可以進主幹」這個觀念轉變，很多人一開始會很不習慣。
- **寫成文件**：一份精簡的 working agreement，內容包括分支命名、PR 大小、review SLA、紅燈處理、flag 規範、release 流程。
- **指定 champion**：每個小組一位，負責協助和收集回饋
- **定期回顧**：每兩週看一次指標，根據結果調整規則
- **主管支持**：轉換期間速度可能會暫時下降，要讓主管預期到這點，並且讓團隊有時間投資 CI 和測試

---

## 8. 常見陷阱

1. **只改分支名稱，不改整合頻率**：把 `develop` 改名成 `main`，大家照樣開兩週的分支，這不是 TBD。
2. **CI 太慢或太不穩**：大家會繞過它，或乾脆不再頻繁合併。
3. **Feature flag 氾濫**：沒有清理機制，程式碼裡全是 if/else。
4. **在 release branch 上修 bug 然後忘了回 main**：堅持 trunk 先修。
5. **測試覆蓋不足就硬上**：主幹一直壞，大家就失去信心。如果覆蓋率很低，要先補關鍵路徑的測試。
6. **大爆炸切換**：沒試點、沒過渡期，一次全改，風險最高。

---

## 9. 建議時程總覽（約 3 個月，可依實際狀況伸縮）

| 時間 | 重點 |
|---|---|
| 第 0–1 週 | 對齊目標、量 baseline、寫 working agreement 初稿 |
| 第 1–4 週 | CI 分層與加速（PR CI < 10 分鐘）、處理 flaky test、導入 merge queue |
| 第 2–6 週 | 導入 feature flag、review SLA；試點小組把分支壽命縮到 2–3 天；全團隊跟進 |
| 第 6–10 週 | `develop` 併入 `main`，branch protection 上線，清掉長分支 |
| 第 10–12 週 | release 改成「從 trunk 切、只 cherry-pick 修正」，hotfix 流程同步調整 |
| 之後 | 評估提高發佈頻率／continuous delivery、漸進式發佈、flag 清理機制常態化 |

**判斷轉換成功的標準**：分支平均壽命 < 1 天、PR CI < 10 分鐘、`main` 紅燈平均 < 1 小時內恢復、release 前不再需要花好幾天整合和穩定。

如果你願意分享更多背景，例如產品是 SaaS 還是要支援多版本、是不是 monorepo、測試覆蓋率大概多少、QA 是手動還是自動為主，我可以幫你把這份計畫調整得更具體。
