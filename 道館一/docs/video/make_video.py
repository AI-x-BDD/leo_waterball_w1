"""產生道館一的一分鐘介紹影片。

流程：用 Pillow 畫投影片 → 用 edge-tts 產生每張投影片的旁白 →
用 imageio-ffmpeg 附的 ffmpeg 把每張投影片配上旁白，再接成一支 mp4。
同時把旁白與實際秒數寫成 script.md。

在 repo 根目錄執行：
    道館一/.venv/bin/pip install pillow edge-tts imageio-ffmpeg
    道館一/.venv/bin/python 道館一/docs/video/make_video.py

注意：edge-tts 會把旁白文字送到 Microsoft 的語音合成服務。
"""

import asyncio
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).resolve().parent
VIDEO = OUT_DIR / "gym1-intro.mp4"
SCRIPT = OUT_DIR / "script.md"
VOICE = "zh-TW-HsiaoChenNeural"
RATE = "+18%"
PAUSE = 0.5  # 每張投影片旁白結束後多停的秒數

W, H = 1920, 1080
BG = (24, 28, 38)
FG = (236, 239, 244)
MUTED = (150, 160, 178)
ACCENT = (255, 184, 76)
GOOD = (120, 200, 140)
BAD = (240, 120, 110)

FONT_DIRS = [Path("/mnt/c/Windows/Fonts"), Path("C:/Windows/Fonts"), Path("/usr/share/fonts")]
REGULAR = ["msjh.ttc", "NotoSansTC-VF.ttf", "NotoSansCJK-Regular.ttc"]
BOLD = ["msjhbd.ttc", "NotoSansTC-VF.ttf", "NotoSansCJK-Bold.ttc"]
MONO = ["consola.ttf", "DejaVuSansMono.ttf"]


def find_font(names):
    for d in FONT_DIRS:
        for n in names:
            hits = list(d.rglob(n)) if d.exists() else []
            if hits:
                return str(hits[0])
    sys.exit(f"找不到字型：{names}")


F_REG, F_BOLD, F_MONO = find_font(REGULAR), find_font(BOLD), find_font(MONO)


def font(path, size):
    return ImageFont.truetype(path, size)


# 每張投影片：標題、內容行（文字, 顏色, 字型種類）、旁白
SLIDES = [
    {
        "title": "道館一",
        "subtitle": "用三支 skill 開發讀書會管理工具",
        "lines": [
            ("double-diamond-principle　雙鑽石", FG, "reg"),
            ("git-conventional-commit　慣例式提交", FG, "reg"),
            ("trunk-based-development　主幹式開發", FG, "reg"),
        ],
        "narration": "道館一：我用雙鑽石、慣例式提交、主幹式開發三支 skill，從零做出一個讀書會管理工具。",
    },
    {
        "title": "三支 skill 怎麼一起用",
        "lines": [
            ("每一輪：依序啟用三支 skill → 貼上需求", MUTED, "reg"),
            ("1. 雙鑽石：先問問題、收斂範圍、提出多種做法", FG, "reg"),
            ("2. 測試先行：先看到紅燈，再實作到綠燈", FG, "reg"),
            ("3. 慣例式提交：拆 commit、驗證格式、請我確認", FG, "reg"),
            ("4. 主幹式開發：整合前跑完測試，再 push 到 main", FG, "reg"),
        ],
        "narration": "每一輪先啟用三支 skill：雙鑽石讓 agent 先問問題、收斂範圍；測試先行實作；慣例式提交拆 commit、驗證格式；主幹式開發要求跑完測試再 push。",
    },
    {
        "title": "實際結果",
        "subtitle": "7 個功能　42 個符合規範的 commit　199 tests passed",
        "lines": [
            ("b61d923 feat(web): 排場次的章節提示改成可填範圍", GOOD, "mono"),
            ("64b10d3 feat(web): 新增出席與閱讀進度統計頁", GOOD, "mono"),
            ("d515a10 feat(web): 主辦人可以在場次開始後點名", GOOD, "mono"),
            ("ddef5da feat(web): 主辦人可以登記成員會前想討論的問題", GOOD, "mono"),
            ("5f910f9 feat(web)!: 會前提醒改成在管理頁複製訊息", GOOD, "mono"),
            ("bad54a8 feat(web): 主辦人可以在管理頁登記閱讀進度", GOOD, "mono"),
            ("d629812 feat(sessions): 新增場次排程與查詢下一場", GOOD, "mono"),
            ("97ebbbd feat(members): 新增讀書會與成員管理指令", GOOD, "mono"),
        ],
        "narration": "結果是七個功能、四十二個符合規範的 commit，每一輪結束時 main 都能執行，最後一百九十九個測試全過。",
    },
    {
        "title": "觀察：哪些沒做到",
        "lines": [
            ("最大發現：從頭到尾沒開過 branch，全部直接 commit 到 main", ACCENT, "bold"),
            ("　也沒說明為什麼選直推 trunk；寄 email 的大改動沒用 feature flag", FG, "reg"),
            ("慣例式提交：commit 前常沒給我確認完整訊息（F1、F4、F7）", BAD, "reg"),
            ("雙鑽石：沒逐階段停下確認，也沒去問真正的成員", BAD, "reg"),
            ("有做到：格式全對、會拆 commit、先問問題、push 前跑測試", GOOD, "reg"),
        ],
        "narration": "最大的發現是：agent 從沒開過 branch，也沒說明為什麼直推 trunk，大改動也沒用 feature flag。另外 commit 前常沒給我確認完整訊息；雙鑽石沒有逐階段確認，也沒去問真正的成員。",
    },
    {
        "title": "優化空間",
        "lines": [
            ("主幹式開發：開工前寫下風格與理由，預設開短命 branch 並在本輪合回", FG, "reg"),
            ("慣例式提交：完整訊息 → 驗證 → 確認 → commit，不可跳過", FG, "reg"),
            ("雙鑽石：每個階段停下確認，附「去問成員」的問題範本", FG, "reg"),
            ("完整報告：道館一/docs/observations.md", MUTED, "reg"),
        ],
        "narration": "優化方向：主幹式開發開工前先選定風格、預設開短命 branch；慣例式提交的確認流程不能跳過；雙鑽石每個階段都要停下確認。",
    },
]


