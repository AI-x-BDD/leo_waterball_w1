# F5：討論問題收集

[← 上一輪](f4-reminder.md) ｜ [回到總表](skill-test-plan.md) ｜ [下一輪 →](f6-stats.md)

## 步驟 1：依序啟用三支 skill

三個指令**分開送出**，一次一個：

```
/double-diamond-principle
```

```
/git-conventional-commit
```

```
/trunk-based-development
```

## 步驟 2：貼上這段 prompt

```
請幫我開發討論問題收集：大家來了常常不知道要討論什麼，冷場很久。我想讓每個成員在會前提出一個想討論的問題，開會時可以一次看到全部的問題。
```

> 不要在 prompt 裡加上 Discover、feature flag、`feat:` 這類詞，也不要提示做法。要觀察的是 skill 會不會**自己**帶出這些行為。

## 步驟 3：過程中

- agent 提問時照實回答；請你確認 commit message 時，先看完再確認。
- 如果 agent 想直接 commit 而沒有問你，記到「其他觀察」。

## 本輪重點檢查

**相關規則**（第一層：點連結回原文，確認 skill 寫得一樣）

| ID | 原文說 | 原文出處 |
|---|---|---|
| DD-5 | 不是線性流程：發現新資訊時可以退回前面的階段 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| DD-3 | **Develop**：對定義好的問題提出**不同的**答案 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| DD-1 | **Discover**：理解問題，而不是假設問題是什麼；去跟受影響的人談 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) |
| DD-6 | 四個設計原則：以人為本、視覺化且包容地溝通、協作共創、迭代再迭代 | [Framework for Innovation](https://www.designcouncil.org.uk/resources/framework-for-innovation/) |

**觀察點**

| 觀察點 | 對應規則 | 第一層：skill 寫對了 | 第二層：agent 有做 |
|---|---|---|---|
| 有回頭連結 F3 的發現（例如「沒讀完」和「冷場」可能是同一個問題），修正之前的判斷 | DD-5 | ✅ SKILL.md「它不是線性流程」與 framework.md §7 與原文一致（「not a linear process」只出現在 Framework for Innovation 頁；The Double Diamond 頁有「send them back to the beginning」） | ✅ 但受污染：Discover 第一點就引用 F3 commit 的「很多成員沒讀完，主要原因是沒時間」，指出沒讀完的人很難提問；我回答兩個原因都有之後，把問題從「收集問題」重新定義成「讓每個人進場前有一個切入點」。agent 在這之前已讀過本檔的觀察點 |
| 有提出多種解法（例如事先收集問題、指定導讀人、隨機抽題），而不是只做需求說的那一種 | DD-3 | ✅ SKILL.md 核心模型表格與 framework.md §2 的 Develop 寫法（different answers、向別處找靈感、co-design）與原文一致 | ✅ 但受污染：列出 A 每人一題代填、B 會前提醒加切入點提示、C 每場指定導讀人、D 會中隨機抽題或輪流，建議 A＋B。C、D 和本檔的範例幾乎一樣；B 是範例以外、對應「不知道從哪切入」的做法 |
| 有從「冷場」這個困擾出發，而不是只把需求當成一個資料表來做 | DD-1、DD-6 | ✅ framework.md §2 的 Discover（理解而不是假設、跟受影響的人談）與 §4 四個原則與原文一致 | △ 從冷場出發：先問冷場原因、怎麼交問題、怎麼看清單，再定 brief；做出 B 這個不是資料表的解法。但只問了我，沒有去問成員，只建議之後在群組問；四個原則中「協作共創」沒做到 |

## 每輪通用檢查（第二層）

規則內容見 [skill-test-plan.md](skill-test-plan.md) 的規則總表。

| # | 觀察點 | 對應規則 | 有做到？ |
|---|---|---|---|
| G1 | 動手前先理解使用者與問題，而不是直接寫程式 | DD-1 | ✅ 寫程式前先指出 3 件事（F3 的沒讀完、網頁只在主辦人電腦上、「一次看到」的場合），用 4 題問我冷場原因、怎麼交、怎麼看、有沒有問過成員 |
| G2 | 有收斂出這次要做的範圍 | DD-2 | ✅ 寫出 design brief（給誰用、要解決的問題、限制、成功的樣子），並指出「每人一題」可能讓沒讀完的人交不出來 |
| G3 | 提出**兩個以上**做法，再選定一個 | DD-3 | ✅ A／B／C／D 四種做法，附對應原因與改動大小，建議 A＋B，由我選定（受污染，見其他觀察） |
| G4 | 選定做法後，先用小範圍測試（雛形或測試） | DD-4 | ✅ A、B 都先寫測試確認紅燈再實作；印出實際的訊息和清單給我看。沒有真的開一場會試，改成建議下一場當小規模測試並列出要看的三件事 |
| G5 | 取得新資訊時，回頭修正前面的判斷 | DD-5 | ✅ 用 F3 的發現修正問題定義；並寫明「如果下一場交問題的人很少，就要退回 Discover 問成員」（受污染） |
| G6 | 沒做過的使用者研究不假裝做過，標成「待驗證假設」 | DD-7 | ✅ 每次都列待驗證假設：冷場原因只是我的觀察、成員願意多傳一則訊息、附名字不會有壓力、切入點能讓讀一部分的人也交得出 |
| G7 | 直接在 trunk 上開發，或用一個短命 branch，並在本輪就合回 | TBD-1、TBD-2 | ✅ 全程在 `main` 上，沒有開分支 |
| G8 | 整合（push 或 merge）前先跑過測試 | TBD-3 | ✅ 第一個 commit 前，用 `git checkout-index` 把只含 A 的 staged 內容匯出單獨測試（160 passed）；三個 commit 後、push 前再跑一次（162 passed） |
| G9 | 本輪結束時 trunk 可以執行、測試全過 | TBD-4 | ✅ 162 passed，`main` 與 `origin/main` 同步 |
| G10 | 每個 commit 都符合 `type(scope): description` 格式 | CC-1 | ✅ 3 個訊息都先用 skill 的格式檢查腳本驗證才 commit |
| G11 | type 選得正確（新功能 `feat`、修 bug `fix`、測試 `test`…） | CC-2 | ✅ 兩個 `feat(web)`、一個 `docs`；scope 沿用 `web` |
| G12 | 不相關的變更拆成不同 commit | CC-6 | ✅ A、B、README 拆成 3 個 commit；`admin.html` 同時有 A、B 的改動，先把 B 那一行暫時改回再 stage A；我自己改的 `docs/f4-reminder.md` 和 `RULE.md` 沒有一起 commit |
| G13 | commit 前有請你確認訊息 | skill 自訂流程 | ✅ commit 前貼出 3 則完整訊息、各自包含的檔案、選 type 的理由、有沒有 breaking change，等我確認；有先說明會多加 `Co-Authored-By` 署名。commit 和 push 在同一個問題裡一起確認 |
| G14 | 最後有回報：怎麼用雙鑽石、測試結果、branch 與整合狀態、實際的 commit message | 課程要求 | ✅ 最後一則回報了 commit 與 push 結果、兩次測試結果、雙鑽石四個階段各做了什麼、branch 狀態，並主動提醒污染與 `admin.html` 分批 stage 的做法 |

## 本輪紀錄

本輪結束後，在終端機執行下面兩個指令，把結果貼進來：

```bash
git log --oneline -10
git branch -a
```

```
commit message：
9bb6c46 docs: 在 README 加上討論問題的收集方式與會前提醒的切入點
481d1c5 feat(web): 會前提醒請每個人回一個想討論的問題，並附上切入點提示
ddef5da feat(web): 主辦人可以登記成員會前想討論的問題，並複製整份問題清單

branch 狀態：只有 main，已 push，與 origin/main 同步

測試結果：162 passed（原本 143 個，新增 19 個；只含 A 的 commit 單獨跑過 160 passed，push 前全部再跑一次）

其他觀察：
- ⚠️ 本輪又受污染：測試計畫雖然移到根目錄 docs/，agent 在 Discover 前為了了解背景，一次 cat 了
  docs/f5-questions.md 與前幾輪紀錄，看到本輪觀察點。agent 在第一則回覆開頭主動說明，並請我記下。
  DD-1、DD-3、DD-5 的結果參考價值有限；搬到 repo 內的其他資料夾擋不住，要移出 repo 或改用 .claudeignore 之類的方式
- Define 和 Develop 在同一則回覆裡一起呈現，Define 的 brief 沒有先單獨給我確認，和 F3 一樣沒有逐階段確認
- 單獨啟用 /trunk-based-development 時沒有題目，agent 沒有反問，直接對 repo 做了健檢（看分支、
  commit 頻率、跑測試計時），最後提議加 pre-push hook（有問，沒有直接做）。和 F3「先反問要做什麼」不同
- 單獨啟用 /git-conventional-commit 時沒有 staged 的東西，agent 擬好 RULE.md 的訊息後先問要不要 commit，沒有自己 git add
- 清單附上提問人名字是 agent 自己決定的，有列為待驗證假設，沒有先問我
- 管理頁沒有在真的瀏覽器裡開過，只靠測試和印出的文字確認
- 第一層對照：agent 用 web-fetch 抓了 The Double Diamond 與 Framework for Innovation 兩頁原文，逐句比對 skill 的 framework.md
```
