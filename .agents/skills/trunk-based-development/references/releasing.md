# Release：release branch、cherry-pick、從 trunk 發布、版本號

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定。

## 兩種方式怎麼選

| 情況 | 方式 |
|---|---|
| 有固定節奏的 release（例如每月），中間需要 bug-fix release | **Branch for release** |
| 非常高頻的 release；CD 團隊 | **Release from trunk**，往前修（roll forward） |
| 大約每天一次或更少 | 可以從 trunk 發布，需要修 bug 時才開分支來 cherry-pick 與發布 |

網站說 GitHub flow 與 TBD 的主要差別就在「從哪裡 release」。`/alternative-branching-models/`

---

## Branch for release（`/branch-for-release/`）

- 引言：「Branch: only when necessary, on incompatible policy, late, and instead of freeze.」（Wingerd & Seiwald, 1998）
- **即時切**：在 release 前幾天才切。trunk 繼續全速接收 commit，切分支時不 freeze。
- 【規則】release branch「should not receive continued development work」。開發者整體不 commit 到 release branch。
- 切分支本身就是一個 commit，在現代 VCS 裡很輕量。
- **CD 團隊不開 release branch**，他們在 trunk 修 bug、從 trunk 發布。

### 從 HEAD 之前切
切點可以是任何選定的較早 commit，不一定是 HEAD。之後的好 commit 被排除在外，需要的再往前 cherry-pick（「forward, never backward」）。也可以用 feature flag 把未完成的工作排除在 release 外。

### 修 production bug【規則】
1. 在 trunk 重現 bug。
2. 用測試在 trunk 修好。
3. 讓 trunk 的 CI 驗證。
4. cherry-pick 到 release branch。
5. release branch 也跑 CI（「the CI pipeline that guards the trunk is going to be duplicated」）。
6. 需要的話從 release branch 發 point release。

- 【規則】**只能從 trunk cherry-pick 到 release branch**：「You should not fix bugs on the release branch in the expectation of cherry-picking them back to the trunk.」
- 例外：bug「absolutely cannot」在 trunk 重現時，可以在 release branch 修，並接受回歸風險。`/youre-doing-it-wrong/` 說這「truly rare」，此時修完要合回 trunk。
- **Cherry-pick 不是一般 merge**：它只取特定 commit、跳過前面的。VCS 會追蹤哪些已經揀過；跳過 commit 時 QA 可能要重測 release branch。

### 角色與案例
- **Merge Meister**：由一位開發者（或 pair）兼任，負責 cherry-pick、檢查簽核規則（例如哪位業務代表核准過），可以每天輪替。有些團隊在 wiki 或工單系統記錄揀過什麼。
- **Google**（Rachel Potvin, 2015 @Scale）：release branch 是「a snapshot from trunk with an optional number of cherry picks」。
- **Go 專案的 backport 流程**：修正先進 master；用加了 label 的 issue 申請 backport，由 release manager 核准；只 backport 到最近兩個 release branch；預設答案是「no」，例外是安全修正、沒有替代方案的嚴重問題、文件。

### Patch release 與 tag
- release 節奏允許的話，cherry-pick 後從同一條分支發 point release 是可以的。
- **用 tag 代替 branch**：從 trunk 上一個有編號的 tag（例如「v1.1.1」）發布，需要時再從 tag 回頭補切分支（retroactive branching）。

### 刪除【規則】
- release 活動停止、該版本不再在 production 一段時間後，刪掉 release branch。
- release branch **不合回** trunk。
- 在 Git 裡，刪之前先從發布的 commit 打 tag，否則那些 commit 可能被垃圾回收。

### 命名
網站**沒有**規定 release branch 的命名方式。

## Release from trunk（`/release-from-trunk/`）

- 非常高頻 release 的團隊「do not need (and cannot use) release branches at all」，直接從 trunk 發布。
- 這類團隊大概不用 Dewey 十進位版本號，而是用 commit 編號、日期或時間。
- 他們往前修（roll forward）：把 bug 當成功能在 trunk 上盡快修好。release 前後節奏不放慢。
- 大約每天一次或更少的團隊「might still make a branch, to cherry-pick the bug-fix to and release from」。
- 「Branches can be made retroactively」：從過去的版本補切分支，結果和當時切的完全一樣。

## Release 相關的反模式（`/youre-doing-it-wrong/`）

- 【規則】先在 release branch 修 bug 再揀回 trunk（反方向）。
- 【規則】release 前幾天用一般 merge 把 trunk 合進 release branch，代表分支可能切錯日子；只能 cherry-pick，而且只佔 trunk commit 的一小部分。
- 【規則】一條 release branch 跨好幾個大版本；cherry-pick 應該逐漸減到零，然後活動移到較新的 release branch。短時間內兩條 release branch 同時存在是可以的。
- 【規則】release branch 之間互相合併。
- 【規則】release branch 結束時把所有東西合回 trunk：除非曾在分支上修過 bug，否則不需要；停用後刪掉即可。
- 【規則】沒有 code freeze，也沒有「unmerge」。
- 【規則】**不要在每次 release 後把版本號變更 commit 到 trunk**（例如 Maven `1.4.0-SNAPSHOT` → `1.5.0-SNAPSHOT`），這會造成雜訊、衝突、競爭和部分失敗的風險。版本號應從外部取得：release tag、release branch 名稱、CI build number、`git describe`。工具：Maven `${revision}`、setuptools-scm、GitVersion。trunk 可以保留 `0.0.0-dev` 或 `main-SNAPSHOT` 之類的佔位值。

## 與 CD 的關係（`/continuous-delivery/`）

- CD 把 CI 延伸到「automatically re-deploy a proven build to a QA or UAT environment」；如果部署夠快，可以每個進 trunk 的 commit 都做。
- Continuous Deployment：「An automatic push all the way into production; Maybe every commit」，例如 Netflix、Etsy、GitHub。客戶可能因此損失金錢的公司「much less likely to _firehose into production_」。
- CD 是建在 TBD 之上的一層，網站把完整內容交給 ContinuousDelivery.com 和 Humble & Farley 的書。
