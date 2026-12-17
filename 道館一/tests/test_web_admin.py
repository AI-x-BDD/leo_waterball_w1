from datetime import datetime, timedelta

import pytest

from bookclub import store
from bookclub.club import Club
from bookclub.web import create_app

NOW = datetime(2026, 12, 15, 12, 0)


class Clock:
    def __init__(self):
        self.t = NOW

    def __call__(self):
        return self.t


@pytest.fixture
def data(tmp_path):
    return tmp_path / "club.json"


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def client(data, clock):
    app = create_app(data, now=clock)
    app.testing = True
    return app.test_client()


def setup_club(client, name="週三讀書會", pw="secret1", confirm=None):
    return client.post(
        "/setup",
        data={"name": name, "password": pw, "confirm": pw if confirm is None else confirm},
        follow_redirects=True,
    )


def text(resp):
    return resp.get_data(as_text=True)


# 建立讀書會


def test_home_without_club_offers_setup_form(client):
    html = text(client.get("/"))
    assert 'action="/setup"' in html


def test_setup_creates_club_with_hashed_password_and_logs_in(client, data):
    resp = setup_club(client)
    assert "主辦人管理" in text(resp)
    saved = data.read_text(encoding="utf-8")
    assert "週三讀書會" in saved
    assert "secret1" not in saved
    assert store.load(data).admin_password_hash


def test_setup_refuses_when_club_exists(client, data):
    store.save(Club(name="A"), data)
    html = text(setup_club(client, name="B"))
    assert "已經建立" in html
    assert store.load(data).name == "A"


def test_setup_requires_name_and_matching_password(client, data):
    assert "名稱不能是空白" in text(setup_club(client, name="  "))
    assert "兩次輸入的密碼不一樣" in text(setup_club(client, confirm="other"))
    assert "密碼至少" in text(setup_club(client, pw="abc"))
    assert not data.exists()


# 登入、登出


def logged_in_club(client):
    setup_club(client)
    client.post("/admin/logout")


def test_admin_requires_login(client):
    logged_in_club(client)
    resp = client.get("/admin")
    assert resp.status_code == 303
    assert resp.headers["Location"].endswith("/admin/login")


def test_login_with_wrong_password_is_rejected(client):
    logged_in_club(client)
    html = text(client.post("/admin/login", data={"password": "nope"}, follow_redirects=True))
    assert "密碼不對" in html
    assert client.get("/admin").status_code == 303


def test_login_and_logout(client):
    logged_in_club(client)
    html = text(client.post("/admin/login", data={"password": "secret1"}, follow_redirects=True))
    assert "主辦人管理" in html
    assert client.get("/admin").status_code == 200
    client.post("/admin/logout")
    assert client.get("/admin").status_code == 303


def test_login_expires_after_30_minutes(client, clock):
    setup_club(client)
    clock.t = NOW + timedelta(minutes=29)
    assert client.get("/admin").status_code == 200
    clock.t = NOW + timedelta(minutes=29 + 31)
    assert client.get("/admin").status_code == 303


def test_session_cookie_is_samesite_lax(client):
    resp = client.post("/setup", data={"name": "c", "password": "secret1", "confirm": "secret1"})
    assert "SameSite=Lax" in resp.headers["Set-Cookie"]


# CLI 建立、還沒有密碼的資料檔


def test_club_without_password_asks_to_set_one(client, data):
    store.save(Club(name="c"), data)
    html = text(client.get("/admin/login"))
    assert "設定主辦人密碼" in html
    resp = client.post(
        "/admin/password", data={"password": "secret1", "confirm": "secret1"}, follow_redirects=True
    )
    assert "主辦人管理" in text(resp)
    assert store.load(data).admin_password_hash


def test_cannot_overwrite_existing_password(client, data):
    setup_club(client)
    client.post("/admin/logout")
    before = store.load(data).admin_password_hash
    html = text(
        client.post(
            "/admin/password", data={"password": "hacked1", "confirm": "hacked1"}, follow_redirects=True
        )
    )
    assert "已經設定過" in html
    assert store.load(data).admin_password_hash == before


