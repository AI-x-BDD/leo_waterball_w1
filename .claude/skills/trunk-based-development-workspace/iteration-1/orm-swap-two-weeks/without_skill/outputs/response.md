## 簡短結論

不太建議開一條 `feature/jpa-migration` 分支，獨立改兩週再一次合回 main。比較好的做法是 **Branch by Abstraction（用抽象層取代分支）**：所有改動都以小 PR 持續合進 main，MyBatis 和 JPA 在 main 上並存一段時間，用設定或 feature flag 決定哪條路徑在跑，最後再把 MyBatis 刪掉。

---

## 為什麼長命分支在這裡特別危險

1. **持久層牽動整個後端。** 換 ORM 會動到幾乎所有 service 和 repository。這兩週裡，其他人只要在 main 上新增或修改 mapper、SQL 或 entity 相關程式，你的分支就會跟 main 越差越遠。
2. **衝突會在最後一次爆發。** 兩週的差異到了合併那天才一次解決，這就是常說的「merge hell」。而且衝突往往不是文字層面的，是語意層面的：例如別人在 main 上替 MyBatis XML 加了一個查詢條件，你的 JPA 版本根本不會知道。
3. **big-bang 上線風險高。** 合回去的那一刻，所有資料存取一起換掉。如果出問題（N+1、lazy loading 例外、flush 時機不同、交易邊界改變），很難定位是哪一塊壞了，也很難只 rollback 一部分。
4. **兩週通常不只兩週。** ORM 遷移很容易低估，分支一拖再拖，上面這些成本也跟著放大。
5. **CI 和 code review 的效益變低。** 一個幾千行的 PR，reviewer 不可能真的看懂。

---

## 建議做法：Branch by Abstraction

### 步驟 1：先建立抽象層（還沒動到 JPA）
- 為每個 aggregate 或資料表定義 repository 介面，例如 `OrderRepository`，介面裡用的是 domain 物件。
- 先寫一個 `MyBatisOrderRepository` 實作，內部包住現有的 mapper。
- 讓 service 改成依賴介面，不再直接注入 mapper。
- 這一步是純重構，行為不變，可以拆成好幾個小 PR，每天合進 main。

### 步驟 2：把 JPA 基礎設施加進來，跟 MyBatis 並存
- 加入 `spring-boot-starter-data-jpa`，和 MyBatis 共用同一個 `DataSource`。
- 設定 `spring.jpa.hibernate.ddl-auto=validate`（或 `none`），**不要讓 Hibernate 改 schema**。schema 變更繼續交給 Flyway / Liquibase。
- 交易管理器使用 `JpaTransactionManager`。它會把 JDBC connection 綁到同一個交易上，而 MyBatis-Spring 是透過 `DataSourceUtils` 取得 connection，所以兩者可以在同一個 `@Transactional` 裡共用交易。
- 建議設 `spring.jpa.open-in-view=false`，早點把 lazy loading 的問題暴露出來。

### 步驟 3：一次搬一個 aggregate
- 寫 `JpaOrderRepository`（Entity + Spring Data 介面），實作同一個 `OrderRepository`。
- 用設定或 feature flag 切換實作，例如 `@ConditionalOnProperty(name = "persistence.order", havingValue = "jpa")`，或用一個 router bean 在執行期依 flag 選擇。
- 預設仍然是 MyBatis，合進 main 完全不影響現有行為。
- 先從讀多寫少、關聯簡單的模組開始，複雜查詢和報表放最後（有些可能根本不值得搬，留在原生 SQL 或 `JdbcTemplate` 也是合理的選擇）。

### 步驟 4：驗證，然後逐步切換
- **合約測試**：對 repository 介面寫一份共用的整合測試（建議用 Testcontainers 跑真實資料庫），同時對 MyBatis 和 JPA 兩個實作執行，確保行為一致。
- 讀取路徑可以考慮做 **parallel run**：兩邊都查，比對結果，不一致時記 log，但回傳仍以 MyBatis 為準。
- 先在測試或 staging 環境打開 flag，再到 production（可以逐步放量）。出事時把 flag 關掉就能回退，不需要 revert 程式碼。

### 步驟 5：收尾
- 某個 aggregate 在 production 穩定跑一段時間後，刪掉它的 MyBatis 實作、mapper XML 和 flag。
- 全部搬完後移除 MyBatis 依賴。**記得把清理排進計畫**，不然 flag 和舊程式碼會一直留著。

---

## 並存期間要注意的坑

- **同一個交易裡混用兩者**：Hibernate 的 persistence context 會延遲寫入。如果你在同一個交易裡先用 JPA 存資料，再用 MyBatis 查，可能查不到剛寫的資料，必要時要手動 `flush()`。最好以 aggregate 為單位搬遷，避免同一個流程裡混用。
- **快取不一致**：Hibernate 的一級快取（如果有開二級快取也一樣）不會知道 MyBatis 改了什麼資料，反過來 MyBatis 的快取也不知道 JPA 的改動。並存期間建議不要開 Hibernate 二級快取。
- **效能差異**：注意 N+1 查詢、`EAGER` fetch、批次寫入（`hibernate.jdbc.batch_size`）。切換前後都要觀察 SQL log 和 APM 數據。
- **ID 生成策略與樂觀鎖**：要跟現有 schema 和 MyBatis 的行為一致，例如自增 ID 還是 sequence，以及 version 欄位怎麼處理。

---

## 分支怎麼開

仍然可以開分支，但要是**短命分支**：每條只做一小步（例如「抽出 OrderRepository 介面」、「新增 JpaOrderRepository（flag 預設關）」），1～2 天內 review 完就合回 main。main 隨時保持可建置、可部署。

---

## 什麼情況下長命分支「勉強可以」

如果團隊只有你一個人在動後端、這兩週 main 幾乎不會有持久層的改動，而且有一套足夠完整的整合測試，那長命分支的代價會小一些。不過就算是這樣，也建議**每天把 main rebase 或 merge 進你的分支**，並且保留切回 MyBatis 的能力。整體來說，Branch by Abstraction 的額外成本只有「多寫一層介面和一個 flag」，換到的是隨時可合併、可上線、可回退，對這種規模的遷移很划算。

---

## 給同事的一句話版本

> 與其開一條兩週的分支最後一次合併，不如先抽出 repository 介面，讓 MyBatis 和 JPA 在 main 上並存，用 flag 一個模組一個模組切過去。每天都在合併，每一步都可以回退，也不會在最後一天才處理兩週份的衝突。
