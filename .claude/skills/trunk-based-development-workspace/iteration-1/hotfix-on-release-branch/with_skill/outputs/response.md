## 短答

先止血、把修正部署出去，這個判斷沒錯，客戶的錢比流程重要。但有兩件事不 OK：

1. **修的方向反了。** 依 Trunk-Based Development（trunkbaseddevelopment.com，以下稱「網站」）的規定，production bug 要**先在 trunk（main）重現並修好，再 cherry-pick 到 release branch**。網站原文：「Bugs should be reproduced and fixed on the trunk, and then cherry-picked to the release branch.」也明講「You should not fix bugs on the release branch in the expectation of cherry-picking them back to the trunk.」（來源：`/branch-for-release/`、`/youre-doing-it-wrong/`）
2. **「下週再把 release/2.3 整個 merge 回 main」不要做。** 網站把「release branch 結束時全部合回 trunk」列為反模式。只有在分支上修過 bug 時才需要把東西帶回 trunk，而且帶回的應該是那個修正，不是整條分支。（來源：`/youre-doing-it-wrong/`、`/branch-for-release/`）

網站只留了一個例外：bug「absolutely cannot」在 trunk 重現時，可以在 release branch 修，並承擔回歸風險。網站也說這種情況「truly rare」。結帳金額算錯幾乎一定能在 main 重現，所以這次不算例外。

## 為什麼不能等一週、也不能整條 merge

- **這一週 main 一直帶著這個 bug。** 這段時間從 main 切出的下一個 release（或任何從 main 發布的東西）都會把金額錯誤帶回 production，也就是回歸（regression）。TBD 一直在縮短的是「距離」（distance）：還沒進 trunk 的程式碼和整合好的產品之間的差距。修正放在 release branch 上一週，就是讓距離維持一週。（來源：`/5-min-overview/`）
- **整條 merge 會把不該進 main 的東西一起帶進去。** release/2.3 上可能有版本號變更、只為 2.3 做的設定或暫時處理，而且 main 這段期間已經往前走，結帳相關的程式碼可能已經改過。一次大 merge 正是 TBD 想避免的 merge hell。網站也規定 cherry-pick 和一般 merge 是兩回事：cherry-pick 只取特定 commit。（來源：`/branch-for-release/`、`/youre-doing-it-wrong/`）
- **release branch 和 trunk 之間的流向應該是單向的：trunk → release。** 兩個方向都流的話，你得一直記住哪些修正只在 release 上，遲早會漏掉。

## 這次現在該怎麼補救（請今天就做，不要等下週）

1. **在 main 寫一個會失敗的測試，重現金額算錯。** 如果在 main 重現不了，先查清楚原因，可能 main 的程式碼已經不同，也可能 bug 只存在 2.3。（來源：`/branch-for-release/`）
2. **把修正帶進 main。** 有兩種做法：把同事那個 commit 從 release/2.3 cherry-pick 到 main，或在 main 上重新修。只帶修正相關的 commit，不要 merge 整條 release/2.3。網站提到在 release branch 修完時要合回 trunk，但「只帶那個修正、今天就帶」是我的建議，網站沒有寫這麼細。
3. **讓 main 的 CI 跑過**，確認新測試由紅轉綠，其他測試也沒壞。（來源：`/branch-for-release/`）
4. **把同一個測試補到 release/2.3**（如果同事當時沒有加），讓 release branch 的 CI 也守住這個修正。網站說守護 trunk 的 CI pipeline 要在 release branch 上複製一份。（來源：`/branch-for-release/`）
5. **取消「下週整條 merge」的計畫。** release/2.3 之後只接受從 main cherry-pick 過來的修正。等 2.3 不在 production 一段時間後，先在發布過的 commit 打 tag，再刪掉分支，不需要合回 main。（來源：`/branch-for-release/`、`/youre-doing-it-wrong/`）

## 以後遇到 production bug 的標準流程

網站規定的順序（來源：`/branch-for-release/`）：

1. 在 **main** 重現 bug。
2. 在 **main** 用測試把它修好（先寫會失敗的測試，再修）。
3. 讓 **main 的 CI** 通過。
4. 把這個修正 **cherry-pick** 到 `release/2.3`。
5. `release/2.3` 的 CI 也要跑過。
6. 從 `release/2.3` 發 point release（例如 2.3.1）並部署。

規則重點：

- **方向只有 trunk → release**，不在 release branch 開發、不從 release 往回揀，release branch 之間也不互相 merge。（來源：`/branch-for-release/`、`/youre-doing-it-wrong/`）
- **用 cherry-pick，不用一般 merge**，而且只揀需要的那幾個 commit。（來源：`/branch-for-release/`）
- **例外只有「在 main 真的重現不了」**。這時才在 release branch 修，修完立刻把修正帶回 main，不要拖。（來源：`/youre-doing-it-wrong/`）

再加兩個減少下次出錯的做法：

- **指定 cherry-pick 負責人。** 網站稱這個角色為「Merge Meister」：由一位開發者（或一對 pair）兼任，負責把修正從 trunk 揀到 release branch、確認簽核，可以每天輪替。有些團隊會在工單系統記錄揀過哪些 commit。（來源：`/branch-for-release/`，屬於網站舉的做法，不是硬性規定）
- **用 branch protection 擋住直接 push 到 `release/*`**，只允許 cherry-pick 的 PR 進去，並在 PR 描述附上 main 上對應的 commit。這是一般實務，網站沒有規定。

緊急情況下想再快一點的話，關鍵在讓「main 修好 → CI → cherry-pick → release CI → 部署」這條路夠快，不是跳過 main。如果 main 的建置慢到讓人想繞過它，該優先解決的是建置速度。

## 想確認的一件事

你們多久 release 一次？網站的建議是：release 節奏很高（每天或更頻繁）的團隊可以完全不開 release branch，直接從 main 發布、往前修（roll forward）；需要時再從 tag 補切分支（retroactive branching）。如果你們其實發得很頻繁，連 cherry-pick 這一步都可以省掉。（來源：`/release-from-trunk/`）
