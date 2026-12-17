"""會前提醒：組出給每位成員的信，並透過 SMTP 寄出。"""

from __future__ import annotations

import os
import smtplib
from collections.abc import Callable, Mapping
from datetime import datetime
from email.message import EmailMessage

from .club import Club, Member, Session

WEEKDAYS = "一二三四五六日"

# 寄一批信，回傳寄不出去的 [(收件人, 原因)]
Sender = Callable[[list[EmailMessage]], list[tuple[str, str]]]


def when(start: datetime) -> str:
    return f"{start:%Y-%m-%d}（{WEEKDAYS[start.weekday()]}）{start:%H:%M}"


def compose(club: Club, session: Session, member: Member, status: str) -> EmailMessage:
    """status 是 PROGRESS 的鍵或 unreported；不是 done 的人多一段提醒先讀完。"""
    lines = [
        f"{member.name} 你好：",
        "",
        f"{club.name} 第 {session.number} 場快到了，別忘了：",
        "",
        f"時間：{when(session.start)}",
        f"章節：{session.chapter}",
    ]
    if session.place:
        lines.append(f"地點：{session.place}")
    if status != "done":
        lines.append("")
        if status == "unreported":
            lines.append("主辦人還沒收到你的閱讀進度。")
        else:
            label = "讀了一部分" if status == "partial" else "還沒開始"
            lines.append(f"你上次回報的閱讀進度是「{label}」。")
        lines.append(f"請在開會前先讀完 {session.chapter}，讀完了也跟主辦人說一聲。")
    lines += ["", "這封信由讀書會管理工具寄出。"]

    msg = EmailMessage()
    msg["To"] = member.email
    msg["Subject"] = f"【{club.name}】第 {session.number} 場：{when(session.start)}，讀 {session.chapter}"
    msg.set_content("\n".join(lines))
    return msg


def smtp_sender(
    host: str, port: int, user: str, password: str, from_addr: str
) -> Sender:
    def send(messages: list[EmailMessage]) -> list[tuple[str, str]]:
        failed = []
        # 465 是一開始就加密；其他埠（通常 587）連上後再用 STARTTLS 加密
        if port == 465:
            server = smtplib.SMTP_SSL(host, port, timeout=20)
        else:
            server = smtplib.SMTP(host, port, timeout=20)
            server.starttls()
        with server:
            server.login(user, password)
            for msg in messages:
                msg["From"] = from_addr
                try:
                    server.send_message(msg)
                except smtplib.SMTPException as exc:
                    failed.append((msg["To"], str(exc)))
        return failed

    return send


def sender_from_env(env: Mapping[str, str] = os.environ) -> Sender | None:
    """沒設定 BOOKCLUB_SMTP_HOST 就回傳 None，代表還不能寄信。"""
    host = env.get("BOOKCLUB_SMTP_HOST", "").strip()
    if not host:
        return None
    user = env.get("BOOKCLUB_SMTP_USER", "")
    return smtp_sender(
        host=host,
        port=int(env.get("BOOKCLUB_SMTP_PORT", "587")),
        user=user,
        password=env.get("BOOKCLUB_SMTP_PASSWORD", ""),
        from_addr=env.get("BOOKCLUB_MAIL_FROM", "") or user,
    )
