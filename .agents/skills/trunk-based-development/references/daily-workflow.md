# 日常流程：commit、短命分支、CI、快速建置、review

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定；標【數字】者為網站給的參考值。

## 目錄
1. 每次改動的循環
2. 直接 commit 進 trunk
3. 短命 feature branch
4. Continuous Integration
5. 快速、綠燈的建置
6. Continuous Code Review
7. 觀察到的好習慣

---

## 1. 每次改動的循環（`/5-min-overview/`）

1. 從 trunk 同步（trunk 應該是已知可建置的狀態）。
2. 做一個小改動。
3. 在本機跑建置，**在 push 到任何地方之前**。
4. 需要的話再同步一次、再建置一次。
5. 取得 review（pair programming 可以算；也可以用 PR 式的 review）。
6. commit 並 push 到 trunk。

- 【規則】永遠不弄壞建置；永遠可以上線。
- 【數字】每天從 trunk 拉很多次，以「hour-by-hour」的頻率整合；pull 只要「a matter of a few seconds」。
- commit「typically small」，粒度「is learned through experience」。大範圍改名或搬移這種「potentially larger commits」，要用讓隊友容易接收的技巧處理。
- 【規則】review 用的分支要「very short-lived」，review 完就刪；保留 review 意見作稽核，不保留分支。
- 安全網：CI daemon 盯著 trunk 和短命分支；壞了就鎖 trunk 並 roll back，或讓 CI 自動處理。最高標準是在 commit 進 trunk **之前**就驗證。

## 2. 直接 commit 進 trunk（`/committing-straight-to-the-trunk/`）

### 小團隊流程
1. 與 trunk 同步。
2. 做小改動。
3. 跑完整建置，**和 CI 跑的是同一套**。
4. 綠燈才 commit 並 push。
5. push 被拒就 rebase 再試（網站稱「Chasing HEAD」）。
6. push 後 CI 壞了：快速 revert，或先鎖 trunk 再 revert。

- 【規則】「everyone running the full build (the same build the CI demon would do) before the commit/push, and only pushing to trunk if that passes」。網站稱這是「an essential integration activity」，不能省。
- 【數字】快的建置約 1 分鐘，慢的是 10 分鐘以上。
- 盡量把用到 thread、socket、大量檔案 I/O 的 integration test 改成純 unit test。
- 三四人的小團隊，有人弄壞建置時可以直接往前修（fix forward）。
- **Semantic clash**：自動合併沒有文字衝突，但語意壞掉，例如一個人改了函式名稱、另一個人新增了呼叫者。只有建置能抓到。
- revert 可由 build cop（人或 bot）負責；Google（「35K committers in one trunk」）就是這樣。可以用腳本讓 pull 只拉到 CI 綠燈的 commit。
- Git、Mercurial 必須先 pull HEAD 才能 push；Subversion、Perforce 不需要。
- 好處：自己驗證（可加 pair 或獨立的 AI reviewer）後在方便的時候 push，形成「a flow of small commits」，每一個都能上線。
- 替代方案：短命 feature branch；patch review（Mondrian 2006、Gerrit、Rietveld、Phabricator）。【規則】在非 trunk 分支上跑自動化「is not Continuous Integration itself」。
- 工具：tbdflow（Claes Adamsson）自動化 fetch、rebase、WIP Guard 快照、push 前 CI 狀態檢查、Conflict Radar，並在 commit body 寫入意圖「breadcrumbs」（網站沒有定義格式）。

## 3. 短命 feature branch（`/short-lived-feature-branches/`）

### 流程
1. 從 main 開分支。
2. 在分支上工作，需要時與 main 同步。
3. 本機建置與測試。
4. 開 PR，取得**有優先處理的** code review。
5. 把分支更新到 main 的最新狀態，再合回 main（這是關閉分支的唯一時機）。
6. 刪掉分支。

### 規則
- 【規則／數字】「the branch should only last a couple of days」；「Any longer than two days, and there is a risk of the branch becoming a long-lived feature branch」。review 的等待時間也算在壽命裡。bug fix 分支也適用。網站說更好的名字是「short-lived change branches」，也有人叫 task 或 topic branch。
- 【規則】一條分支只給一個開發者，pair programming 時兩人。有 agents 時，單位是「一個開發者和他的 agents」；兩個開發者的 agents 在同一條分支上，風險等同兩個開發者共用。
- 【規則】可以從 main 合進分支；合回 main 只在關閉分支時。
- 每個開發者（或 pair）同時只有一條短命分支在進行。
- 【規則】**破壞約定（Breaking the contract）**，以下都不允許：
  1. 把無法單獨上線的中間成果合進 main
  2. 合進別人的分支
  3. 合進 release branch
  4. 第 2 點的變形：直接在工作站 clone 之間互相合
  5. 讓 pair 以外的人加入你的分支
