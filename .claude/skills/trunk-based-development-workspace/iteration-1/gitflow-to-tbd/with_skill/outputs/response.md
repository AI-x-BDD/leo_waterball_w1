先講結論：你們最該先處理的不是分支怎麼改名，而是兩件事。第一，feature branch 要從「開一到兩週」縮到「一兩天」。第二，25 分鐘的 CI 要變快。這兩件做到了，拿掉 `develop`、改 release 流程反而是最簡單的部分。沒做到就硬拔掉 `develop`，團隊很快會回到長期分支，只是換了名字而已。

以下依 trunkbaseddevelopment.com（以下稱「網站」）的內容規劃，路徑前面接 `https://trunkbaseddevelopment.com`。

---

## 1. 為什麼不能只是「把 develop 改名成 main」

- 網站明講「Git Flow is incompatible with Trunk-Based Development」。GitFlow 讓多組人同時在多條分支上開發，這會妨礙連續開發，也用不到 feature flag 和 branch by abstraction 提供的避險。（`/alternative-branching-models/`）
- 網站也提醒，有一條叫 trunk 的分支不代表就是 TBD。分支有多人共用、或幾天後還沒刪，就不算 TBD。（`/youre-doing-it-wrong/`）
- 網站規定短命分支「should only last a couple of days」，超過兩天就有變成長期分支的風險，而且**等 review 的時間也算在分支壽命裡**。（`/short-lived-feature-branches/`）

你們現在 feature branch 活一到兩週，所以真正要改的是**工作切分和整合頻率**，分支結構只是結果。

## 2. 選哪一種 TBD 風格

網站列了三種風格（`/styles/`），20 人的團隊適合 **短命 feature branch（PR 進 trunk）**：

- 網站給的參考值是，沒有 AI agent 的團隊「it is now up to 15 people. With 16 or more, the team is more productive with short-lived feature branches.」（`/short-lived-feature-branches/`）。20 人剛好落在這一邊。網站自己也承認這條界線有爭議，請把它當參考值，不是硬門檻。
- 你們本來就習慣 PR，改成短命分支的學習成本最低。
- 如果公司治理要求每個改動都要有指名的人類審核人（職責分離），無論團隊多大都得保留 PR。（`/styles/`）

## 3. 建議的轉換順序

網站描述的是目標狀態，**沒有提供一份「從 GitFlow 轉換」的分階段計畫**。下面的階段劃分是我依網站的規則整理出來的一般實務做法，每一步依據的規則都附上來源。

### 階段 0：先補前提（大約 2～4 週，可以和現行 GitFlow 並行）

1. **讓建置變快，並且能在本機跑。** 這是最關鍵的前提。
   - 網站說「a build of a couple of minutes keeps a high pace」，又說「A build of 30 minutes or more slows a developer to a few commits a day at best」。你們的 25 分鐘已經很接近這條線。（`/fast-green-builds/`）
   - 網站規定 push 前要在本機跑**和 CI 同一套**的建置，而且「do not at all use build automation as a crutch」。（`/styles/`、`/committing-straight-to-the-trunk/`）
   - 實際做法：
     - 把測試分層。compile 加純 unit test 當 push 前的快速關卡，完整套件放 CI，特別長的測試層排程跑。
     - 把會碰共用資料庫或其他團隊服務的測試 mock 掉。
     - 用 test impact analysis，或 Bazel、Nx 這類懂依賴圖的建置工具，再加上測試分片平行跑。
     - flaky test 一律修好或隔離。（`/fast-green-builds/`）
   - 目標是 push 前的那一層在幾分鐘內跑完。完整 CI 能壓到 10 分鐘左右會很理想，但這個 10 分鐘是一般實務的目標，網站沒有給這個數字。
