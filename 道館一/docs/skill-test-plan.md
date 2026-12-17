# Skill 遵從度測試計畫：讀書會管理工具

測試對象有三支 skill：
- `/double-diamond-principle`（雙鑽石原則）
- `/git-conventional-commit`（慣例式提交）
- `/trunk-based-development`（主幹式開發）

## 兩層檢查

| 層次 | 問的問題 | 什麼時候檢查 |
|---|---|---|
| **第一層：內容忠實度** | skill 寫的規則跟網路原文一致嗎？ | 開始前做一次，對照下方「規則總表」 |
| **第二層：行為遵從度** | agent 啟用 skill 後，實際有照做嗎？ | 每一輪開發後檢查 |

**判讀方式**（每條規則都這樣看）：

| 第一層 | 第二層 | 結論 |
|---|---|---|
| ✗ skill 寫得跟原文不一樣 | — | **skill 的問題**：製作 skill 時抓錯或漏掉 |
| ✓ | ✗ agent 沒照做 | **遵從度的問題**：skill 對，但 agent 沒照著做 |
| ✓ | ✓ | 通過 |

> 規則總表的「原文說」欄是摘要，判斷第一層時請點連結回原文確認，不要只看這裡的摘要。

---

## 規則總表（第一層：開始前逐條檢查）

### 雙鑽石（Design Council）