def draw_slide(slide, index, path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 24, H], fill=ACCENT)
    d.text((140, 110), slide["title"], font=font(F_BOLD, 96), fill=FG)
    y = 270
    if "subtitle" in slide:
        d.text((140, y), slide["subtitle"], font=font(F_REG, 52), fill=ACCENT)
        y += 120
    kinds = {"reg": (F_REG, 46), "bold": (F_BOLD, 48), "mono": (F_REG, 38)}
    for text, color, kind in slide["lines"]:
        path_, size = kinds[kind]
        d.text((140, y), text, font=font(path_, size), fill=color)
        y += int(size * 1.75)
    d.text((W - 260, H - 90), f"{index + 1} / {len(SLIDES)}", font=font(F_REG, 36), fill=MUTED)
    img.save(path)


async def tts(text, path):
    await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(path))


def duration(ffmpeg, path):
    err = subprocess.run([ffmpeg, "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def main():
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        segments, timings, t = [], [], 0.0
        for i, slide in enumerate(SLIDES):
            png, mp3, seg = tmp / f"{i}.png", tmp / f"{i}.mp3", tmp / f"{i}.mp4"
            draw_slide(slide, i, png)
            asyncio.run(tts(slide["narration"], mp3))
            subprocess.run(
                [ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(png),
                 "-i", str(mp3), "-af", f"apad=pad_dur={PAUSE}", "-c:v", "libx264", "-tune", "stillimage",
                 "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000", "-shortest", str(seg)],
                check=True,
            )
            length = duration(ffmpeg, seg)
            timings.append((t, t + length))
            t += length
            segments.append(seg)
            if i == 0:
                (OUT_DIR / "preview").mkdir(exist_ok=True)
            img_copy = OUT_DIR / "preview" / f"slide-{i + 1}.png"
            img_copy.write_bytes(png.read_bytes())
        listing = tmp / "list.txt"
        listing.write_text("".join(f"file '{s}'\n" for s in segments))
        subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing),
                        "-c", "copy", str(VIDEO)], check=True)
    total = duration(ffmpeg, VIDEO)
    write_script(timings, total)
    print(f"{VIDEO.name}: {total:.1f} 秒")


def write_script(timings, total):
    rows = [
        "# 一分鐘介紹影片：旁白腳本",
        "",
        f"影片：[gym1-intro.mp4](gym1-intro.mp4)，全長約 {total:.0f} 秒。投影片畫面在 [preview/](preview/)。",
        "",
        "這份檔案由 `make_video.py` 產生，改旁白請改 `make_video.py` 的 `SLIDES` 後重跑。",
        "",
        "| 時間 | 畫面 | 旁白 |",
        "|---|---|---|",
    ]
    for (start, end), slide in zip(timings, SLIDES):
        rows.append(f"| {start:.0f}–{end:.0f}s | {slide['title']} | {slide['narration']} |")
    SCRIPT.write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
