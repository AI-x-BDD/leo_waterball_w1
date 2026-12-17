"""出席與閱讀進度統計：讓主辦人看出誰常缺席、誰常沒讀完，決定要不要調整節奏。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from .club import Club

# 「讀了一部分」和「還沒開始」都算沒讀完；沒回報不一定是沒讀，另外計數
NOT_FINISHED = {"partial", "not_started"}


@dataclass
class MemberStats:
    name: str
    attendance_sessions: int = 0  # 此人在讀書會期間、已點名的場次
    absent: int = 0
    progress_sessions: int = 0  # 此人在讀書會期間、已開始的場次
    not_finished: int = 0
    unreported: int = 0

    @property
    def absent_rate(self) -> float | None:
        return self.absent / self.attendance_sessions if self.attendance_sessions else None

    @property
    def not_finished_rate(self) -> float | None:
        return self.not_finished / self.progress_sessions if self.progress_sessions else None


@dataclass
class StatsReport:
    sessions: int  # 算進統計的場次：已開始、沒取消
    taken: int  # 其中已點名的場次
    rows: list[MemberStats]


def member_stats(club: Club, now: datetime, last: int | None = None) -> StatsReport:
    """目前成員的出席與閱讀進度統計。last 給數字時只看最近幾場。
    每個人只算自己在讀書會期間的場次；沒點名的場次不算進缺席。"""
    sessions = club.past_sessions(now)  # 最近的在前
    if last is not None:
        sessions = sessions[:last]
    rows = []
    for member in club.active_members():
        row = MemberStats(member.name)
        for s in sessions:
            if member.period_on(s.start.date()) is None:
                continue
            row.progress_sessions += 1
            status = s.progress.get(member.name)
            if status is None:
                row.unreported += 1
            elif status in NOT_FINISHED:
                row.not_finished += 1
            if s.present is not None:
                row.attendance_sessions += 1
                if member.name not in s.present:
                    row.absent += 1
        rows.append(row)
    # 缺席率高的在前，再看沒讀完的比例；沒有資料的排最後。sort 是穩定的，同分維持加入順序
    rows.sort(key=lambda r: -(r.not_finished_rate if r.not_finished_rate is not None else -1))
    rows.sort(key=lambda r: -(r.absent_rate if r.absent_rate is not None else -1))
    return StatsReport(
        sessions=len(sessions),
        taken=sum(1 for s in sessions if s.present is not None),
        rows=rows,
    )
