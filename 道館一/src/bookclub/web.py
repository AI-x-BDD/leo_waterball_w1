"""本機網頁介面。所有人在主辦人這台電腦的瀏覽器上操作。"""

from __future__ import annotations

import os
import secrets
import threading
from datetime import datetime
from pathlib import Path
from typing import Callable

from flask import Flask, abort, flash, redirect, render_template, request, url_for

from . import store
from .club import ClubError

DEFAULT_DATA = "bookclub.json"
WEEKDAYS = "一二三四五六日"


def _when(start: datetime) -> str:
    return f"{start:%Y-%m-%d}（{WEEKDAYS[start.weekday()]}）{start:%H:%M}"


def create_app(
    data: Path, now: Callable[[], datetime] = datetime.now
) -> Flask:
    app = Flask(__name__)
    # 訊息提示需要 session；只在本機用，每次啟動產生新的即可
    app.secret_key = secrets.token_hex(32)
    app.jinja_env.filters["when"] = _when
    # 讀檔、修改、存檔要一次做完，避免兩個請求同時寫入互相覆蓋
    lock = threading.Lock()

    @app.get("/")
    def home():
        if not data.exists():
            return render_template("no_club.html")
        try:
            club = store.load(data)
        except ClubError as exc:
            return render_template("error.html", message=str(exc)), 500
        upcoming = club.upcoming_sessions(now())
        return render_template(
            "home.html",
            club=club,
            next_session=upcoming[0] if upcoming else None,
            later=upcoming[1:],
            members=club.active_members(),
        )

    def change(apply: Callable, success: Callable[..., str]):
        """讀檔 → 修改 → 存檔，包在鎖裡；結果用訊息提示，再轉回首頁。"""
        try:
            with lock:
                if not data.exists():
                    raise ClubError("還沒有建立讀書會，請主辦人先建立。")
                club = store.load(data)
                result = apply(club)
                store.save(club, data)
            flash(success(result), "ok")
        except ClubError as exc:
            flash(str(exc), "error")
        return redirect(url_for("home"), code=303)

    @app.post("/join")
    def join():
        name = request.form.get("name", "")
        return change(
            lambda club: club.add_member(name, now().date()),
            lambda rejoined: f"{'歡迎回來' if rejoined else '已加入'}：{name.strip()}",
        )

    @app.post("/sessions/<int:number>/<action>")
    def rsvp(number: int, action: str):
        if action not in ("register", "unregister"):
            abort(404)
        name = request.form.get("name", "")
        if action == "register":
            return change(
                lambda club: club.register(number, name, now()),
                lambda _: f"{name.strip()} 已報名第 {number} 場",
            )
        return change(
            lambda club: club.unregister(number, name, now()),
            lambda _: f"{name.strip()} 已取消報名第 {number} 場",
        )

    return app


def main() -> None:
    data = Path(os.environ.get("BOOKCLUB_DATA", DEFAULT_DATA))
    # 只聽本機，同一個網路上的其他裝置連不進來
    create_app(data).run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