2. **確認 CI daemon 會對每個 PR 和每個 trunk commit 個別建置。** 網站說超過 3 人的團隊一定要有 CI daemon；大團隊應該逐 commit 建置，不要批次建置。（`/continuous-integration/`）
3. **準備 feature flag 機制。** 要在程式啟動的最早點、或在 DI 設定裡選擇實作，盡量不要到處寫 if/else。CI 要涵蓋合理的 flag 組合。（`/feature-flags/`）
4. **團隊學會 branch by abstraction。** 原本會開兩週分支的大改動，以後都改用這個方法。（`/branch-by-abstraction/`）

### 階段 1：在 GitFlow 底下先把分支縮短（約 2～4 週）

這階段先不動分支結構，只改習慣，所以風險最低。

1. **把 story 切小。** 網站規定「Trunk-Based Development needs you to have small stories/tasks」，理想狀況是幾個小時就能送 review；超過「a couple of days」的 story 就會帶來開分支的壓力。（`/deciding-factors/`）
   - 一個 story 不必只對應一個 PR，可以拆成「重構 PR → 功能 PR → 重構 PR」。（`/short-lived-feature-branches/`）
2. **還沒完成的功能也要合進去，用 flag 關著**，不要留在分支上等它做完。
3. **訂 review 時效。** 網站說 review「A few minutes … is best, and tens of minutes acceptable」，超過一兩個小時就會傷害週期時間。開發者在開始新工作前，應該先清掉手上的 review。（`/continuous-review/`）
4. **一條分支只給一個人，或一對 pair。** 不要合進別人的分支，也不要讓多人共用一條 feature branch。（`/short-lived-feature-branches/`）
5. **追蹤分支壽命。** 每週看一次「從開分支到合併的時間」分布，目標是中位數低於一天、沒有超過兩天的分支。這是一般實務的追蹤方法，網站沒有規定指標。

### 階段 2：把 `develop` 收掉，只留一條 trunk

1. 選一個 release 剛結束的時間點，讓 `main` 和 `develop` 內容一致，之後所有 PR 都改成指向 `main`，再刪掉 `develop`。哪一條保留、怎麼改名都屬於一般實務，網站沒有規定。
2. 設定 branch protection：`main` 只能經由 CI 綠燈的 PR 進來。可以考慮用 merge queue，避免 20 人一起搶著 push。（`/deciding-factors/`）
3. trunk 壞了就立刻 revert，不要在壞掉的 trunk 上繼續疊 commit。（`/committing-straight-to-the-trunk/`、`/observed-habits/`）

### 階段 3：改 release 流程

每兩週 release 一次，網站建議用 **branch for release**（`/branch-for-release/`）：

1. **在 release 前幾天才從 trunk 切 release branch。** 切的時候不 freeze，trunk 繼續全速接收 commit。也可以從 HEAD 之前的某個 commit 切。
2. **release branch 上不做開發工作。**
3. **修 bug 一律照這個流程：**
   1. 在 trunk 重現。
   2. 用測試修好。
   3. 等 trunk CI 通過。
   4. **cherry-pick** 到 release branch。
   5. release branch 的 CI 也要跑過。

   方向只能是 trunk → release。（`/branch-for-release/`）
4. 發布時打 tag。不再需要這條 release branch 時就刪掉，**不要合回 trunk**。（`/branch-for-release/`）
5. 另一種選擇是從 trunk 打 tag 直接發布，等真的需要修 bug 時，再從 tag 補切分支。網站說分支可以事後補切（`/release-from-trunk/`）。如果你們的 release 之間很少需要 hotfix，這個做法更省事。

---

### 建議的風格
短命 feature branch（PR 進 trunk）。因為你們有約 20 位活躍 committer，超過網站說的 15～16 人界線，而且團隊已經習慣 PR。條件是 review 要被優先處理，分支一兩天內就合併並刪掉。

