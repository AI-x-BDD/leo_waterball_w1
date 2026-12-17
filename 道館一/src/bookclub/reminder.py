"""會前提醒：準備好主辦人可以直接複製去寄的收件人、主旨和訊息。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .club import Club

WEEKDAYS = "一二三四五六日"


def when(start: datetime) -> str:
    return f"{start:%Y-%m-%d}（{WEEKDAYS[start.weekday()]}）{start:%H:%M}"


@dataclass
class Reminder:
    emails: str  # 目前成員的 email，用「; 」隔開，可以直接貼到收件人欄
    missing: list[str]  # 沒有 email 的成員，要另外通知
    unfinished: int  # 還沒讀完（讀了一部分、還沒開始、沒回報）的人數
    subject: str
    body: str


def prepare(club: Club, number: int, now: datetime) -> Reminder:
    """訊息寄給所有人，不點名誰沒讀完，只提醒還沒讀完的人先讀。"""
    targets = club.reminder_targets(number, now)
    session = next(s for s in club.sessions if s.number == number)
    lines = [
        "各位好：",
        "",
        f"{club.name} 第 {session.number} 場快到了，別忘了：",
        "",
        f"時間：{when(session.start)}",
        f"章節：{session.chapter}",
    ]
    if session.place:
        lines.append(f"地點：{session.place}")
    lines += [
        "",
        f"還沒讀完的朋友，記得開會前先讀完 {session.chapter}；讀完了也跟我說一聲，我好登記進度。",
        "",
        "另外，開會前請回我一個想討論的問題，我會整理好發給大家。不知道從哪裡問起，可以試試：",
        "・哪一段最有共鳴，或最讓你意外？",
        "・有沒有不同意作者的地方？",
        "・如果能問作者一個問題，你會問什麼？",
        "只讀了一部分也沒關係，就問你讀到的那部分。",
    ]
    return Reminder(
        emails="; ".join(m.email for m, _ in targets if m.email),
        missing=[m.name for m, _ in targets if not m.email],
        unfinished=sum(1 for _, status in targets if status != "done"),
        subject=f"【{club.name}】第 {session.number} 場：{when(session.start)}，讀 {session.chapter}",
        body="\n".join(lines),
    )
