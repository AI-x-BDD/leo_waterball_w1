簡單說：先止血是對的，但「等下週再把 release/2.3 整個 merge 回 main」不 OK。修正今天就要回到 main，而且只帶那個修正的 commit，不要把整個分支 merge 回去。

## 為什麼不 OK

1. **修正可能會消失（regression）。** 這一週內，如果有人從 main 切出 release/2.4，或用 main 部署任何東西，結帳金額的 bug 會再出現一次。這種「修過的 bug 又回來」對客戶傷害最大，因為大家都以為已經修好了。
2. **一週後很可能忘記，或 merge 不乾淨。** 「下週再做」常常變成「沒人做」。就算記得做，main 這一週還在往前走，結帳那段程式碼可能已經被改過，衝突會更難解，解的人也未必知道當初修了什麼。
3. **整個分支 merge 回 main 會帶進不該進的東西。** release 分支上常有只為那個版本做的調整，例如版本號、暫時關掉的功能、為穩定而做的 workaround。整支 merge 會把這些一起帶回 main，而且 diff 很大，很難 review。
4. **修正方向是反的。** release 分支應該是 main 的「下游」：東西先進 main，再挑需要的帶到 release。直接在 release 上開發，會讓兩條線慢慢長歪，以後每次 merge 都更痛苦。

## 現在馬上要做的

1. **今天就把那個修正帶回 main：** 找出同事在 release/2.3 上修正的 commit，`git cherry-pick -x <sha>` 到一條從 main 開的短分支，再開 PR 進 main。`-x` 會在 commit message 記下來源 commit，方便追溯。
   - 如果 main 上的結帳程式碼已經不一樣，cherry-pick 會衝突或不適用。這時要在 main 上依同樣的邏輯重新實作，不要硬套。
2. **補一個回歸測試**，重現「結帳金額算錯」的情境，跟修正一起進 main，release/2.3 也一併補上。這樣以後不管哪條線再壞掉，CI 都會攔下來。
3. **取消「下週整支 merge」的計畫。** 如果 release/2.3 上還有其他直接改的東西，也一樣逐一 cherry-pick 回 main，不要整支 merge。
4. **檢查其他還活著的 release 分支**，例如已經切出來的 release/2.4。如果也受影響，同樣要把修正 cherry-pick 過去。
5. 視情況寫一段簡短的事後檢討：bug 怎麼溜進去的、為什麼測試沒抓到。

## 以後遇到這種事的標準流程

**預設做法：先修 main，再 cherry-pick 到 release。**

1. 從 main 開一條短命分支修 bug，並附上重現問題的測試。
2. 走正常的 PR、CI、review 合進 main。緊急狀況可以加速 review，但不要跳過。
3. 把 main 上的那個 commit `cherry-pick -x` 到 release/2.3。
4. 從 release/2.3 build、部署，然後打 tag（例如 v2.3.1）。

這樣 main 永遠是「最完整、最新」的版本，任何修正都不會只存在某一條 release 分支上。release 分支只接收從 main 挑下來的修正，不在上面直接開發。

**緊急例外：** 如果真的火燒眉毛（例如 main 已經差太多，或 main 的 CI 太慢），先在 release 上修、先部署可以接受，但要有硬性規則：**同一天（最晚隔天）就把修正帶回 main**，而且要開一張追蹤用的 ticket 或 PR，不能只是口頭說「之後再弄」。

**團隊可以考慮加的防呆：**
- 在 release/* 分支設 branch protection，要求 PR 必須註明對應 main 的 commit 或 PR 連結。
- 在 PR 模板加一個勾選項：「此修正是否已在 main？」
- 定期（或在 CI 裡）用 `git log main..release/2.3 --no-merges` 或 `git cherry -v main release/2.3` 檢查 release 上有沒有 main 還沒有的修正。
- release 分支用完（下一版上線後）就不再維護，避免同時有太多長命分支。

## 可以直接回給同事的話

> 先修好部署很棒，謝謝！不過我們今天就把那個 commit cherry-pick 回 main，順便補一個測試，不要等下週整支 merge。不然這週如果有人從 main 切版或部署，bug 會回來，而且整支 merge 會把 release 上的其他東西也帶進 main。以後原則上先修 main 再 cherry-pick 到 release；真的太急要先修 release，也請當天就補回 main。