# 管理頁：排場次、改期、取消、移除成員


@pytest.fixture
def admin(client, data):
    setup_club(client)
    return client


def act(client, path, **form):
    return text(client.post(path, data=form, follow_redirects=True))


def test_admin_actions_require_login(client, data):
    logged_in_club(client)
    for path in (
        "/admin/sessions",
        "/admin/sessions/1/reschedule",
        "/admin/sessions/1/cancel",
        "/admin/members/remove",
    ):
        resp = client.post(path, data={"chapter": "x", "name": "x"})
        assert resp.status_code == 303, path
        assert resp.headers["Location"].endswith("/admin/login"), path
    assert store.load(data).sessions == []


def test_schedule_with_date_time_place(admin, data):
    html = act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="星巴克")
    assert "已排定第 1 場" in html
    s = store.load(data).sessions[0]
    assert (s.start, s.chapter, s.place) == (datetime(2026, 12, 16, 20, 0), "第3章", "星巴克")


def test_schedule_chapter_range_is_kept_as_written(admin, data):
    # 一次讀好幾章時，章節欄直接填範圍，原樣存下來也原樣顯示
    html = act(admin, "/admin/sessions", chapter="第3–5章", date="2026-12-16", time="20:00", place="")
    assert "讀 第3–5章" in html
    assert store.load(data).sessions[0].chapter == "第3–5章"
    assert "第3–5章" in text(admin.get("/"))


def test_schedule_form_hints_that_a_range_is_allowed(admin):
    html = text(admin.get("/admin"))
    assert 'placeholder="例如 第3章、第3–5章"' in html


def test_schedule_without_date_goes_one_week_later_with_same_place(admin, data):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="星巴克")
    act(admin, "/admin/sessions", chapter="第4章", date="", time="", place="")
    s = store.load(data).sessions[1]
    assert (s.start, s.place) == (datetime(2026, 12, 23, 20, 0), "星巴克")


def test_first_schedule_without_date_is_error(admin, data):
    html = act(admin, "/admin/sessions", chapter="第3章", date="", time="", place="")
    assert "第一場請指定" in html
    assert store.load(data).sessions == []


def test_schedule_with_date_but_no_time_is_error(admin, data):
    html = act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="", place="")
    assert "日期和時間" in html


def test_schedule_bad_date_is_error_not_crash(admin):
    html = act(admin, "/admin/sessions", chapter="第3章", date="下週三", time="20:00", place="")
    assert "日期和時間" in html


def test_reschedule_time_and_place(admin, data):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="星巴克")
    html = act(admin, "/admin/sessions/1/reschedule", date="2026-12-17", time="19:30", place="線上")
    assert "已更新第 1 場" in html
    s = store.load(data).sessions[0]
    assert (s.start, s.place) == (datetime(2026, 12, 17, 19, 30), "線上")


def test_reschedule_clearing_place(admin, data):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="星巴克")
    act(admin, "/admin/sessions/1/reschedule", date="2026-12-16", time="20:00", place="")
    assert store.load(data).sessions[0].place is None


def test_cancel_session(admin, data):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="")
    html = act(admin, "/admin/sessions/1/cancel")
    assert "已取消第 1 場" in html
    assert store.load(data).sessions[0].cancelled


def test_remove_member_clears_upcoming_registration(admin, data, clock):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="")
    admin.post("/join", data={"name": "小明", "email": "ming@example.com"})
    admin.post("/sessions/1/register", data={"name": "小明"})
    html = act(admin, "/admin/members/remove", name="小明")
    assert "已移除：小明" in html
    club = store.load(data)
    assert club.active_members() == []
    assert club.sessions[0].attendees == []


def test_admin_page_lists_sessions_and_members(admin, data):
    act(admin, "/admin/sessions", chapter="第3章", date="2026-12-16", time="20:00", place="星巴克")
    admin.post("/join", data={"name": "小明", "email": "ming@example.com"})
    html = text(admin.get("/admin"))
    assert "第3章" in html
    assert 'value="2026-12-16"' in html
    assert 'value="20:00"' in html
    assert "小明" in html


