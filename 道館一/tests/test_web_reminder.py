from datetime import date, datetime

import pytest

from bookclub import store
from bookclub.web import create_app

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)


@pytest.fixture
def data(tmp_path):
    return tmp_path / "club.json"


@pytest.fixture
def client(data):
    app = create_app(data, now=lambda: NOW)
    app.testing = True
    return app.test_client()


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


# 管理頁的會前提醒：可以複製的收件人與訊息


def reminder_box(client):
    html = text(client.get("/admin"))
    return html.split('class="reminder"')[1].split("</details>")[0]


def test_admin_page_offers_emails_separated_by_semicolons(client, data):
    setup_with_members(client, data)
    box = reminder_box(client)
    assert "ming@example.com; hua@example.com" in box
    assert "沒有 email：阿土" in box


def test_admin_page_offers_subject_and_message_to_copy(client, data):
    setup_with_members(client, data)
    box = reminder_box(client)
    assert "【週三讀書會】第 1 場：2026-12-16（三）20:00，讀 第3章" in box
    assert "星巴克 2 樓" in box
    assert "還沒讀完的 2 人" in box
    assert box.count("複製") >= 3


def test_reminder_text_is_escaped(client, data):
    setup_with_members(client, data)
    club = store.load(data)
    club.reschedule(1, place="<b>x</b>", now=NOW)
    store.save(club, data)
    box = reminder_box(client)
    assert "<b>x</b>" not in box
    assert "&lt;b&gt;x&lt;/b&gt;" in box


def test_copy_script_is_in_page_body_not_title(client, data):
    setup_with_members(client, data)
    html = text(client.get("/admin"))
    title = html.split("<title>")[1].split("</title>")[0]
    assert "<script>" not in title
    assert html.count("<script>") == 1
