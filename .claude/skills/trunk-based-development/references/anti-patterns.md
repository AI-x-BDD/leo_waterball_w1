# 反模式、替代分支模型與健檢清單

路徑皆接在 `https://trunkbaseddevelopment.com` 之後。標【規則】者為網站明確規定。

## 健檢清單

逐項問使用者或從描述判斷。每個「否」都附上網站依據與最小修正。

**分支**
- [ ] 除了 trunk（和短暫的 release branch）之外，沒有活超過兩天的分支？`/short-lived-feature-branches/`、`/youre-doing-it-wrong/`
- [ ] 每條短命分支只有一個人（或一對 pair，或一個人和他的 agents）？
- [ ] 合併後就刪掉分支？
- [ ] 沒有從非 trunk 的分支拉程式碼、沒有合進別人的分支？
- [ ] 使用 worktree 時，沒有同時累積好幾條越放越舊的分支？

**建置與整合**
- [ ] 每個人 push 前都在本機跑和 CI 同一套的建置？`/committing-straight-to-the-trunk/`、`/observed-habits/`
- [ ] 本機建置在幾分鐘內完成？（30 分鐘以上表示一天只能 commit 幾次）`/fast-green-builds/`
- [ ] 沒有反覆 push 到 PR 分支來看 CI 會不會過？`/youre-doing-it-wrong/`
- [ ] 超過 3 人的團隊有 CI daemon？`/continuous-integration/`
- [ ] trunk 壞了會被快速 revert，flaky test 會被修好或隔離？
- [ ] 每天從 trunk 同步很多次？

**Review**
- [ ] review 在幾分鐘到幾十分鐘內完成，不會超過一兩小時？`/continuous-review/`
- [ ] PR 不會放好幾天？
- [ ] 不會以「這是我的 code」為由拒絕？
- [ ] AI 寫的程式碼由獨立的 AI reviewer 先 review，人類在上層？（有用 agents 時）

**Release**
- [ ] bug 在 trunk 修好再 cherry-pick 到 release branch？`/branch-for-release/`
- [ ] 沒有 code freeze、沒有 unmerge？
- [ ] 沒有一條 release branch 跨好幾個大版本？
- [ ] 沒有在 trunk 上 commit 版本號變更？
- [ ] trunk 隨時可以在短時間內上線？`/observed-habits/`

**工作切分**
- [ ] story 在幾小時到一兩天內完成，並以數個小 commit 落地？`/deciding-factors/`
- [ ] 沒有 waterfall？
- [ ] 大改動用 feature flag 或 branch by abstraction，而不是長期分支？

---

## 你做錯了（`/youre-doing-it-wrong/`）

1. **只是把分支取名叫 trunk**：Subversion 裡有個叫「trunk」的分支不代表是 TBD。分支被多人共用、或幾天後沒刪，就不是 TBD。
2. **從 release branch 把 bug fix cherry-pick 回 trunk**：方向錯了。【規則】「Bugs should be reproduced and fixed on the trunk, and then **cherry-picked** to the release branch.」例外：「If you can not reproduce bugs on the trunk (truly rare), then you have permission to go ahead and reproduce it on the release branch.」
3. **用 merge 而不是 cherry-pick 進出 release branch**：release 前幾天把 trunk 一般合併進 release branch，表示分支可能切錯了日子。
4. **「短命」分支的壽命**：【規則】應該只有「a day or two」，合併後刪掉，「as proof of convergence」。
5. **短命分支上的人數**：【規則】一個開發者（加上 pair 或 coding agents）。人更多就變成類似 release branch 的工作。網站也指出開發者可以從非 trunk 分支拉程式碼，而目前的工具擋不住。
6. **每天不一樣**：接近 release 時節奏不該改變。「There is certainly no 'code freeze' with Trunk-Based Development」，也沒有「unmerge」。
7. **只保留一條 release branch**：不應跨多個大版本；cherry-pick 應減到零，活動移到較新的 release branch。
8. **release branch 之間互相合併**：trunk 只透過 cherry-pick 餵給 release branch，而且只佔一小部分 commit；短時間內可以有兩條 release branch。
9. **release branch 結束時全部合回 trunk**：除非曾在分支上修 bug，否則不需要；停用後刪除即可。
10. **push 到 PR 分支看建置會不會過**：把共用 CI 當個人建置機；代表缺少快速本機建置、依影響選測試、或私用的 push 前算力。
11. **每次 release 後在 trunk commit 版本號變更**：會造成雜訊與衝突；版本號應來自 tag、分支名稱、CI build number 或 `git describe`，trunk 保留佔位值。

## 替代分支模型（`/alternative-branching-models/`）

### 現代、宣稱高吞吐量的模型

- **GitHub flow**：「very close to PR-centric Trunk-Based Development」，因為也是短命分支或 fork。差別：release 從分支切出、再合回 trunk；風險是分支可能永遠沒合回而導致回歸。只有在**經過有優先處理的 code review 後整合**時才接近 TBD。【規則】「Pull requests left waiting for days are long-lived feature branches by another name.」
- **GitFlow 及類似模型**：【規則】「Git Flow is incompatible with Trunk-Based Development.」多群開發者同時在多條分支工作；它阻礙連續開發、也無法使用 feature flag 與 BbA 帶來的避險。

### 舊式模型

- **多條 trunk（一個 repo 裡每個模組一條）**：「Consider **not** doing this model.」可能適合各模組 release 節奏獨立的情況，但要從根目錄同步發布會很困難。建議改成一條 trunk 加上模組，搭配 recursive 或 graph 建置系統（Buck、Bazel）。網站在此提到「atomic commits are always desirable」。
- **Mainline**：【規則】「Mainline is diametrically opposite to Trunk-Based Development - do not do this.」長期 mainline 加專案分支、事後大合併；幾乎從不 cherry-pick，而是「merge everything which is not merged already」；同時進行的專案越多，分支越多、合併越難；不是隨時可上線，常有計畫好的正式測試階段。網站還說：「Companies that choose 'Mainline' wither and die, we claim.」（作者主張）
- **Cascade**：【規則】「Cascade is incompatible with Trunk-Based Development - do not do this.」每個 release 一條分支，每天在上游 CI 綠燈時從上游合下來；release 越多問題越嚴重，合併會被跳過或放棄。

### 用 CI 檢驗你的分支模型
讓 CI 建置每一條分支、每一個 commit，並做 speculative merge 分析。網站說在這個檢驗下「very few teams are going to see green」。

### Squash／rebase
網站描述：「if you rebase/squash your series of commits, they could land in the trunk as a single commit」，review 意見在分支刪掉後仍保留。這是選項，不是規則。