- **陷阱**：「一個 story 一個 PR」是思維陷阱。高吞吐量的 XP 團隊每對 pair 一天有幾十個 commit。可以把同一個 story 拆成「重構 PR → 功能 PR → 重構 PR」。

### 更新分支的方式（個人偏好，網站不強制）
- `git stash` → `git pull` → `git stash pop`：結果永遠是分支 HEAD 上的一個 commit。
- `git rebase`：在本機解決衝突再 push。
- Speculative pull：push 前先從 main 拉；沒有需要合併時不留痕跡。

### Git worktree
- Git 2.5（2015）起可用，如 `git worktree add ../myrepo-hotfix some-branch`；共用同一個 object store；Git 不讓同一條分支同時在兩個 worktree checkout。
- 適合：review 同事的 PR、cherry-pick 到 release、跑長時間建置、bisect。
- **風險**：很容易同時開四五條分支，每條都越放越舊，網站稱為「long-lived feature branches, just spread sideways」。【規則】每個 worktree 的分支一樣受兩天規則約束；各自合回，不要把一條進行中的分支合進另一條；合完執行 `git worktree remove`；用 `git worktree list` 找出被遺忘的。
- 多個 worktree 會共用 port、資料庫、Docker 名稱、建置快取；每份 app 應能只靠設定不同就並排執行（shared nothing）。

## 4. Continuous Integration（`/continuous-integration/`）

- 開場引言：「individuals practice Trunk-Based Development, and teams practice CI」（Steve Smith）。
- 原意：單一整合點，每天驗證一次以上；開發者自己維持品質，伺服器負責驗證。歷史：Kent Beck／XP、C3 專案（1996）、Martin Fowler 的 CI 文章（2000，2006 改寫）、CruiseControl（2001）。
- 開發者在 check-in 前跑的建置腳本，就是 CI 跑的那一份；分成有關卡的步驟：compile、test-compile、unit、service、functional tests。建置通過且與 HEAD 同步後才 commit 並 push。
- 【規則／數字】「Every development team bigger than three people needs a CI daemon」。
- 建置要快，從編譯到 functional test、打包都是。
- **Radiator**：綠／紅狀態顯示，同地辦公時放在電視上，並在通知信中附連結。
- 從 commit 到發現「這個 commit 弄壞建置」的時間很重要，因為之後累積的 commit 越多，修復成本越高。
- **逐 commit 還是批次建置**：小團隊、commit 少時可以批次；大團隊應讓 CI 對**每個 commit** 分開建置，單執行緒的 CI 會落後。
- **「Tests are never green incorrectly」**：常見的是好程式碼卻測試失敗；常常無故變紅的建置會讓人學會忽略它。非功能測試可移到 pipeline 後段。
- **Pre-commit 還是 post-commit**：commit 後才發現壞掉不理想；commit 前的 review 加 CI 是「best」。review 和 CI 可並行，或等 CI 投票後再 review。push 後 CI 仍要跑，壞了的常見反應是自動 revert。
- **最高標準**：吞吐量最高的團隊在 commit 進 trunk 之前就防止破壞。未解問題是如何防止短命分支變長；網站希望分支有「倒數計時」。
- 網站用「Trunk-Based Development」指「commit 到一條強制唯一的共享分支」這個做法；CI daemon 則被廣泛用於各種分支模型（「semantic diffusion」）。

## 5. 快速、綠燈的建置（`/fast-green-builds/`）

- TBD 依賴「fast and always green」的建置，在工作站和 CI 都是。相關領域稱為 Developer Productivity Engineering（DPE）。
- 【數字】「a build of a couple of minutes keeps a high pace」；「A build of 30 minutes or more slows a developer to a few commits a day at best」。建置時間也決定誰贏得 push 競賽；慢建置會把人推向其他分支模型。
- **本機與遠端**：同一套建置跑兩處。本機在 push 前當關卡；遠端（CI 或 merge queue）抓時機不對、環境差異、semantic clash。兩者不能互相取代。
- **租用的 push 前算力**：雲端或閒置機器跑同一份建置腳本，用 `--remote`、`--matrix` 之類的開關（Bazel `--config=remote`、Develocity Test Distribution、Codespaces、`act` 等）。
- 【規則】**push-and-poll 陷阱**：不要反覆 push 去看 CI 結果，等於把共用 CI 當個人建置機；coding agents 更容易掉進去。只能在 push 後跑的檢查，應放在 PR 或 merge queue job。
- **分層測試**：先 compile 和純 unit test；盡量少 integration test（thread、socket、檔案 I/O）；component test、service test 是其子類。push 前跑 smoke 層，CI 跑完整，長的層排程跑；非功能測試放後段。
- **Mock 與 service virtualization**：共用資料庫或其他團隊服務會讓建置又慢又脆弱，應 mock 掉以便離線建置（shared nothing）。網站列出 Mountebank、WireMock、Mockoon、Hoverfly、Prism、Microcks、Mock Service Worker。
- **Test Impact Analysis（TIA）**：
  1. 在 CI 跑完整測試並收集 coverage，記錄每個測試碰到哪些檔案。
  2. 存成對照表。
  3. 針對一個改動，查出碰到這些檔案的測試，push 前只跑這些。
  4. CI 仍跑完整測試。
  - 成本：建表較慢、表會過期（每晚或每 N 個 commit 重建）、要存且對應 commit、coverage 可能有雜訊。過期的表會漏掉新測試，由 CI 補抓。
  - 適合功能多而薄的商業應用；對程式語言實作這類「幾乎所有測試都經過同一核心」的專案幫助不大。
  - 不用表、直接從 diff 猜，會漏掉 reflection、DI 設定、config、序列化格式、跨行程耦合。
