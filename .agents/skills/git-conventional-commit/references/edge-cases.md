# 特殊情況

## Revert

規範**沒有**定義 revert 的寫法，FAQ 說交給工具作者決定。常見的兩種寫法：

**規範 FAQ 的建議**（[來源](https://www.conventionalcommits.org/en/v1.0.0/#how-does-conventional-commits-handle-revert-commits)）：
```
revert: let us never again speak of the noodle incident

Refs: 676104e, a215868
```

**Angular 的寫法**（[來源](https://github.com/angular/angular/blob/22b96b9/CONTRIBUTING.md#-commit-message-guidelines)）：header 是 `revert:` 加上被撤銷 commit 的原始 header，body 寫 `This reverts commit <hash>.`
```
revert: feat(auth): add login page

This reverts commit 1a2b3c4d.
```

做法：
1. 先看專案歷史有沒有慣用寫法，有的話照著寫。
2. 沒有的話，用 `git revert --no-commit <sha>`，再依上面的格式自行寫訊息並 commit。`git revert` 預設產生的 `Revert "..."` 不是以 type 開頭，不符合規範。
3. 一定要附上被撤銷的 commit SHA，方便追溯。

## Merge commit

`git merge` 自動產生的 `Merge branch '...'` 不在規範的處理範圍，大多數工具也會略過它，不需要改寫。只有在使用者要求或專案慣例要求時，才把 merge commit 改寫成規範格式。

## Squash merge

FAQ 指出：採用 squash 流程時，不是每個貢獻者都必須遵守規範。維護者在 merge 時統一撰寫最終訊息即可。替 squash commit 寫訊息時，要涵蓋整個 PR 的所有改動：

- 以 PR 最主要的改動決定 type。
- 任何一個被 squash 的 commit 含有 breaking change，最終訊息就必須標示。

## 一個改動符合多個 type

依 FAQ 的建議，盡可能拆成多個 commit（流程見 SKILL.md 步驟 3）。無法拆開時，選對使用者影響最大的 type：breaking 優先，其次 `feat`，再其次 `fix`，然後在 body 說明其他附帶改動。

## 用錯 type

（[FAQ 來源](https://www.conventionalcommits.org/en/v1.0.0/#what-do-i-do-if-i-accidentally-use-the-wrong-commit-type)）

- **還沒 push**：最新的一個用 `git commit --amend` 修改，較早的用 `git rebase -i`。修改前先問使用者，因為這會改寫歷史。
- **已經 push 但還沒 merge 或發布**：可以 rebase 後 force push，但會影響其他協作者，一定要先問使用者。
- **已經發布**：不要改寫歷史。後續處理取決於專案的發版工具（例如在 CHANGELOG 手動補註）。
- **用了不存在的 type**（例如 `feet`）：FAQ 說不是世界末日，只會被依規範運作的工具忽略。

## 初期開發（0.y.z）

FAQ 建議當作產品已經發布來寫：照樣區分 `feat` 和 `fix`，照樣標示 breaking change。SemVer 允許 0.y.z 期間 API 隨時變動，但標示清楚仍然能讓早期使用者知道哪裡改變了。

## 大小寫

- 規範第 15 條：除了 `BREAKING CHANGE` 之外，大小寫不影響是否符合規範。FAQ 建議保持一致。
- commitlint 預設要求 type 小寫，且 subject 不能以大寫開頭。這是 commitlint 的慣例，不是規範。本 skill 只在專案有 commitlint 設定時遵守它。

## 專案有自己的設定

專案有 `commitlint.config.*`、`.commitlintrc*`、`.czrc`，或 `CONTRIBUTING.md` 裡有 commit 規則時，除了規範本身的規則，也要遵守這些設定（例如 type 白名單、header 長度上限、scope 白名單）。專案的 CI 或 git hook 可能會據此擋下 commit。

## 附加 trailer（Co-authored-by、Signed-off-by）

這些都是 [git trailer](https://git-scm.com/docs/git-interpret-trailers)，也是合法的 footer。只在使用者要求、專案規定（例如要求 DCO 簽署），或環境明確指定時才加。不要自行捏造共同作者。`Signed-off-by` 可以用 `git commit -s` 產生。
