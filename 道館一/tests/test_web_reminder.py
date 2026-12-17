import smtplib
from datetime import date, datetime

import pytest

from bookclub import store
from bookclub.web import create_app

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)


class FakeSender:
    """記下寄出的信；fail 裡的收件人寄不出去，error 不為 None 時整批連線失敗。"""

    def __init__(self, fail=(), error=None):
        self.sent = []
        self.fail = set(fail)
        self.error = error

    def __call__(self, messages):
        if self.error:
            raise self.error
        failed = []
        for m in messages:
            if m["To"] in self.fail:
                failed.append((m["To"], "550 no such user"))
            else:
                self.sent.append(m)
        return failed


@pytest.fixture
def data(tmp_path):
    return tmp_path / "club.json"


def make_client(data, sender):
    app = create_app(data, now=lambda: NOW, sender=sender)
    app.testing = True
    return app.test_client()


@pytest.fixture
def sender():
    return FakeSender()


@pytest.fixture
def client(data, sender):
    return make_client(data, sender)


def text(resp):
    return resp.get_data(as_text=True)


def setup_with_members(client, data):
    """建立讀書會（主辦人已登入）、三位成員（阿土沒有 email）、第 1 場。"""
    client.post("/setup", data={"name": "週三讀書會", "password": "secret1", "confirm": "secret1"})
    club = store.load(data)
    club.add_member("小明", TODAY, email="ming@example.com")
    club.add_member("小華", TODAY, email="hua@example.com")
    club.add_member("阿土", TODAY)
    club.schedule("第3章", WED1, now=NOW, place="星巴克 2 樓")
    club.record_progress(1, {"小明": "done"}, now=NOW)
    store.save(club, data)


# 成員自己填 email


def test_join_form_asks_for_email(client, data):
    setup_with_members(client, data)
    html = text(client.get("/")).split('id="join"')[1]
    assert 'type="email"' in html
    assert 'name="email"' in html


def test_join_with_email_saves_it(client, data):
    setup_with_members(client, data)
    resp = client.post("/join", data={"name": "阿美", "email": "mei@example.com"}, follow_redirects=True)
    assert "已加入：阿美" in text(resp)
    assert store.load(data).find("阿美").email == "mei@example.com"


def test_join_with_bad_email_is_rejected(client, data):
    setup_with_members(client, data)
    resp = client.post("/join", data={"name": "阿美", "email": "mei"}, follow_redirects=True)
    assert "不是正確的 email" in text(resp)
    assert store.load(data).find("阿美") is None


def test_join_without_email_is_rejected(client, data):
    setup_with_members(client, data)
    resp = client.post("/join", data={"name": "阿美", "email": " "}, follow_redirects=True)
    assert "email" in text(resp)
    assert store.load(data).find("阿美") is None


def test_existing_member_can_fill_in_email_on_home_page(client, data):
    setup_with_members(client, data)
    resp = client.post("/members/email", data={"name": "阿土", "email": "tu@example.com"}, follow_redirects=True)
    assert "已更新阿土的 email" in text(resp)
    assert store.load(data).find("阿土").email == "tu@example.com"


def test_home_page_does_not_show_anyones_email(client, data):
    setup_with_members(client, data)
    assert "ming@example.com" not in text(client.get("/"))


# 主辦人寄會前提醒


def test_admin_page_shows_who_will_get_reminder(client, data):
    setup_with_members(client, data)
    html = text(client.get("/admin"))
    box = html.split('class="reminder"')[1].split("</div>")[0]
    assert "會寄給 2 人" in box
    assert "還沒讀完的 1 人" in box
    assert "沒有 email、收不到：阿土" in box
    assert "還沒寄過" in box


def test_send_reminder_mails_every_member_with_email_and_records_time(client, data, sender):
    setup_with_members(client, data)
    resp = client.post("/admin/sessions/1/remind", follow_redirects=True)
    html = text(resp)
    assert "已寄出 2 封會前提醒" in html
    assert "阿土沒有 email" in html
    assert sorted(m["To"] for m in sender.sent) == ["hua@example.com", "ming@example.com"]
    nudged = {m["To"]: "先讀完" in m.get_content() for m in sender.sent}
    assert nudged == {"ming@example.com": False, "hua@example.com": True}
    assert store.load(data).sessions[0].reminded_at == NOW
    assert "上次寄出：2026-12-15（二）12:00" in text(client.get("/admin"))


def test_send_reminder_reports_failed_recipients(data):
    sender = FakeSender(fail={"hua@example.com"})
    client = make_client(data, sender)
    setup_with_members(client, data)
    html = text(client.post("/admin/sessions/1/remind", follow_redirects=True))
    assert "已寄出 1 封會前提醒" in html
    assert "寄不出去：小華（hua@example.com）" in html
    assert store.load(data).sessions[0].reminded_at == NOW


def test_connection_failure_sends_nothing_and_is_not_recorded(data):
    sender = FakeSender(error=smtplib.SMTPAuthenticationError(535, b"bad password"))
    client = make_client(data, sender)
    setup_with_members(client, data)
    html = text(client.post("/admin/sessions/1/remind", follow_redirects=True))
    assert "寄信失敗" in html
    assert store.load(data).sessions[0].reminded_at is None


def test_without_smtp_settings_admin_page_explains_and_send_is_refused(data):
    client = make_client(data, None)
    setup_with_members(client, data)
    assert "BOOKCLUB_SMTP_HOST" in text(client.get("/admin"))
    html = text(client.post("/admin/sessions/1/remind", follow_redirects=True))
    assert "還沒設定寄件信箱" in html
    assert store.load(data).sessions[0].reminded_at is None


def test_nobody_with_email_is_refused(client, data, sender):
    client.post("/setup", data={"name": "c", "password": "secret1", "confirm": "secret1"})
    club = store.load(data)
    club.add_member("阿土", TODAY)
    club.schedule("第3章", WED1, now=NOW)
    store.save(club, data)
    html = text(client.post("/admin/sessions/1/remind", follow_redirects=True))
    assert "沒有任何成員填了 email" in html
    assert sender.sent == []


def test_send_reminder_requires_admin(client, data, sender):
    setup_with_members(client, data)
    client.post("/admin/logout")
    resp = client.post("/admin/sessions/1/remind")
    assert resp.status_code == 303
    assert "/admin/login" in resp.headers["Location"]
    assert sender.sent == []
