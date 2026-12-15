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
```

資料檔預設是目前目錄的 `bookclub.json`，可用 `--data <路徑>` 或環境變數 `BOOKCLUB_DATA` 指定。
