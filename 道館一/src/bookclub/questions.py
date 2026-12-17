"""討論問題：整理成主辦人可以直接複製、會前發給大家的清單。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .club import Club
from .reminder import when


@dataclass
class QuestionList:
    asked: list[str]  # 已交問題的目前成員，依加入順序
    missing: list[str]  # 還沒交的目前成員；只給主辦人看，不放進清單
    text: str


def question_list(club: Club, number: int, now: datetime) -> QuestionList:
    """清單附上提問人的名字，討論時可以請他先說；沒交的人不點名。"""
    targets = club.reminder_targets(number, now)  # 順便擋掉已開始或已取消的場次
    session = next(s for s in club.sessions if s.number == number)
    asked = [m.name for m, _ in targets if m.name in session.questions]
    lines = [
        f"{club.name} 第 {session.number} 場（{when(session.start)}，讀 {session.chapter}）想討論的問題：",
        "",
    ]
    if asked:
        lines += [f"{i}. {name}：{session.questions[name]}" for i, name in enumerate(asked, 1)]
    else:
        lines.append("還沒有人交問題。")
    lines += ["", "還沒交問題的朋友，到場前想到也可以傳給我，我再補上。"]
    return QuestionList(
        asked=asked,
        missing=[m.name for m, _ in targets if m.name not in session.questions],
        text="\n".join(lines),
    )