# 閱讀進度


def setup_session_with_members(client, clock):
    setup_club(client)
    for name in ("小明", "小華"):
        client.post("/join", data={"name": name, "email": f"{name}@example.com"})
    client.post("/admin/sessions", data={"chapter": "第3章", "date": "2026-12-16", "time": "20:00"})


def test_admin_records_progress_and_sees_summary(client, data, clock):
    setup_session_with_members(client, clock)
    resp = client.post(
        "/admin/sessions/1/progress",
        data={"progress:小明": "done", "progress:小華": ""},
        follow_redirects=True,
    )
    html = text(resp)
    assert "已更新第 1 場的閱讀進度" in html
    assert "讀完（1）：小明" in html
    assert "未回報（1）：小華" in html
    assert store.load(data).sessions[0].progress == {"小明": "done"}


def test_progress_requires_login(client, data, clock):
    setup_session_with_members(client, clock)
    client.post("/admin/logout")
    resp = client.post("/admin/sessions/1/progress", data={"progress:小明": "done"})
    assert resp.status_code == 303 and "/admin/login" in resp.headers["Location"]
    assert store.load(data).sessions[0].progress == {}


def test_invalid_progress_shows_error(client, data, clock):
    setup_session_with_members(client, clock)
    html = text(client.post(
        "/admin/sessions/1/progress", data={"progress:小明": "half"}, follow_redirects=True
    ))
    assert "不認得的閱讀進度" in html
    assert store.load(data).sessions[0].progress == {}


def test_home_page_does_not_show_progress(client, clock):
    setup_session_with_members(client, clock)
    client.post("/admin/sessions/1/progress", data={"progress:小明": "not_started"})
    assert "還沒開始" not in text(client.get("/"))


# 討論問題


def questions_box(client):
    html = text(client.get("/admin"))
    return html.split('class="questions"')[1].split("</details>")[0]


def test_admin_records_questions_and_sees_who_has_not_asked(client, data, clock):
    setup_session_with_members(client, clock)
    resp = client.post(
        "/admin/sessions/1/questions",
        data={"question:小明": "主角為什麼要離開？", "question:小華": ""},
        follow_redirects=True,
    )
    assert "已更新第 1 場的討論問題" in text(resp)
    assert store.load(data).sessions[0].questions == {"小明": "主角為什麼要離開？"}
    box = questions_box(client)
    assert "已交 1／2 人" in box
    assert "還沒交：小華" in box
    assert "1. 小明：主角為什麼要離開？" in box


def test_question_form_shows_current_questions_escaped(client, data, clock):
    setup_session_with_members(client, clock)
    client.post("/admin/sessions/1/questions", data={"question:小明": "<b>為什麼</b>"})
    html = text(client.get("/admin"))
    assert "<b>為什麼</b>" not in html
    assert "&lt;b&gt;為什麼&lt;/b&gt;" in html


def test_questions_require_login(client, data, clock):
    setup_session_with_members(client, clock)
    client.post("/admin/logout")
    resp = client.post("/admin/sessions/1/questions", data={"question:小明": "問題"})
    assert resp.status_code == 303 and "/admin/login" in resp.headers["Location"]
    assert store.load(data).sessions[0].questions == {}


def test_question_for_non_member_shows_error(client, data, clock):
    setup_session_with_members(client, clock)
    html = text(client.post(
        "/admin/sessions/1/questions", data={"question:路人": "問題"}, follow_redirects=True
    ))
    assert "不是目前的成員" in html
    assert store.load(data).sessions[0].questions == {}


def test_home_page_does_not_show_questions(client, clock):
    setup_session_with_members(client, clock)
    client.post("/admin/sessions/1/questions", data={"question:小明": "主角為什麼要離開？"})
    assert "主角為什麼要離開" not in text(client.get("/"))
