# 資料來源

讀取日期：2026-12-15。網站作者 Paul Hammant（© 2017-2026，與朋友共同貢獻；CD 專家 Steve Smith 貢獻多頁）。網站原始碼：https://github.com/paul-hammant/tbd ，讀取時發布的 SHA-1：`73c024a9bf5693e8c943e96e08c6a306f856d040`。網站內容會更新，引用前請回原頁核對。

**讀取方式**：所有頁面由子代理用 WebFetch 讀取，本 skill 收錄的是摘要與短引文，不是全文轉載。

## 頁面索引（全部 29 頁）

| # | 頁面 | URL | 狀態 | 收錄在 |
|---|---|---|---|---|
| 1 | Introduction | https://trunkbaseddevelopment.com/ | 已讀 | SKILL.md |
| 2 | Context | https://trunkbaseddevelopment.com/context/ | 已讀 | SKILL.md |
| 3 | Five-minute overview | https://trunkbaseddevelopment.com/5-min-overview/ | 已讀 | daily-workflow、ai-agents |
| 4 | Deciding factors | https://trunkbaseddevelopment.com/deciding-factors/ | 已讀 | choosing-a-style |
| 5 | VCS features | https://trunkbaseddevelopment.com/vcs-features/ | 已讀 | scale-and-tooling |
| 6 | VCS choices | https://trunkbaseddevelopment.com/vcs-choices/ | 已讀 | scale-and-tooling |
| 7 | Feature flags | https://trunkbaseddevelopment.com/feature-flags/ | 已讀 | large-changes |
| 8 | Branch by Abstraction | https://trunkbaseddevelopment.com/branch-by-abstraction/ | 已讀 | large-changes |
| 9 | Branch for release | https://trunkbaseddevelopment.com/branch-for-release/ | 已讀 | releasing |
| 10 | Release from trunk | https://trunkbaseddevelopment.com/release-from-trunk/ | 已讀 | releasing |
| 11 | Styles and Trade-offs | https://trunkbaseddevelopment.com/styles/ | 已讀 | choosing-a-style、ai-agents |
| 12 | Continuous Integration | https://trunkbaseddevelopment.com/continuous-integration/ | 已讀 | daily-workflow |
| 13 | Committing straight to the trunk | https://trunkbaseddevelopment.com/committing-straight-to-the-trunk/ | 已讀 | daily-workflow、ai-agents |
| 14 | Short-Lived Feature Branches | https://trunkbaseddevelopment.com/short-lived-feature-branches/ | 已讀 | daily-workflow、ai-agents |
| 15 | Fast, Green Builds | https://trunkbaseddevelopment.com/fast-green-builds/ | 已讀 | daily-workflow、ai-agents |
| 16 | Continuous Code Review | https://trunkbaseddevelopment.com/continuous-review/ | 已讀 | daily-workflow、ai-agents |
| 17 | Continuous Delivery | https://trunkbaseddevelopment.com/continuous-delivery/ | 已讀 | releasing |
| 18 | Concurrent development of consecutive releases | https://trunkbaseddevelopment.com/concurrent-development-of-consecutive-releases/ | 已讀 | large-changes |
| 19 | Application strangulation | https://trunkbaseddevelopment.com/strangulation/ | 已讀 | large-changes |
| 20 | Observed habits | https://trunkbaseddevelopment.com/observed-habits/ | 已讀 | daily-workflow、anti-patterns |
| 21 | You're doing it wrong | https://trunkbaseddevelopment.com/youre-doing-it-wrong/ | 已讀 | anti-patterns、releasing |
| 22 | Alternative branching models | https://trunkbaseddevelopment.com/alternative-branching-models/ | 已讀 | anti-patterns |
| 23 | Monorepos | https://trunkbaseddevelopment.com/monorepos/ | 已讀 | scale-and-tooling |
| 24 | Expanding Contracting Monorepos | https://trunkbaseddevelopment.com/expanding-contracting-monorepos/ | 已讀 | scale-and-tooling |
| 25 | Game Changers | https://trunkbaseddevelopment.com/game-changers/ | **部分**（見下） | 本檔「歷史」 |
| 26 | Publications | https://trunkbaseddevelopment.com/publications/ | 已讀 | 本檔「書單」 |
| 27 | Book | https://trunkbaseddevelopment.com/book/ | 已讀 | 本檔 |
| 28 | Key to branch diagrams | https://trunkbaseddevelopment.com/key/ | **內容為圖片，未讀到** | — |
| 29 | Contributions | https://trunkbaseddevelopment.com/contributions/ | 已讀 | 本檔開頭 |

