"""讀書會與成員的領域邏輯。不碰檔案，也不碰命令列。"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date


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

    @property
    def active(self) -> bool:
        return bool(self.periods) and self.periods[-1].left is None

    @property
    def last_joined(self) -> date:
        return self.periods[-1].joined


@dataclass
class Club:
    name: str
    members: list[Member] = field(default_factory=list)

    def find(self, name: str) -> Member | None:
        name = name.strip()
        return next((m for m in self.members if m.name == name), None)

    def add_member(self, name: str, today: date) -> bool:
        """加入成員。回傳 True 代表是離開後重新加入。"""
        name = name.strip()
        if not name:
            raise ClubError("名字不能是空白。")
        member = self.find(name)
        if member is None:
            self.members.append(Member(name, [Period(joined=today)]))
            return False
        if member.active:
            raise ClubError(f"「{name}」已經是成員了。")
        member.periods.append(Period(joined=today))
        return True

    def remove_member(self, name: str, today: date) -> None:
        name = name.strip()
        member = self.find(name)
        if member is None:
            raise ClubError(f"找不到成員「{name}」。")
        if not member.active:
            raise ClubError(f"「{name}」已經離開了。")
        member.periods[-1].left = today

    def active_members(self) -> list[Member]:
        return sorted(
            (m for m in self.members if m.active), key=lambda m: m.last_joined
        )

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "members": [
                {
                    "name": m.name,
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
        }

    @classmethod
    def from_dict(cls, data: dict) -> Club:
        return cls(
            name=data["name"],
            members=[
                Member(
                    name=m["name"],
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
        )
