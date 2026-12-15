"""把讀書會存成 JSON 檔。"""

from __future__ import annotations

import json
import os
from pathlib import Path

from .club import Club, ClubError


def load(path: Path) -> Club:
    if not path.exists():
        raise ClubError(
            f"找不到資料檔 {path}。請先執行 `bookclub init <讀書會名稱>` 建立讀書會。"
        )
    try:
        return Club.from_dict(json.loads(path.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError) as exc:
        raise ClubError(f"無法讀取資料檔 {path}：{exc}") from exc


def save(club: Club, path: Path) -> None:
    """先寫暫存檔再替換，寫到一半中斷也不會弄壞原本的資料。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(
        json.dumps(club.to_dict(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(tmp, path)