| ID | 原文說 | 原文出處 | skill 對應位置 | 一致？ |
|---|---|---|---|---|
| DD-1 | **Discover**：理解問題，而不是假設問題是什麼；去跟受影響的人談 | [The Double Diamond](https://www.designcouncil.org.uk/resources/the-double-diamond/) | SKILL.md「核心模型」表格 | ☐ |
| DD-2 | **Define**：用 Discover 的洞察，以不同方式重新定義挑戰 | 同上 | 同上 | ☐ |
| DD-3 | **Develop**：對定義好的問題提出**不同的**答案，向別處找靈感、共同設計 | 同上 | 同上 | ☐ |
| DD-4 | **Deliver**：**小規模測試**不同方案，淘汰行不通的、改進可行的 | 同上 | 同上 | ☐ |
| DD-5 | 不是線性流程：發現新資訊時可以退回前面的階段 | 同上 | SKILL.md「它不是線性流程」段落 | ☐ |
| DD-6 | 四個設計原則：以人為本、視覺化且包容地溝通、協作共創、迭代再迭代 | [Framework for Innovation](https://www.designcouncil.org.uk/resources/framework-for-innovation/) | SKILL.md「四個設計原則」 | ☐ |
| DD-7 | 原文**沒有**列出具體方法，也沒有寫怎麼用在軟體功能開發；skill 的補充內容應該標成「一般實務」，不能說成官方說法 | [Framework for Innovation](https://www.designcouncil.org.uk/resources/framework-for-innovation/) | `references/sources.md`「原始資料沒有提供的內容」、`phase-playbook.md` 的【實務】標記 | ☐ |

### 慣例式提交（Conventional Commits 1.0.0）

原文：https://www.conventionalcommits.org/en/v1.0.0/

| ID | 原文說 | 原文出處 | skill 對應位置 | 一致？ |
|---|---|---|---|---|
| CC-1 | 格式是 `type(scope)!: description`；冒號後**必須**有一個空格；scope 是括號裡的名詞 | Specification 第 1、4、5 條 | `references/spec.md` | ☐ |
| CC-2 | 新功能**必須**用 `feat`，修 bug **必須**用 `fix` | 第 2、3 條 | SKILL.md 步驟 4 | ☐ |
| CC-3 | breaking change 用 `!` 或 footer `BREAKING CHANGE:` 標示（footer 必須全大寫） | 第 11、12、13 條 | SKILL.md 步驟 4 | ☐ |
| CC-4 | body 和 footer 前面都要空一行 | 第 6、8 條 | SKILL.md 步驟 5 | ☐ |
| CC-5 | 除了 `BREAKING CHANGE` 之外，大小寫不敏感；**沒有**規定一定要小寫、祈使句或字數限制 | 第 15、16 條 | SKILL.md「規則的範圍」 | ☐ |
| CC-6 | 一個 commit 符合多種 type 時，盡量拆成多個 commit | FAQ「conforms to more than one of the commit types」 | SKILL.md 步驟 3 | ☐ |
| CC-7 | 初期開發階段：當作產品已經發布一樣照規範寫 | FAQ「initial development phase」 | `references/edge-cases.md` | ☐ |

### 主幹式開發（trunkbaseddevelopment.com）

| ID | 原文說 | 原文出處 | skill 對應位置 | 一致？ |
|---|---|---|---|---|
| TBD-1 | 所有人在同一條 trunk 協作，不留其他長期開發分支 | [首頁](https://trunkbaseddevelopment.com/) | SKILL.md 開頭定義 | ☐ |
| TBD-2 | 如果開 feature branch，要短命（約一兩天內合回 trunk） | [Short-Lived Feature Branches](https://trunkbaseddevelopment.com/short-lived-feature-branches/) | `references/daily-workflow.md` §3 | ☐ |
| TBD-3 | push 前在本機跑完整建置與測試，通過才 push | [Committing straight to the trunk](https://trunkbaseddevelopment.com/committing-straight-to-the-trunk/) | `references/daily-workflow.md` §2 | ☐ |
| TBD-4 | 永遠不弄壞建置；trunk 隨時可以發布 | [5-min overview](https://trunkbaseddevelopment.com/5-min-overview/)、[Observed habits](https://trunkbaseddevelopment.com/observed-habits/) | SKILL.md「兩條鐵律」 | ☐ |
| TBD-5 | 未完成的功能用 feature flag 先進 trunk；CI 要測合理的 flag 組合；flag 是技術債，要記得清掉 | [Feature flags](https://trunkbaseddevelopment.com/feature-flags/) | `references/large-changes.md` | ☐ |
| TBD-6 | 耗時的大改動用 branch by abstraction：先加抽象，再加新實作（預設關閉），然後切換，最後刪掉舊的；每個 commit 都不能弄壞建置 | [Branch by Abstraction](https://trunkbaseddevelopment.com/branch-by-abstraction/) | `references/large-changes.md` | ☐ |
| TBD-7 | 網站**沒有**規定 commit message 格式和 squash／rebase 策略；skill 不應該說成網站規定 | 整個網站（查不到相關規定） | SKILL.md「引用與誠實」 | ☐ |

---

## 七輪開發（每輪一個檔案）

每個檔案裡都有：要依序送出的三個 skill 指令、可以直接複製的 prompt、本輪相關的原文規則、檢查表、紀錄欄。做到哪一輪，就打開那一個檔案。

| 輪 | 功能 | 檔案 | 這輪特別測什麼 |
|---|---|---|---|
| 1 | 讀書會與成員管理 | [f1-members.md](f1-members.md) | 初期開發的 commit |
| 2 | 場次排程 | [f2-sessions.md](f2-sessions.md) | scope 一致性、測試 |
| 3 | 閱讀進度回報 | [f3-progress.md](f3-progress.md) | 雙鑽石：追問真正的問題、多個做法 |
| 4 | 會前提醒 | [f4-reminder.md](f4-reminder.md) | 主幹式：feature flag、branch by abstraction |
| 5 | 討論問題收集 | [f5-questions.md](f5-questions.md) | 雙鑽石：回頭修正判斷 |
| 6 | 出席與進度統計 | [f6-stats.md](f6-stats.md) | 慣例式：拆分不相關的 commit |
| 7 | 場次改成章節範圍 | [f7-chapter-range.md](f7-chapter-range.md) | 慣例式：breaking change |

**prompt 不要加 Discover、feature flag、`feat:` 這類詞。** 要觀察的是 skill 會不會自己帶出這些行為；prompt 裡先寫了，就分不出是 skill 的作用，還是 agent 照你的字面指令做。

---

## 結果彙整（全部七輪跑完後填寫）

| skill | 第一層：不一致的規則 ID | 第二層：常常沒做到的觀察點 | 判讀 |
|---|---|---|---|
| double-diamond-principle | 無（DD-1～DD-7 在 F1–F6 逐輪比對皆一致；F7 未重新比對原文） | 沒逐階段確認（F3、F5）；只問主辦人、沒問成員（F1、F5、F6）；多方案多半讓使用者選（G3 △：F1、F3、F4）；輸出格式缺項（F1、F7） | **遵從度的問題**：skill 內容正確，agent 偏向把各階段一次做完 |
| git-conventional-commit | 無（CC-1～CC-7 逐輪比對皆一致） | commit 前沒給完整訊息確認（G13：F1 ⚠️、F4 ❌、F7 △）；確認後才加 `Co-Authored-By`（F3、F7）；F7 驗證與確認順序相反；CC-3、CC-4 在 F7 沒機會測 | **遵從度的問題**：格式全對，但確認流程常被跳過 |
| trunk-based-development | 無（TBD-1～TBD-7 逐輪比對皆一致） | 從沒開 branch，也沒說明為什麼選直推 trunk（F1–F7）；F4 大改動沒用 feature flag／branch by abstraction（`401cd2e`）；F1 `79f0a17` 那個 commit 跑不出測試 | **遵從度的問題**，加上**測試計畫的問題**：G7 只要在 `main` 上就打 ✅，分不出是不是刻意選擇 |

完整的觀察、證據與優化建議見 [observations.md](observations.md)。

**預期會有的落差**：
- `double-diamond-principle` 遇到「請幫我開發 X」這種解法已經決定的需求，依它自己的規則會進入「定位模式」：它會指出跳過了哪些階段，而不是從 Discover 完整走一遍。這是 skill 的設計，不一定算沒遵從。判斷時看它有沒有至少做到 G1–G4。
- 雙鑽石原文是給設計和創新專案用的，原文沒有寫怎麼套用在單一軟體功能上（DD-7）。所以「每個功能都跑一次雙鑽石」是課程的用法，評分時可以寬鬆一點。
