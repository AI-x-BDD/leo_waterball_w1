# waterball

這是我練習 **水球軟體學院 AIxBDD 課程** 的紀錄 repo。

這裡會記錄道館挑戰中所使用到的 skill 以及程式碼。

## 讀書會管理工具（bookclub）

道館一的作品，程式碼與測試計畫都在 [`道館一/`](道館一/) 資料夾。用 Python 寫的命令列工具，資料存成 JSON 檔。

```bash
cd 道館一
virtualenv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/pytest            # 跑測試

.venv/bin/bookclub init 週三讀書會   # 建立讀書會
.venv/bin/bookclub add 小明          # 新增成員（離開過的人會重新加入）
.venv/bin/bookclub remove 小明       # 移除成員（保留紀錄，標記為已離開）
.venv/bin/bookclub list              # 列出目前成員
.venv/bin/bookclub list --all        # 連已離開的成員一起列出

.venv/bin/bookclub schedule 第3章 --at "2026-12-16 20:00"  # 排定一場
.venv/bin/bookclub schedule 第4章    # 不給時間：排在最晚一場的一週後、同一時間
.venv/bin/bookclub schedule 第5章 --place "星巴克 2 樓"  # 指定地點（不給就沿用最晚一場的地點）
.venv/bin/bookclub next              # 查下一場的時間和章節
.venv/bin/bookclub sessions          # 列出接下來的場次（--all 連已結束、已取消的一起列）
.venv/bin/bookclub reschedule 1 --at "2026-12-17 20:00"  # 第 1 場改時間
.venv/bin/bookclub reschedule 1 --place "線上 https://meet.google.com/..."  # 只改地點
.venv/bin/bookclub cancel 2          # 取消第 2 場（保留紀錄）
```

成員要自己查場次時，把資料檔放在大家都讀得到的地方（例如雲端同步資料夾），再用 `--data` 或 `BOOKCLUB_DATA` 指過去。

資料檔預設是目前目錄的 `bookclub.json`，可用 `--data <路徑>` 或環境變數 `BOOKCLUB_DATA` 指定。
