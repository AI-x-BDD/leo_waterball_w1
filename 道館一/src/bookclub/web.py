"""本機網頁介面。所有人在主辦人這台電腦的瀏覽器上操作。"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from typing import Callable

from flask import Flask, render_template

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
    app.jinja_env.filters["when"] = _when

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
        )

    return app


def main() -> None:
    data = Path(os.environ.get("BOOKCLUB_DATA", DEFAULT_DATA))
    # 只聽本機，同一個網路上的其他裝置連不進來
    create_app(data).run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