- **Directed graph build 與遠端快取**：Bazel、Buck、Nx 知道依賴圖、跳過不受影響的步驟、機器間共用產出；網站認為這比 TIA 好。
- **平行與分片**：controller／agent 架構、彈性雲端、測試分片。
- 【規則】flaky test 要快速修好或隔離。
- **Agent 寫的測試**：agent 可能先寫實作、跳過或偽造紅燈步驟、拿輸出比對自己。客觀檢查包括 mutation testing，以及確認每個新測試在前一個 commit 上確實會失敗。
- **進 trunk 前驗證**：逐 commit CI 搭配 speculative merge（Travis CI 2012）；merge queue（Google、Uber SubmitQueue）；自動 revert 當最後防線。

## 6. Continuous Code Review（`/continuous-review/`）

- 團隊承諾快速處理同事要進 trunk 的 commit。開發者在開始新工作前先 review，因為多工有成本；review 不能堆積。pair programming 可以算 review；有些公司要求多人 review。
- PR 是「one or more commits towards a goal described in an accompanying piece of text」。
- 【數字】「A few minutes for the review is best, and tens of minutes acceptable」；超過「a hour or two」就傷害週期時間。開源專案的外部 PR 可能很慢或不被合併，「hardly continuous」。
- 有人會在 review 前把 commit squash／rebase 成一個；網站說各團隊對此政策不同，不做統一規定。
- 【規則】**共同所有權**：不能以「只有我能改這個 package」為由拒絕；拒絕必須基於「objective and published reasons」。
- **AI-led review**：
  - 「If a team accepts code written by AI at the speed AI writes it, then AI has to lead the review of that code.」人類不能再當每個改動的第一個 reviewer，否則 review 會變成瓶頸，團隊會想加大 WIP。
  - reviewing agent 要「independent of the agent that wrote the change」：獨立 session、自己的指示、可能用不同模型。它讀每個改動；CI 對每個改動跑非 AI 的客觀檢查（lint、靜態分析、測試、coverage）。
  - 人類在上層：審意圖與決策而非每一行、抽查、在 agent 要求時仲裁、改進 reviewing agent 的指示與檢查。Kief Morris 的「on the loop」：改進產生（和 review）成果的機制，而不是逐一修正成果。
  - 【數字】AI-led review「should take minutes or less」；人類那層也不能堆積。
  - 【規則】「a co-author reviewing their own work is not a review」，一起寫出改動的 agent 是共同作者。
- 2008 年以前企業 review 多是批次、群體式的，網站描述為不受歡迎。

## 7. 觀察到的好習慣（`/observed-habits/`）

- **No code freeze**：接近 release 時節奏不變；只有少數人處理 release 相關的修正。「Every day is the same」。
- **Quick reviews**：改動一進來就 review；pair 或 AI-led review（幾分鐘）。
- **Chasing HEAD**：「Many times a day in fact」從 trunk 同步。
- **Running the build locally**：【規則】每次 commit／push 前跑建置，避免「It worked on my machine」；建置在本機與 CI 都要快且綠。
- **Facilitating commits**：把大範圍改名（例如目錄改名）拆成獨立、較早的 commit，讓隊友容易接收。Git、Mercurial 追蹤內容不追蹤路徑，所以較不需要。
- **Powering through broken builds**：trunk 偶爾會壞；好的 CI 會自動 roll back。想維持綠燈的開發者同步到 last known good commit，直到 trunk 修好（有公司把這個 hash 放在網路磁碟）。批次 CI 或建置慢時，build cop 可能 bisect 並短暫鎖 trunk；網站說逐 commit CI「is best」。
- **Shared nothing**：在工作站跑應用的「microcosm」，把依賴的層 mock 掉；需要紀律，並放棄與正式環境在非功能面上的一致。
- **Common code ownership**：任何人都可以改任何部分，前提是有標準和快速 review。
- **Always release ready**：【規則】trunk 要能在短時間內上線（網站舉例「one hour」），需要自動化測試套件。
- **Thin vertical slices**：story 要能由一人或一對 pair「in a short period of time, and in a small number of commits」完成，且切過整個技術堆疊。
