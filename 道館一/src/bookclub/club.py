"""讀書會、成員與場次的領域邏輯。不碰檔案，也不碰網頁。"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta


CYCLE = timedelta(weeks=1)

# 閱讀進度只分三種，好填也好比較；沒填代表還沒回報
PROGRESS = {"done": "讀完", "partial": "讀了一部分", "not_started": "還沒開始"}

# 只擋明顯打錯的格式；地址到底收不收得到，要寄了才知道
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")


class ClubError(Exception):
    """使用者操作不合法時拋出，訊息可直接顯示給使用者。"""


@dataclass
class Period:
    """一段在讀書會的期間。left 為 None 代表目前仍在。"""

    joined: date
    left: date | None = None


@dataclass
class Member:
    name: str
    periods: list[Period] = field(default_factory=list)
    # 會前提醒寄到這裡；舊資料檔和沒填的人沒有
    email: str | None = None

    @property
    def active(self) -> bool:
        return bool(self.periods) and self.periods[-1].left is None

    @property
    def last_joined(self) -> date:
        return self.periods[-1].joined

    def period_on(self, day: date) -> Period | None:
        """day 那天所在的期間。離開那天不算，因為離開時會清掉當天之後的報名。"""
        return next(
            (p for p in self.periods if p.joined <= day and (p.left is None or day < p.left)),
            None,
        )


@dataclass
class Session:
    """一場讀書會。number 是排定時給的編號，之後不會變。"""

    number: int
    start: datetime
    chapter: str
    cancelled: bool = False
    place: str | None = None
    attendees: list[str] = field(default_factory=list)
    # 成員名字 → PROGRESS 的鍵；由主辦人依成員傳來的訊息代填
    progress: dict[str, str] = field(default_factory=dict)
    # 成員名字 → 會前想討論的問題，每人一題；由主辦人依成員傳來的訊息代填
    questions: dict[str, str] = field(default_factory=dict)
    # 會後點名：實際到場的成員名字；None 代表還沒點名
    present: list[str] | None = None


@dataclass
class Club:
    name: str
    members: list[Member] = field(default_factory=list)
    sessions: list[Session] = field(default_factory=list)
    # 主辦人密碼的雜湊值（不是密碼本身）；CLI 建立的舊資料檔沒有
    admin_password_hash: str | None = None

    def find(self, name: str) -> Member | None:
        name = name.strip()
        return next((m for m in self.members if m.name == name), None)

    def add_member(self, name: str, today: date, email: str | None = None) -> bool:
        """加入成員。回傳 True 代表是離開後重新加入。
        重新加入時沒給 email 就沿用以前的。"""
        name = name.strip()
        if not name:
            raise ClubError("名字不能是空白。")
        email = _check_email(email) if email is not None else None
        member = self.find(name)
        if member is None:
            self.members.append(Member(name, [Period(joined=today)], email=email))
            return False
        if member.active:
            raise ClubError(f"「{name}」已經是成員了。")
        member.periods.append(Period(joined=today))
        if email:
            member.email = email
        return True

    def set_email(self, name: str, email: str) -> Member:
        """目前的成員補填或更新 email。"""
        name = name.strip()
        member = self.find(name)
        if member is None or not member.active:
            raise ClubError(f"「{name}」不是目前的成員，請先加入讀書會。")
        member.email = _check_email(email)
        return member

    def remove_member(
        self, name: str, today: date, now: datetime | None = None
    ) -> None:
        """標記離開。給了 now 時，順便清掉此人在之後場次的報名。"""
        name = name.strip()
        member = self.find(name)
        if member is None:
            raise ClubError(f"找不到成員「{name}」。")
        if not member.active:
            raise ClubError(f"「{name}」已經離開了。")
        member.periods[-1].left = today
        if now is not None:
            for s in self.sessions:
                if s.start > now:
                    if name in s.attendees:
                        s.attendees.remove(name)
                    s.progress.pop(name, None)
                    s.questions.pop(name, None)

    def active_members(self) -> list[Member]:
        return sorted(
            (m for m in self.members if m.active), key=lambda m: m.last_joined
        )

    def _session(self, number: int) -> Session:
        session = next((s for s in self.sessions if s.number == number), None)
        if session is None:
            raise ClubError(f"找不到第 {number} 場。")
        if session.cancelled:
            raise ClubError(f"第 {number} 場已經取消了。")
        return session

    def _check_slot(self, start: datetime, now: datetime, ignore: Session | None = None) -> None:
        if start <= now:
            raise ClubError(f"{start:%Y-%m-%d %H:%M} 已經過了。")
        for s in self.sessions:
            if s is not ignore and not s.cancelled and s.start == start:
                raise ClubError(f"{start:%Y-%m-%d %H:%M} 已經有第 {s.number} 場了。")

    def schedule(
        self, chapter: str, start: datetime, now: datetime, place: str | None = None
    ) -> Session:
        """place 為 None 時沿用最晚一場的地點；給空字串代表不寫地點。"""
        chapter = chapter.strip()
        if not chapter:
            raise ClubError("章節不能是空白。")
        self._check_slot(start, now)
        if place is None and self.sessions:
            place = max(self.sessions, key=lambda s: s.start).place
        number = max((s.number for s in self.sessions), default=0) + 1
        session = Session(number, start, chapter, place=_clean(place))
        self.sessions.append(session)
        return session

    def reschedule(
        self,
        number: int,
        start: datetime | None = None,
        *,
        now: datetime,
        place: str | None = None,
    ) -> Session:
        """改時間、地點或兩者；沒給的那項維持原樣。"""
        if start is None and place is None:
            raise ClubError("請指定要改的時間或地點。")
        session = self._session(number)
        if start is not None:
            self._check_slot(start, now, ignore=session)
            session.start = start
        if place is not None:
            session.place = _clean(place)
        return session

    def cancel(self, number: int) -> Session:
        session = self._session(number)
        session.cancelled = True
        return session

    def _open_session(self, number: int, now: datetime) -> Session:
        """還能報名或取消報名的場次：存在、沒取消、還沒開始。"""
        session = self._session(number)
        if session.start <= now:
            raise ClubError(f"第 {number} 場已經開始了，不能再更改報名。")
        return session

    def register(self, number: int, name: str, now: datetime) -> Session:
        name = name.strip()
        session = self._open_session(number, now)
        member = self.find(name)
        if member is None or not member.active:
            raise ClubError(f"「{name}」不是目前的成員，請先加入讀書會。")
        if name in session.attendees:
            raise ClubError(f"「{name}」已經報名第 {number} 場了。")
        session.attendees.append(name)
        return session

    def unregister(self, number: int, name: str, now: datetime) -> Session:
        name = name.strip()
        session = self._open_session(number, now)
        if name not in session.attendees:
            raise ClubError(f"「{name}」沒有報名第 {number} 場。")
        session.attendees.remove(name)
        return session

    def record_progress(
        self, number: int, entries: dict[str, str], now: datetime
    ) -> Session:
        """一次登記多位成員的閱讀進度；狀態給空字串代表改回未回報。
        有任何一筆不合法就整批不改。"""
        session = self._open_session(number, now)
        cleaned = {}
        for name, status in entries.items():
            name = name.strip()
            member = self.find(name)
            if member is None or not member.active:
                raise ClubError(f"「{name}」不是目前的成員。")
            if status and status not in PROGRESS:
                raise ClubError(f"不認得的閱讀進度：{status}")
            cleaned[name] = status
        for name, status in cleaned.items():
            if status:
                session.progress[name] = status
            else:
                session.progress.pop(name, None)
        return session

    def record_questions(
        self, number: int, entries: dict[str, str], now: datetime
    ) -> Session:
        """一次登記多位成員的討論問題，每人一題，新的取代舊的；空白代表清掉。
        有任何一筆不合法就整批不改。"""
        session = self._open_session(number, now)
        cleaned = {}
        for name, question in entries.items():
            name = name.strip()
            member = self.find(name)
            if member is None or not member.active:
                raise ClubError(f"「{name}」不是目前的成員。")
            cleaned[name] = (question or "").strip()
        for name, question in cleaned.items():
            if question:
                session.questions[name] = question
            else:
                session.questions.pop(name, None)
        return session

    def members_on(self, day: date) -> list[Member]:
        """day 那天在讀書會裡的成員，依那段期間的加入日期排序。"""
        found = [(m.period_on(day), m) for m in self.members]
        return [m for p, m in sorted(
            ((p, m) for p, m in found if p is not None), key=lambda pm: pm[0].joined
        )]

    def past_sessions(self, now: datetime) -> list[Session]:
        """已經開始、沒有取消的場次，最近的在前。"""
        return sorted(
            (s for s in self.sessions if not s.cancelled and s.start <= now),
            key=lambda s: s.start,
            reverse=True,
        )

    def record_attendance(
        self, number: int, names: list[str], now: datetime
    ) -> Session:
        """會後點名：names 是實際到場的人，整份取代之前的紀錄。
        只能點那一天在讀書會裡的成員；有任何一個不合法就整批不改。"""
        session = self._session(number)
        if session.start > now:
            raise ClubError(f"第 {number} 場還沒開始，結束後再點名。")
        allowed = {m.name for m in self.members_on(session.start.date())}
        present = []
        for name in names:
            name = name.strip()
            if name not in allowed:
                raise ClubError(f"「{name}」那天不是讀書會的成員。")
            if name not in present:
                present.append(name)
        session.present = present
        return session

    def progress_report(self, session: Session) -> dict[str, list[str]]:
        """目前成員依閱讀進度分組，另外列出還沒回報的人。"""
        report: dict[str, list[str]] = {key: [] for key in PROGRESS}
        report["unreported"] = []
        for m in self.active_members():
            report[session.progress.get(m.name, "unreported")].append(m.name)
        return report

    def reminder_targets(
        self, number: int, now: datetime
    ) -> list[tuple[Member, str]]:
        """這一場要提醒的人：所有目前的成員，附上閱讀進度（沒回報是 unreported）。"""
        session = self._open_session(number, now)
        return [
            (m, session.progress.get(m.name, "unreported"))
            for m in self.active_members()
        ]

    def upcoming_sessions(self, now: datetime) -> list[Session]:
        """還沒開始、也沒取消的場次，依時間排序。"""
        return sorted(
            (s for s in self.sessions if not s.cancelled and s.start > now),
            key=lambda s: s.start,
        )

    def default_next_start(self, now: datetime) -> datetime:
        """沒指定時間時的預設：最晚一場（取消的也算佔掉一週）的一週後、同一時間。
        算出來已經過了，就一週一週往後推到未來。"""
        if not self.sessions:
            raise ClubError("還沒有任何場次，第一場請指定日期和時間。")
        start = max(s.start for s in self.sessions) + CYCLE
        while start <= now:
            start += CYCLE
        return start

    def next_session(self, now: datetime) -> Session | None:
        upcoming = self.upcoming_sessions(now)
        return upcoming[0] if upcoming else None

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "admin_password_hash": self.admin_password_hash,
            "members": [
                {
                    "name": m.name,
                    "email": m.email,
                    "periods": [
                        {
                            "joined": p.joined.isoformat(),
                            "left": p.left.isoformat() if p.left else None,
                        }
                        for p in m.periods
                    ],
                }
                for m in self.members
            ],
            "sessions": [
                {
                    "number": s.number,
                    "start": s.start.isoformat(timespec="minutes"),
                    "chapter": s.chapter,
                    "cancelled": s.cancelled,
                    "place": s.place,
                    "attendees": list(s.attendees),
                    "progress": dict(s.progress),
                    "questions": dict(s.questions),
                    "present": list(s.present) if s.present is not None else None,
                }
                for s in self.sessions
            ],
        }

    @classmethod
    def from_dict(cls, data: dict) -> Club:
        return cls(
            name=data["name"],
            admin_password_hash=data.get("admin_password_hash"),
            members=[
                Member(
                    name=m["name"],
                    email=m.get("email"),  # 舊版沒有 email
                    periods=[
                        Period(
                            joined=date.fromisoformat(p["joined"]),
                            left=date.fromisoformat(p["left"]) if p["left"] else None,
                        )
                        for p in m["periods"]
                    ],
                )
                for m in data["members"]
            ],
            sessions=[
                Session(
                    number=s["number"],
                    start=datetime.fromisoformat(s["start"]),
                    chapter=s["chapter"],
                    cancelled=s["cancelled"],
                    place=s.get("place"),  # 舊版資料檔沒有地點
                    attendees=list(s.get("attendees", [])),  # 舊版沒有報名
                    progress=dict(s.get("progress", {})),  # 舊版沒有閱讀進度
                    questions=dict(s.get("questions", {})),  # 舊版沒有討論問題
                    present=s.get("present"),  # 舊版沒有點名
                )
                # 舊版資料檔沒有 sessions 欄位
                for s in data.get("sessions", [])
            ],
        )


def _check_email(email: str) -> str:
    email = email.strip()
    if not EMAIL.fullmatch(email):
        raise ClubError(f"「{email}」看起來不是正確的 email，請再檢查一次。")
    return email


def _clean(text: str | None) -> str | None:
    text = (text or "").strip()
    return text or None
