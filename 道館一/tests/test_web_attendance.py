from datetime import date, datetime

import pytest
from werkzeug.security import generate_password_hash

from bookclub import store
from bookclub.club import Club
from bookclub.web import create_app

BEFORE = datetime(2026, 12, 15, 12, 0)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)
AFTER = datetime(2026, 12, 17, 12, 0)  # 第 1 場結束、第 2 場還沒開始


class Clock:
    def __init__(self):
        self.t = AFTER

    def __call__(self):
        return self.t


@pytest.fixture
def data(tmp_path):
    path = tmp_path / "club.json"
    club = Club(name="週三讀書會", admin_password_hash=generate_password_hash("secret1"))
    for name in ("小明", "小華", "阿美"):
        club.add_member(name, date(2026, 12, 1))
    club.schedule("第3章", WED1, now=BEFORE)
    club.schedule("第4章", WED2, now=BEFORE)
    club.register(1, "小明", now=BEFORE)
    club.register(1, "小華", now=BEFORE)
    store.save(club, path)
    return path


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def client(data, clock):
    app = create_app(data, now=clock)
    app.testing = True
    return app.test_client()


@pytest.fixture
def admin(client):
    client.post("/admin/login", data={"password": "secret1"})
    return client


def text(resp):
    return resp.get_data(as_text=True)


def take_attendance(client, number, names):
    return client.post(
        f"/admin/sessions/{number}/attendance",
        data={"present": names},
        follow_redirects=True,
    )


def test_admin_page_lists_past_sessions_for_attendance(admin):
    html = text(admin.get("/admin"))
    assert "過去的場次" in html
    assert "/admin/sessions/1/attendance" in html
    assert "/admin/sessions/2/attendance" not in html  # 還沒開始


def test_attendance_form_prechecks_registered_members_until_taken(admin):
    html = text(admin.get("/admin"))
    assert 'name="present" value="小明" checked' in html
    assert 'name="present" value="小華" checked' in html
    assert 'name="present" value="阿美">' in html
    assert "還沒點名" in html


def test_admin_records_attendance(admin, data):
    html = text(take_attendance(admin, 1, ["小明", "阿美"]))
    assert "已更新第 1 場的出席" in html
    assert store.load(data).sessions[0].present == ["小明", "阿美"]
    html = text(admin.get("/admin"))
    assert "到場 2 人" in html
    assert 'name="present" value="小華">' in html  # 點過名後以點名結果為準


def test_nobody_checked_records_empty_attendance(admin, data):
    take_attendance(admin, 1, [])
    assert store.load(data).sessions[0].present == []


def test_attendance_before_session_starts_is_error(admin, data):
    html = text(take_attendance(admin, 2, ["小明"]))
    assert "還沒開始" in html
    assert store.load(data).sessions[1].present is None


def test_attendance_requires_login(client, data):
    resp = client.post("/admin/sessions/1/attendance", data={"present": ["小明"]})
    assert resp.status_code == 303
    assert store.load(data).sessions[0].present is None
