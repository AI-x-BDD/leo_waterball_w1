# 大型改動的技巧：feature flags、branch by abstraction、strangulation、連續 release

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定。

這些技巧的共同目的：**不開長期分支**，同時讓每個 commit 都不弄壞建置、trunk 隨時能上線。網站首頁說團隊應學會 branch by abstraction，並在日常開發中使用 feature flags。`/`

## 選哪一個

| 情況 | 用 |
|---|---|
| 新功能還沒做完，但程式碼要先進 trunk；或要 A/B test、beta | Feature flag |
| 在同一個行程、相容語言內替換一大塊實作（例如換 ORM） | Branch by Abstraction |
| 新舊系統語言不相容、不在同一個行程（例如 Perl 網站換成 Elixir） | Application strangulation |
| 要同時開發好幾個 release | 盡量不要；改成連續開發，並用 flag ＋ BbA 當避險 |

---

## Feature flags（`/feature-flags/`）

- 網站用「Feature Flags」，因為比 Fowler 的「Feature Toggles」更通用。flag 不只用於 A/B 或新舊切換，也可以是加法的。
- **粒度**：可以大（整個 UI 元件），也可以小（例如 `--temp=F|C|K`）。
- **實作**：
  - 建一個抽象（例如 `PurchasingCompleting` 介面），在**程式控制的最早啟動點**依 flag 選擇實作，例如 `if args.contains("--withOneClickPurchase") { purchasingCompleting = new OneClickPurchasing(); }`，或用 DI 設定。
  - 【規則】「If you at all can, you want to avoid if/else conditions in the code where a path choice would be made.」
- **CI**：
  - 【規則】「It is important to have CI guard your reasonable expected permutations of flags.」
  - 在 unit test **之後**，為每個有意義的 flag 組合分出一條建置；粗略的做法是整條 pipeline 對每種組合平行跑一次，於是每個 trunk commit「kicks off more than one build」，最好用彈性基礎設施。
- **執行期切換**：不重啟就能切換（網站的例子是客服依 runbook 切換航空公司的合作租車訂單）。【規則】「A restart of the application or service should not set that flag choice back to default.」叢集內可用 Consul、Etcd 保持一致。
- **Build flag**：影響建置；沒有正確的 build flag，執行期就不具備那個能力。
- **A/B test 與 beta**：把關著的程式碼推上 production，再對部分使用者打開。
- **技術債（陷阱）**：
  - flag 會累積並被遺忘，因為「the application works just fine with the toggle left in place」。Brad Appleton：flag「end up NOT being short-lived as intended」。
  - 建議：說服業務方允許在 release 後約一個月清掉 flag；在 README 記下「review for delete」日期。網站承認這很難說服業務方。
  - 在 flag 清掉之前，唯一的保障是 unit test 有覆蓋到在 production 實際上被關掉的程式碼。
- 歷史：Zeller & Snelting（1996）、Zeller 論文（1997）；「#ifdef considered harmful」（Spencer & Collyer, 1992）作為警示。

## Branch by Abstraction（`/branch-by-abstraction/`）

用在「longer to complete」的改動，例如預估五天，網站把它重新描述為「time-consuming, complex, destabilizing/disruptive」，這類改動會讓人想開分支。

### 兩條規則【規則】
1. 依賴這段程式碼的開發者不能被拖慢。
2. 「No commit pushed to the shared repository should jeopardize the ability to go live.」

### 理想步驟
1. 在要被替換的程式碼周圍加一層抽象，commit。可以分多個 commit，「None of those are allowed to break the build」。
2. 為新程式碼寫第二個實作，以「關閉」狀態 commit。可以分多個 commit；可以微調抽象，但不能弄壞建置。
3. 對團隊把開關切到「開」，commit 並 push。
4. 刪掉舊實作。
5. 刪掉抽象。

有複雜重構能力的 IDE 能讓每一步的建置成為「uneventful validation」。

### 範例
- **比喻**：汽車用千斤頂一次換一個輪子；規則是技師可以平行作業，「The car must be drivable after every change」。步驟：每個輪子包一層容器 → 加新輪子和開關 → 四個輪子都做 → 拆舊輪子 → 拆容器。
- **軟體**：ThoughtWorks Go CI 從 iBatis 換成 Hibernate：加抽象並讓所有依賴的類別改用它 → 寫 Hibernate 實作 → 用一個「tiny commit」對所有隊友打開 Hibernate → 刪 iBatis，再刪抽象和開關。如果 unit test 受益於多一個可 mock 的接縫，可以保留抽象。

### 附帶好處
- 暫停與恢復很便宜，因為建置一直在保護未完成的第二實作；真正的長期分支恢復成本可能是指數增長。
- 取消專案也便宜：刪掉抽象分支只比刪掉一條真分支「only incrementally more expensive」。

### 不適用
- 需要長期支援舊 API 與舊 release、由客戶自行決定升級時機的情況。網站提到 KDE 5.0 的規劃，並標註「TODO: circle back」（內容未完成）。

### 歷史
Stacy Curl 在 2007 年命名。專屬網站 branchbyabstraction.com 建於 2018 年。

## Application strangulation（`/strangulation/`）

用在「very large disruptive change」，而且新舊**語言不相容、不在同一個行程**（BbA 則處理同語言或相容語言，如 Java→Java、Java→Scala）。名字來自 Martin Fowler 的絞殺榕比喻。部分完成時 app 仍可上線。

### 步驟（網站未編號，依內容整理）
1. 新實作與舊系統並存。
2. 在前端路由層（例如 Apache 依 URL）有條件地把請求導到新系統，從一個里程碑開始（網站的例子是「Loyalty Account View/Edit」）。
3. 新舊系統要對 URL 和 cookie 達成一致，且「deployment in lockstep」。
4. 一個里程碑一個里程碑地擴大。
5. 反轉委派：新系統放到前面，把剩下的流量轉給舊系統。
6. 刪掉最後的舊程式碼和委派。

## 連續開發 vs. 同時開發多個 release（`/concurrent-development-of-consecutive-releases/`）

- **問題**：公司要定期大版本，每個功能需要多個團隊，業務日期很早就定死。同時開發多個 release 很脆弱：低估或依賴延誤會連鎖影響後面所有 release（網站引用《Mythical Man-Month》和《Death March》）。
- **重新排序 release** 對業務有幫助但要重新規劃，也影響行銷和教育訓練；在某些分支模型下還要選擇性地 unmerge 或註解掉程式碼，成本高。
- **TBD 的避險**：feature flag 和抽象讓 release 可以重新排序，幾乎不影響吞吐量。網站稱 TBD、feature flags、BbA 為「a hedging strategy」。
- **案例**：2012 年某航空公司專案，合作方趕不上日期。團隊開了一條把 flag 切換過的新 CI pipeline，修了幾個失敗，確認 release 可以用任何順序發。
- **網站的主張**：「Consecutive development of consecutive releases is by far superior!」大部分開發者在前一個 release 上 production 之後才接新 release 的工作；只有 PM、BA、tech lead 提前看一兩週。
