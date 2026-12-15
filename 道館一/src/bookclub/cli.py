"""命令列介面：成員（init / add / remove / list）與場次（schedule / next / sessions / reschedule / cancel）。"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

from . import store
from .club import Club, ClubError, Session

DEFAULT_DATA = "bookclub.json"
TIME_FORMAT = "%Y-%m-%d %H:%M"
WEEKDAYS = "一二三四五六日"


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

    at_help = "日期時間，格式 YYYY-MM-DD HH:MM，例如 \"2026-12-23 20:00\""
    s = sub.add_parser("schedule", help="排定一場讀書會")
    s.add_argument("chapter", help="這場要讀的章節，例如 第3章")
    s.add_argument(
        "--at", help=at_help + "。省略時排在最晚一場的一週後、同一時間"
    )
    s.add_argument("--place", help="地點，一行文字或線上連結。省略時沿用最晚一場的地點")

    sub.add_parser("next", help="查下一場的時間和章節")

    s = sub.add_parser("sessions", help="列出接下來的場次")
    s.add_argument("--all", action="store_true", help="連已結束和已取消的場次一起列出")

    s = sub.add_parser("reschedule", help="改某一場的時間或地點")
    s.add_argument("number", type=int, help="場次編號")
    s.add_argument("--at", help=at_help)
    s.add_argument("--place", help="新的地點；給空字串 \"\" 代表清除")

    s = sub.add_parser("cancel", help="取消某一場")
    s.add_argument("number", type=int, help="場次編號")
    return p


def _parse_at(text: str) -> datetime:
    try:
        return datetime.strptime(text.strip(), TIME_FORMAT)
    except ValueError:
        raise ClubError(f"看不懂時間「{text}」，請用 YYYY-MM-DD HH:MM，例如 2026-12-23 20:00。")


def _describe(s: Session) -> str:
    text = f"第 {s.number} 場：{s.start:%Y-%m-%d}（{WEEKDAYS[s.start.weekday()]}）{s.start:%H:%M}，讀 {s.chapter}"
    return text + (f"，地點：{s.place}" if s.place else "")


def _sessions(club: Club, now: datetime, show_all: bool) -> None:
    shown = (
        sorted(club.sessions, key=lambda s: s.start)
        if show_all
        else club.upcoming_sessions(now)
    )
    if not shown:
        print("沒有接下來的場次。")
        return
    for s in shown:
        note = "（已取消）" if s.cancelled else "（已結束）" if s.start <= now else ""
        print(_describe(s) + note)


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
    now = datetime.now().replace(second=0, microsecond=0)
    today = now.date()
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
        elif args.command == "schedule":
            start = (
                _parse_at(args.at) if args.at else club.default_next_start(now)
            )
            session = club.schedule(args.chapter, start, now, place=args.place)
            store.save(club, path)
            print("已排定" + _describe(session))
        elif args.command == "next":
            session = club.next_session(now)
            if session is None:
                print("還沒有排定下一場。")
            else:
                print("下一場是" + _describe(session))
        elif args.command == "sessions":
            _sessions(club, now, args.all)
        elif args.command == "reschedule":
            session = club.reschedule(
                args.number,
                _parse_at(args.at) if args.at else None,
                now=now,
                place=args.place,
            )
            store.save(club, path)
            print("已更新，" + _describe(session))
        elif args.command == "cancel":
            session = club.cancel(args.number)
            store.save(club, path)
            print("已取消" + _describe(session))
        return 0
    except ClubError as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
