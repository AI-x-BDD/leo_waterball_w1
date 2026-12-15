## 簡短結論

**不建議開一條 `feature/jpa-migration` 分支兩週後再合回 main。** 有更好的做法：**Branch by Abstraction（BbA）**。所有改動每天直接進 main，新舊 ORM 在同一份程式碼裡並存，用開關切換。每一個 commit 都不能弄壞建置，main 也隨時都能上線。

巧的是，trunkbaseddevelopment.com 在 BbA 那頁舉的軟體例子幾乎跟你們一樣：ThoughtWorks 的 Go CI 從 **iBatis（MyBatis 的前身）換成 Hibernate**，用的就是這個方法。（來源：`/branch-by-abstraction/`）

以下標「網站規定」的是 https://trunkbaseddevelopment.com 明確寫出的規則，標「一般實務」的是我依 Spring 生態補充的建議，網站本身沒有寫。

---

## 為什麼長期分支不好

1. **兩週已經超過「短命分支」的上限。** 網站規定短命分支只能活「a day or two」，合併後就刪掉，作為「proof of convergence」。（來源：`/short-lived-feature-branches/`）兩週的分支就是長期分支。
2. **換 ORM 會動到所有資料存取層。** 這兩週裡同事還會繼續在 main 改 Mapper、加查詢、改 schema。分支每多活一天，跟 main 的「距離」就越大，最後的合併就是 merge hell。整個 TBD 就是為了避免這件事。（來源：`/`、`/5-min-overview/`）
3. **中途很難暫停或取消。** 如果中途有緊急需求要先做，長期分支放著會越來越難救回來，網站說它恢復的成本可能是指數增長。BbA 則因為建置一直在保護還沒完成的新實作，暫停和恢復都很便宜。（來源：`/branch-by-abstraction/`）
4. **「兩週」通常會變成四週。** 這是一般經驗，不是網站的說法。分支越久就越難合，越難合就越晚合。

---

## 建議做法：Branch by Abstraction 的步驟

網站對 BbA 有兩條規則（網站規定）：
- 依賴這段程式碼的開發者**不能被拖慢**。
- 「No commit pushed to the shared repository should jeopardize the ability to go live.」

（來源：`/branch-by-abstraction/`）

### 步驟 1：在資料存取層周圍加一層抽象，commit 進 main

- 每個 aggregate 或資料表定義一個 Repository 介面，例如 `OrderRepository`，讓 Service 只依賴這個介面，不直接依賴 MyBatis 的 `OrderMapper`。
- 先寫 `MyBatisOrderRepository implements OrderRepository`，內部委派給原本的 Mapper。
- 這一步可以拆成很多小 commit，一次改幾個 Service 就好，但**每個 commit 都不能弄壞建置**。（來源：`/branch-by-abstraction/`）
- 如果你們的 MyBatis Mapper 本來就是介面、而且 Service 只依賴介面，這一步會比較輕鬆（一般實務）。

### 步驟 2：寫 JPA 實作，以「關閉」狀態 commit 進 main

- 加入 `spring-boot-starter-data-jpa`，寫 `@Entity` 和 `JpaOrderRepository implements OrderRepository`（內部可以用 Spring Data 的 `JpaRepository`）。
- 新實作預設關閉，production 仍然走 MyBatis。一樣分很多小 commit，每天都 push。
- 一般實務：
  - 新舊兩套共用同一個 `DataSource`。
  - 設定 `spring.jpa.hibernate.ddl-auto=validate` 或 `none`，不要讓 Hibernate 自動改 schema。
  - 交易管理器改用 `JpaTransactionManager`。它也能管理同一個 DataSource 上的 JDBC/MyBatis 操作，所以兩套可以在同一個 `@Transactional` 裡共存。上線前請針對你們的設定實測過。

### 步驟 3：切換開關的方式

- **在程式最早啟動的地方決定用哪個實作**，例如 Spring 設定類別加上 `@ConditionalOnProperty("persistence.order=jpa")`，或用 DI 設定。不要在業務程式碼裡到處寫 `if (useJpa)`。網站規定：「If you at all can, you want to avoid if/else conditions in the code where a path choice would be made.」（來源：`/feature-flags/`）
- **開關可以以 Repository 為單位**，一次換一個，就像網站的比喻：用千斤頂一次換一個輪子，「The car must be drivable after every change」。（來源：`/branch-by-abstraction/`）
- **CI 要把兩種組合都跑一遍。** 網站規定：「It is important to have CI guard your reasonable expected permutations of flags.」做法是 unit test 之後，對 MyBatis 和 JPA 兩種設定各跑一次整合測試。（來源：`/feature-flags/`）一般實務：整合測試最好接真的資料庫（例如 Testcontainers），才抓得到 N+1、lazy loading、SQL 方言差異這類只在 JPA 才會出現的問題。

### 步驟 4：對團隊打開開關

- 一個 Repository 的 JPA 實作在 CI 上兩種組合都綠燈後，用一個「tiny commit」把預設值切到 JPA，然後 push。（來源：`/branch-by-abstraction/`）
- 一般實務：先在 staging 或少量流量上跑一陣子，有問題時切回 MyBatis 只要改設定，不用 revert 一大坨程式碼。

### 步驟 5：刪掉舊實作

全部 Repository 都切到 JPA 並穩定之後，刪掉 MyBatis 實作、Mapper XML 和 MyBatis 依賴。（來源：`/branch-by-abstraction/`）

### 步驟 6：刪掉抽象和開關，或保留抽象

刪掉開關設定。Repository 介面如果對 unit test 有用（多一個可以 mock 的接縫），網站說可以保留。（來源：`/branch-by-abstraction/`）

---

## 這樣做的好處

- 這兩週內 **main 每天都能上線**，其他人的功能開發不受影響。
- **沒有最後的大合併**，因為根本沒有長期分支。
- 可以暫停、改變順序，甚至取消。網站說取消 BbA 只比刪掉一條真分支「only incrementally more expensive」。（來源：`/branch-by-abstraction/`）
- 可以一個 Repository 一個 Repository 上線，風險分散，出問題也容易定位。

## 如果團隊習慣用 PR

可以照樣用 PR，只要每條分支都是**短命的**：一條分支只做上面某一步的一小塊，一兩天內 review 完、合回 main，然後刪掉。注意網站規定：「Pull requests left waiting for days are long-lived feature branches by another name.」所以 review 也要快。（來源：`/short-lived-feature-branches/`、`/alternative-branching-models/`）

## 要留意的地方

- **開關會變成技術債。** 網站提醒 flag 常常被遺忘、留得比預期久。建議在 README 寫下「review for delete」日期，切換完成後一個月內刪掉 MyBatis 實作和開關。（來源：`/feature-flags/`）
- **同一張表不要讓兩邊同時寫，又各自快取。** 這是一般實務：同一個 Repository 在同一個環境裡只開一種實作，並留意 Hibernate 一級快取跟 MyBatis 直接寫入之間的資料一致性。

## 還想確認的事

這兩件事會影響步驟 1 的工作量和開關的粒度，但不會改變結論：

- 目前 Service 是直接注入 MyBatis Mapper，還是已經有一層 Repository／DAO？
- 這兩週會有多少人同時改到資料存取層的程式碼？
