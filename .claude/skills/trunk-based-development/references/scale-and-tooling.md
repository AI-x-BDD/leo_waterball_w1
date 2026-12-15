# 規模與工具：VCS 功能、VCS 選擇、monorepo、可伸縮 checkout

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定。平台狀態以網站讀取日（2026-12-15）為準，引用前請回原頁核對。

## VCS 需要的功能（`/vcs-features/`）

- 【規則】TBD 可以在「any Version Control System (VCS) that does atomic commits (spoiler: all do that came after CVS)」上進行。各工具的差別在生產力與治理。

### 生產力
- **Pull／update／sync 速度**：Git、Mercurial 從單一 clone 拉，伺服器端準備好了所以快；SVN、CVS 逐檔交握；Perforce 把版本狀態放在 RAM，同步快。
- **Commit／push 速度**：Git、Mercurial 本機 commit 快，但 push 前要先 pull；SVN、Perforce 送 delta，改動的行沒有衝突時不必先取得最新版本。
- **三方合併**：整合越小越頻繁，合併越多是「disjoint-region」，VCS 會自動解決；「true clash」是雙方改了同幾行。工具：P4Merge、KDiff3、Meld、Beyond Compare；IDE 內建的通常就夠。Semantic merge（Unity Version Control）更進一步。
- **Code review**：整合的 code review 是 VCS 的「killer feature」（Mondrian 2006、GitHub PR 2008、Gerrit、Phabricator、GitLab 等）。
- **CI 整合**：VCS 平台提供 CI hook。Facebook 的 SLA：CI 在 commit 進入「needs code review」佇列後十分鐘內完成。

### 治理
- **細粒度權限**：企業想要分支或目錄層級的權限。Git 原生無法限制建分支，但「you can prevent them from pushing them」到共用 repo。目錄層級權限可能與共同所有權衝突。
- **大小與規模**：大型 monorepo 和大量 binary 需要很大的儲存。Microsoft 的 GVFS（只支援 Windows，已進入維護模式）；Git 的 Scalar（Git 2.38，2022 起內建）。

## VCS 選擇（`/vcs-choices/`）

- 網站說 TBD 可以在 Git、Perforce、Subversion、TFS、Unity Version Control、Diversion、Lore 上做；Lore 的 code review 與 CI「have to come from elsewhere」。
- **Git／Mercurial**：慣例上 `main` 是長期最有價值的分支，remote 叫 `origin`。fork 策略：開發者維護 origin 的 fork，PR 經有優先處理的 review 後合進 `origin:main`。歷史上不擅長超過 1GB 的壓縮歷史；對策是 Git-LFS、`--shallow-since`、partial clone、sparse-checkout、Scalar。Mercurial 市占下降（Bitbucket 2020 年停止支援；Mozilla 2023 年宣布 Firefox 改用 Git）。
- **Perforce**：沒有內建 code review（GitSwarm、Swarm 另外安裝）；工作站檔案唯讀，由 IDE 外掛處理；Git Fusion、p4-git 提供 Git 工作方式。
- **Subversion**：沒有本機分支；code review 要第三方。可用 Git-svn，但初次 clone「can take many hours」。網站特別指出「the Subversion team themselves, do not do Trunk-Based Development」。
- **Unity Version Control（原 PlasticSCM）**：semantic merge；repo 數 TB 不罕見。
- **Diversion**、**Lore**：較新的工具；Lore 在 pre-1.0。
- **平台狀態變化**（網站列出）：Bitbucket Server 2024 年 2 月終止支援；AWS CodeCommit 2024 年 7 月不再接受新客戶；Google Cloud Source Repositories 2024 年 6 月不再接受新客戶；GitHub 2024 年 1 月移除 Subversion 支援；Phabricator 2021 年 6 月起不再維護（由 Phorge 延續）。

## Monorepo（`/monorepos/`）

- **定義**：「a specific Trunk-Based Development implementation where the organization… puts its source for all applications/services/libraries/frameworks into one trunk」，開發者可以 atomic 地跨模組 commit。「monorepo」是一個存在十多年、近年才有名字的做法。
- Google 最有名，而且「force teams to share code at source level」。其他例子：Facebook、Netflix、Uber、Microsoft。
- 【規則】「If you cannot overhaul the directory structure of your entire repository, you should not entertain a monorepo.」目錄結構要一致並全域強制。
- **不需要同步部署**：「Monorepos only say 'what' will be released, not 'when'.」
- **第三方依賴**：放進版本控制，檔名不帶版本號，例如 `third_party/java_testing/junit.jar`；所有人同步升級（lock-step）。SDK（Python、Java、C++）照一般方式安裝在工作站，不從 repo 取得。
- **內部依賴**：以原始碼放在同一棵樹，不用 binary；「HEAD **is** their effective version number」。
- **建置系統**：
  - Directed graph（Buck、Bazel、Blaze）：只建置開發者需要的部分，本機和 CI 都是。
  - Recursive（Maven、Ant）：深度優先走模組樹；Maven 無法動態計算模組，需要改寫 pom.xml。
  - 前者天生適合可伸縮 checkout，後者不一定。
- **Diamond dependency 問題**：兩個 app 需要同一依賴的不同版本；monorepo 讓大家都用 HEAD 或同一版本來避免。團隊抗拒同步升級、又有不相容的改動時會出問題。
- **規模成本**：Uber 的 Go monorepo clone 約 15 分鐘，需要 GitFarm（預熱的 checkout）和 SubmitQueue（merge queue）。
- **如果選擇多個 repo**：【規則】切分「should be **no more fine grained** than the applications and services which have separate deployment cadences.」微服務社群慣例是一個服務一個 repo，但 monorepo 也能放數百個微服務。

## 可伸縮的 monorepo checkout（`/expanding-contracting-monorepos/`）

- 何時需要：checkout 比工作站硬碟大；對 IDE 太大；本機建置太重。
- 做法：讓 VCS 在工作站上只維持「the **smallest possible subset**」，並且「trees of buildable things are **calculated or computed** not **explicitly declared**」。
- **Google 的 gcheckout**：以 app 或 library 名稱為參數改變 sparse checkout 對應。例：`MyTeamsApplication+TheirApplication` 會展開兩個 app 加上內部依賴；`MyTeamsApplication` 只有自己的 app 加上共用的 ORM；隨時重跑以擴大或縮小。
- **改共享程式碼**：改動會影響另一個團隊的 app 時，把 checkout 擴大到包含那個 app，讓建置同時驗證兩者。在 Google，開發者自己改共享程式碼（不排進擁有團隊的 backlog），常和第一次使用在同一個 commit；「The larger change is all accepted or rejected (to be remediated) atomically.」（這是 Google 的做法描述，不是通用規則）
- **各 VCS 的對應**：
  - Git：sparse checkout；網站說若願意每年做一兩次「split history」，Git 今天就能做到可伸縮 monorepo。
  - Perforce：client spec（Google 2012 年前用腳本管理）。
  - Unity Version Control：`cloaked.conf`。
  - Subversion：sparse checkout 或 viewspec 腳本；網站說它「less atomic or centrally configured than the others」。
