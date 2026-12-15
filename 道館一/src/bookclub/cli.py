"""命令列介面：bookclub init / add / remove / list。"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date
from pathlib import Path

from . import store
from .club import Club, ClubError

DEFAULT_DATA = "bookclub.json"


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="bookclub", description="讀書會管理工具")
    p.add_argument(
        "--data",
        type=Path,
        default=Path(os.environ.get("BOOKCLUB_DATA", DEFAULT_DATA)),
        help=f"資料檔路徑（預設：環境變數 BOOKCLUB_DATA，或 ./{DEFAULT_DATA}）",
    )
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("init", help="建立讀書會")
    s.add_argument("name", help="讀書會名稱")

    s = sub.add_parser("add", help="新增成員（離開過的人會重新加入）")
    s.add_argument("name", help="成員名字")

    s = sub.add_parser("remove", help="移除成員（保留紀錄，標記為已離開）")
    s.add_argument("name", help="成員名字")

    s = sub.add_parser("list", help="列出目前成員")
    s.add_argument("--all", action="store_true", help="連已離開的成員一起列出")
    return p


def _list(club: Club, show_all: bool) -> None:
    active = club.active_members()
    print(f"{club.name}：目前 {len(active)} 人")
    for m in active:
        print(f"  {m.name}（{m.last_joined.isoformat()} 加入）")
    if show_all:
        left = [m for m in club.members if not m.active]
        if left:
            print("已離開：")
            for m in left:
                print(f"  {m.name}（{m.periods[-1].left.isoformat()} 離開）")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    path: Path = args.data
    today = date.today()
    try:
        if args.command == "init":
            if path.exists():
                raise ClubError(f"資料檔 {path} 已經存在，不會覆蓋。")
            store.save(Club(name=args.name.strip()), path)
            print(f"已建立讀書會「{args.name.strip()}」，資料存在 {path}")
            return 0

        club = store.load(path)
        if args.command == "add":
            rejoined = club.add_member(args.name, today)
            store.save(club, path)
            verb = "歡迎回來" if rejoined else "已加入"
            print(f"{verb}：{args.name.strip()}")
        elif args.command == "remove":
            club.remove_member(args.name, today)
            store.save(club, path)
            print(f"已標記離開：{args.name.strip()}")
        elif args.command == "list":
            _list(club, args.all)
        return 0
    except ClubError as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
