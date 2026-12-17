"""本機網頁介面。所有人在主辦人這台電腦的瀏覽器上操作。"""

from __future__ import annotations

import os
import secrets
import threading
from datetime import datetime, timedelta
from functools import wraps
from pathlib import Path
from typing import Callable

from flask import (
    Flask,
    abort,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from . import store
from .club import PROGRESS, Club, ClubError
from .questions import question_list
from .reminder import prepare
from .reminder import when as _when
from .stats import member_stats

DEFAULT_DATA = "bookclub.json"
# 大家共用一台電腦，主辦人忘了登出時，閒置這麼久就自動登出
LOGIN_TTL = timedelta(minutes=30)
MIN_PASSWORD = 6


def _parse_date_time(date_text: str, time_text: str) -> datetime:
    try:
        return datetime.strptime(f"{date_text.strip()} {time_text.strip()}", "%Y-%m-%d %H:%M")
    except ValueError:
        raise ClubError("請填寫正確的日期和時間。")


def _check_new_password(password: str, confirm: str) -> None:
    if len(password) < MIN_PASSWORD:
        raise ClubError(f"密碼至少要 {MIN_PASSWORD} 個字元。")
    if password != confirm:
        raise ClubError("兩次輸入的密碼不一樣。")


def create_app(
    data: Path, now: Callable[[], datetime] = datetime.now
) -> Flask:
    app = Flask(__name__)
    # 訊息提示需要 session；只在本機用，每次啟動產生新的即可
    app.secret_key = secrets.token_hex(32)
    # 其他網站送來的 POST 不會帶上登入狀態
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.jinja_env.filters["when"] = _when
    # 讀檔、修改、存檔要一次做完，避免兩個請求同時寫入互相覆蓋
    lock = threading.Lock()

    def is_admin() -> bool:
        """登入未逾時就延長期限；逾時則清掉登入狀態。"""
        since = session.get("admin_at")
        if since and now() - datetime.fromisoformat(since) <= LOGIN_TTL:
            session["admin_at"] = now().isoformat()
            return True
        session.pop("admin_at", None)
        return False

    def log_in() -> None:
        session["admin_at"] = now().isoformat()

    def admin_required(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            if not is_admin():
                return redirect(url_for("login"), code=303)
            return view(*args, **kwargs)

        return wrapper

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

    def change(apply: Callable, success: Callable[..., str], back: str = "home"):
        """讀檔 → 修改 → 存檔，包在鎖裡；結果用訊息提示，再轉回 back 頁。"""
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
        return redirect(url_for(back), code=303)

    @app.post("/admin/sessions")
    @admin_required
    def admin_schedule():
        f = request.form
        place = f.get("place", "").strip() or None  # 空白代表沿用最晚一場的地點

        def apply(club):
            if f.get("date", "").strip():
                start = _parse_date_time(f.get("date", ""), f.get("time", ""))
            else:
                start = club.default_next_start(now())
            return club.schedule(f.get("chapter", ""), start, now(), place=place)

        return change(apply, lambda s: f"已排定第 {s.number} 場：{_when(s.start)}，讀 {s.chapter}", "admin")

    @app.post("/admin/sessions/<int:number>/reschedule")
    @admin_required
    def admin_reschedule(number: int):
        f = request.form
        return change(
            lambda club: club.reschedule(
                number,
                _parse_date_time(f.get("date", ""), f.get("time", "")),
                now=now(),
                place=f.get("place", ""),  # 空白代表清除地點
            ),
            lambda s: f"已更新第 {s.number} 場：{_when(s.start)}",
            "admin",
        )

    @app.post("/admin/sessions/<int:number>/cancel")
    @admin_required
    def admin_cancel(number: int):
        return change(lambda club: club.cancel(number), lambda s: f"已取消第 {s.number} 場", "admin")

    @app.post("/admin/sessions/<int:number>/progress")
    @admin_required
    def admin_progress(number: int):
        # 表單欄位名稱是「progress:成員名字」，值是 PROGRESS 的鍵或空字串
        entries = {
            key.removeprefix("progress:"): value
            for key, value in request.form.items()
            if key.startswith("progress:")
        }
        return change(
            lambda club: club.record_progress(number, entries, now()),
            lambda s: f"已更新第 {s.number} 場的閱讀進度",
            "admin",
        )

    @app.post("/admin/sessions/<int:number>/questions")
    @admin_required
    def admin_questions(number: int):
        # 表單欄位名稱是「question:成員名字」，值是問題，空白代表清掉
        entries = {
            key.removeprefix("question:"): value
            for key, value in request.form.items()
            if key.startswith("question:")
        }
        return change(
            lambda club: club.record_questions(number, entries, now()),
            lambda s: f"已更新第 {s.number} 場的討論問題",
            "admin",
        )

    @app.post("/admin/sessions/<int:number>/attendance")
    @admin_required
    def admin_attendance(number: int):
        # 勾選的框都叫「present」，值是成員名字；全部沒勾就是沒有人到
        names = request.form.getlist("present")
        return change(
            lambda club: club.record_attendance(number, names, now()),
            lambda s: f"已更新第 {s.number} 場的出席：到場 {len(s.present)} 人",
            "admin",
        )

    @app.post("/admin/members/remove")
    @admin_required
    def admin_remove_member():
        name = request.form.get("name", "")
        return change(
            lambda club: club.remove_member(name, now().date(), now=now()),
            lambda _: f"已移除：{name.strip()}",
            "admin",
        )

    @app.post("/setup")
    def setup():
        name = request.form.get("name", "").strip()
        try:
            with lock:
                if data.exists():
                    raise ClubError("讀書會已經建立了。")
                if not name:
                    raise ClubError("讀書會名稱不能是空白。")
                password = request.form.get("password", "")
                _check_new_password(password, request.form.get("confirm", ""))
                club = Club(name=name, admin_password_hash=generate_password_hash(password))
                store.save(club, data)
        except ClubError as exc:
            flash(str(exc), "error")
            return redirect(url_for("home"), code=303)
        log_in()
        flash(f"已建立讀書會「{name}」", "ok")
        return redirect(url_for("admin"), code=303)

    @app.route("/admin/login", methods=["GET", "POST"])
    def login():
        if not data.exists():
            return redirect(url_for("home"), code=303)
        try:
            club = store.load(data)
        except ClubError as exc:
            return render_template("error.html", message=str(exc)), 500
        if request.method == "POST":
            hashed = club.admin_password_hash
            if hashed and check_password_hash(hashed, request.form.get("password", "")):
                log_in()
                return redirect(url_for("admin"), code=303)
            flash("密碼不對。", "error")
            return redirect(url_for("login"), code=303)
        return render_template("login.html", club=club)

    @app.post("/admin/password")
    def set_password():
        """只給還沒有密碼的資料檔（CLI 建立的）第一次設定用。"""
        try:
            with lock:
                if not data.exists():
                    raise ClubError("還沒有建立讀書會。")
                club = store.load(data)
                if club.admin_password_hash:
                    raise ClubError("主辦人密碼已經設定過了。")
                password = request.form.get("password", "")
                _check_new_password(password, request.form.get("confirm", ""))
                club.admin_password_hash = generate_password_hash(password)
                store.save(club, data)
        except ClubError as exc:
            flash(str(exc), "error")
            return redirect(url_for("login"), code=303)
        log_in()
        flash("已設定主辦人密碼", "ok")
        return redirect(url_for("admin"), code=303)

    @app.post("/admin/logout")
    def logout():
        session.pop("admin_at", None)
        flash("已登出", "ok")
        return redirect(url_for("home"), code=303)

    @app.get("/admin")
    @admin_required
    def admin():
        try:
            club = store.load(data)
        except ClubError as exc:
            return render_template("error.html", message=str(exc)), 500
        upcoming = club.upcoming_sessions(now())
        return render_template(
            "admin.html",
            club=club,
            upcoming=upcoming,
            past=club.past_sessions(now()),
            reminders={s.number: prepare(club, s.number, now()) for s in upcoming},
            question_lists={s.number: question_list(club, s.number, now()) for s in upcoming},
            members=club.active_members(),
            progress_labels={**PROGRESS, "unreported": "未回報"},
        )

    @app.get("/admin/stats")
    @admin_required
    def admin_stats():
        try:
            club = store.load(data)
        except ClubError as exc:
            return render_template("error.html", message=str(exc)), 500
        # 只接受正整數；其他值（空白、0、負數、亂打）都當成看全部
        last_text = request.args.get("last", "").strip()
        last = int(last_text) if last_text.isdigit() and int(last_text) > 0 else None
        return render_template(
            "stats.html", club=club, last=last, report=member_stats(club, now(), last)
        )

    @app.post("/join")
    def join():
        name = request.form.get("name", "")
        # 會前提醒要寄 email，所以加入時一定要填
        email = request.form.get("email", "")
        return change(
            lambda club: club.add_member(name, now().date(), email=email),
            lambda rejoined: f"{'歡迎回來' if rejoined else '已加入'}：{name.strip()}",
        )

    @app.post("/members/email")
    def member_email():
        name = request.form.get("name", "")
        return change(
            lambda club: club.set_email(name, request.form.get("email", "")),
            lambda m: f"已更新{m.name}的 email",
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