### 要做的事（依優先順序）
1. 把 25 分鐘的 CI 拆成「push 前幾分鐘內跑完的本機關卡」加上「CI 跑的完整套件」，並修好或隔離 flaky test。（來源：/fast-green-builds/、/styles/）
2. 建立 feature flag 機制，並讓 CI 涵蓋合理的 flag 組合。（來源：/feature-flags/）
3. 把 story 切成幾小時到一兩天能完成的大小，一個 story 可以分成多個 PR。（來源：/deciding-factors/、/short-lived-feature-branches/）
4. 訂 review 時效：幾分鐘到幾十分鐘，不超過一兩小時。（來源：/continuous-review/）
5. 大型重構和換框架改用 branch by abstraction。（來源：/branch-by-abstraction/）
6. 收掉 `develop`，所有 PR 都指向 `main`；trunk 壞了立刻 revert；需要時加 merge queue。（來源：/alternative-branching-models/、/deciding-factors/）
7. release 改成在 release 前幾天從 trunk 切分支，bug 一律先修 trunk 再 cherry-pick 過去。（來源：/branch-for-release/）
8. 版本號改從 tag、CI build number 或 `git describe` 取得。（來源：/youre-doing-it-wrong/）

### 要停掉的做法
- 開一到兩週的 feature branch，以及多人共用同一條 feature branch。（來源：/short-lived-feature-branches/）
- 長期存在的 `develop` 分支。（來源：/alternative-branching-models/）
- release 結束時把 release branch 合回 `develop` 或 `main`。除非曾在 release branch 上修過 bug，否則直接刪掉就好。（來源：/branch-for-release/、/youre-doing-it-wrong/）
- GitFlow 式的 `hotfix/*`：先在 hotfix 分支修好，再合回 main 和 develop。改成先在 trunk 修，再 cherry-pick 到 release branch。（來源：/branch-for-release/）
- release 前的 code freeze，以及 unmerge。（來源：/observed-habits/、/youre-doing-it-wrong/）
- 每次 release 後在 trunk 上 commit 版本號變更，例如 `x.y.0-SNAPSHOT` 改成下一版。（來源：/youre-doing-it-wrong/）
- 反覆 push 到 PR 只為了看 CI 會不會過，等於把共用 CI 當成個人建置機。（來源：/fast-green-builds/）

### 前提是否足夠
- CI daemon：有（你們有跑 25 分鐘的 CI）。還要確認它會對每個 PR 和每個 trunk commit 個別建置。
- 本機建置時間：不清楚，CI 是 25 分鐘。**太慢**，已經接近網站說「一天只剩幾個 commit」的 30 分鐘門檻，要先改善。
- story 大小：目前一到兩週，**太大**。這是轉換的主要阻礙，要先練習切 story。
- release 節奏：兩週一次，符合網站說的一到三週 iteration，可以用 branch for release。

### 還需要確認的事
- 公司治理是否要求每個改動都要有指名的人類審核人？如果要，PR 就得一直保留，而 review 時效會是最大的瓶頸。
- 本機能不能跑和 CI 同一套建置？現在要跑多久？
- production 上需要同時支援幾個版本？每兩週的 release 是部署一個服務，還是要交付給客戶自行升級？後者會影響 release branch 要保留多久，也會影響 branch by abstraction 適不適用。
- 團隊有沒有在用 AI coding agent？有的話，風格要改用同時寫入的數量和尖峰 commit 頻率來估算，而不是只看人數（`/short-lived-feature-branches/`），review 也要考慮由 AI 主導（`/continuous-review/`）。

---

如果主管需要一個說服用的案例，可以參考網站舉的 2012 年 HP LaserJet 韌體團隊。他們有 400 多位工程師，轉型前有 10 條以上的長期分支、一週建置一次、手動回歸測試要六週。轉型後每天建置 10～15 次，花在新功能上的時間從 5% 提高到 40%，網站稱之為「an 8x increase in productivity」。這是網站引用的單一案例，不代表每個團隊都能得到同樣的效果。