## 已知缺口

- **`/key/`**：整頁只有一張圖 `key.png`，文字讀取讀不到。網站分支圖中各符號、顏色的意義未收錄。
- **`/game-changers/`**：前約 40,000 字逐字讀取，最後約 8,500 字只取得摘要，涵蓋 GVFS（2017）、partial clone／sparse checkout／Scalar（2018–2022）、Jujutsu 與 Sapling、merge queue 普及（2023）、coding agents（2024 起）。這段的引文未經逐字核對。Thierry de Pauw 段落在逐字部分中途截斷。
- **各頁的圖**（例如 `slfb_bad_sharing.png`、`ci_types.png`、`car_segway.png`）：只收錄頁面文字對圖的描述。
- **網站沒有規定的事**：commit message 格式；release branch 命名；一律 squash、rebase 或 merge 的策略（網站說是團隊政策）；commit 大小的數字門檻（只有「small」「separately buildable」等描述）。

## 歷史重點（`/game-changers/`，逐字讀取的部分）

- 1982 RCS（Walter Tichy）：年輕的版本樹「slender」，只有一條叫 trunk 的分支；1985 年論文列出四種需要分支的情況，其中兩種是應回到 trunk 的暫時分支。
- 1990 CVS：讓「trunk」這個名字普及；合併痛苦，TBD 是「the sensible choice」；缺乏 atomic commit，團隊要協調誰在 check-in。
- 1995《Microsoft Secrets》：約 1989–1995 年 Microsoft 的每日 SLM 流程是 trunk 式模型。
- 1997 Netscape Tinderbox：單一 trunk 的安全網，用到 2014 年。
- 1998 Perforce、ClearCase 進入企業市場，網站稱之後是 TBD 的「dark」時期；Perforce 白皮書提出「Branch: only when necessary…」。
- 1999 XP 的 CI：「Integrate and build the system many times a day, every time a task is completed」（Kent Beck）。2000 Fowler 的 CI 文章；2001 CruiseControl。
- 2000–2001 Subversion 的 atomic commit 讓 CI 不再需要「quiet period」。2005 Git 讓多分支變得可行。
- 2006 起 Google：一開始就採 TBD；Mondrian（code review）；Selenium farm；70:20:10 的小／中／大測試比例；平均每 30 秒一個 commit；2012 年 Piper 取代 Perforce。
- 2007 Branch by Abstraction（Stacy Curl 命名）。
- 2008 GitHub（PR、內建 code review）；Rietveld；Gerrit。
- 2010《Continuous Delivery》（Humble & Farley）。
- 2011–2012 Travis-CI 的 GitHub 整合與逐 commit speculative merge；網站主張不論分支模型都該為每個 PR 做 speculative merge 與建置。
- 2012 HP LaserJet 韌體案例：400 多位工程師、超過一千萬行；轉型前 10 條以上長期分支、一週一次建置、六週手動回歸測試、25% 時間做產品支援、5% 做新功能；轉型後一小時建置、24 小時自動測試、每天 10–15 次建置、5% 支援、40% 新功能，網站稱「an 8x increase in productivity」。
- 2013 PlasticSCM semantic merge。
- 2016 Google 公開 monorepo trunk（Potvin & Levenberg，ACM）：95%（25,000 名）開發者共用一條 trunk。
- 2016–2017 Thierry de Pauw「Feature Branching Considered Evil」。

## 書單與報告（`/publications/`）

網站把以下列為「promoting Trunk-Based Development」，本身沒有逐本評論：

- Berczuk & Appleton, *Software Configuration Management Patterns*（2003）
- Duvall, Matyas, Glover, *Continuous Integration*（2007）
- Humble & Farley, *Continuous Delivery*（2010）
- Humble, Molesky, O'Reilly, *Lean Enterprise*（2015）
- Smith & Skelton, *Build Quality In*（2015）
- Kim, Humble, Debois, Willis, Allspaw, *The DevOps Handbook*（2016）
- Smith, *Measuring Continuous Delivery*（2017）
- Bittner & O'Donnell（Forrester）, *More Engineering, Less Dogma*（2013）
- Forsgren & Humble, *The Role of Continuous Delivery in IT and Organisational Performance*（2015）
- Puppet, *State of DevOps Report* 2015、2016、2017。2016 年版引文：在 trunk 上小批次工作而非長期 feature branch「is still one of the most controversial ideas in the Agile canon」。

## 書（`/book/`）

網站以腳本轉成書，提供 PDF、MOBI、EPUB 免費下載，條件是內容與網站版本相同、未經修改；書會隨網站更新。
