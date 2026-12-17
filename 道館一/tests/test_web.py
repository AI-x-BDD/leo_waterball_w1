from datetime import datetime

import pytest

from bookclub import store
from bookclub.club import Club
from bookclub.web import create_app

NOW = datetime(2026, 12, 15, 12, 0)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)


@pytest.fixture
def data(tmp_path):
    return tmp_path / "club.json"


def client_for(data):
    app = create_app(data, now=lambda: NOW)
    app.testing = True
    return app.test_client()


def page(data, path="/"):
    resp = client_for(data).get(path)
    return resp.status_code, resp.get_data(as_text=True)


def test_home_without_data_file_explains(data):
    status, html = page(data)
    assert status == 200
    assert "還沒有建立讀書會" in html


def test_home_shows_club_name_and_no_session(data):
    store.save(Club(name="週三讀書會"), data)
    status, html = page(data)
    assert status == 200
    assert "週三讀書會" in html
    assert "還沒有排定下一場" in html


def test_home_shows_next_session_with_weekday_chapter_place(data):
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW, place="星巴克 2 樓")
    club.schedule("第4章", WED2, now=NOW)
    store.save(club, data)
    _, html = page(data)
    nxt = html.split('id="next"')[1].split("</section>")[0]
    assert "2026-12-16（三）20:00" in nxt
    assert "第3章" in nxt
    assert "星巴克 2 樓" in nxt
    assert "第4章" not in nxt


def test_home_lists_upcoming_sessions_without_cancelled(data):
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    club.cancel(1)
    store.save(club, data)
    _, html = page(data)
    assert "第4章" in html
    assert "第3章" not in html


def test_html_is_escaped(data):
    club = Club(name="c")
    club.schedule("<script>x</script>", WED1, now=NOW)
    store.save(club, data)
    _, html = page(data)
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;" in html


def test_reads_latest_file_on_each_request(data):
    store.save(Club(name="c"), data)
    client = client_for(data)
    assert "還沒有排定下一場" in client.get("/").get_data(as_text=True)
    club = store.load(data)
    club.schedule("第3章", WED1, now=NOW)
    store.save(club, data)
    assert "第3章" in client.get("/").get_data(as_text=True)


def test_corrupt_file_shows_error_not_crash(data):
    data.write_text("{not json", encoding="utf-8")
    status, html = page(data)
    assert status == 500
    assert "無法讀取" in html


# 成員自己加入讀書會


def join(client, name):
    return client.post("/join", data={"name": name, "email": "a@example.com"}, follow_redirects=True)


def test_home_lists_current_members(data):
    club = Club(name="c")
    club.add_member("小明", today=NOW.date())
    club.add_member("小華", today=NOW.date())
    club.remove_member("小華", today=NOW.date())
    store.save(club, data)
    _, html = page(data)
    members = html.split('id="members"')[1].split("</section>")[0]
    assert "小明" in members
    assert "小華" not in members
    assert "1 人" in members


def test_join_adds_member_and_shows_message(data):
    store.save(Club(name="c"), data)
    resp = join(client_for(data), "  小明 ")
    html = resp.get_data(as_text=True)
    assert resp.status_code == 200
    assert "已加入：小明" in html
    assert [m.name for m in store.load(data).active_members()] == ["小明"]


def test_join_redirects_back_to_home(data):
    store.save(Club(name="c"), data)
    resp = client_for(data).post("/join", data={"name": "小明", "email": "ming@example.com"})
    assert resp.status_code == 303
    assert resp.headers["Location"] == "/"


def test_join_twice_shows_error_and_keeps_one(data):
    store.save(Club(name="c"), data)
    client = client_for(data)
    join(client, "小明")
    html = join(client, "小明").get_data(as_text=True)
    assert "已經是成員" in html
    assert len(store.load(data).members) == 1


def test_join_empty_name_shows_error(data):
    store.save(Club(name="c"), data)
    html = join(client_for(data), "   ").get_data(as_text=True)
    assert "名字不能是空白" in html
    assert store.load(data).members == []


def test_rejoin_welcomes_back(data):
    club = Club(name="c")
    club.add_member("小明", today=NOW.date())
    club.remove_member("小明", today=NOW.date())
    store.save(club, data)
    html = join(client_for(data), "小明").get_data(as_text=True)
    assert "歡迎回來：小明" in html


def test_join_before_club_exists_shows_error(data):
    html = join(client_for(data), "小明").get_data(as_text=True)
    assert "還沒有建立讀書會" in html
    assert not data.exists()


# 報名某一場


def club_file_with_session(data):
    club = Club(name="c")
    club.add_member("小明", today=NOW.date())
    club.add_member("小華", today=NOW.date())
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    store.save(club, data)


def rsvp(client, number, action, name):
    return client.post(
        f"/sessions/{number}/{action}", data={"name": name}, follow_redirects=True
    )


def test_register_on_web_shows_name_under_session(data):
    club_file_with_session(data)
    html = rsvp(client_for(data), 1, "register", "小明").get_data(as_text=True)
    assert "小明 已報名第 1 場" in html
    nxt = html.split('id="next"')[1].split("</section>")[0]
    assert "已報名（1 人）" in nxt
    assert "小明" in nxt
    assert store.load(data).sessions[0].attendees == ["小明"]


def test_register_later_session_from_list(data):
    club_file_with_session(data)
    html = rsvp(client_for(data), 2, "register", "小華").get_data(as_text=True)
    later = html.split('id="later"')[1].split("</section>")[0]
    assert "已報名（1 人）：小華" in later


def test_unregister_on_web(data):
    club_file_with_session(data)
    client = client_for(data)
    rsvp(client, 1, "register", "小明")
    html = rsvp(client, 1, "unregister", "小明").get_data(as_text=True)
    assert "小明 已取消報名第 1 場" in html
    assert store.load(data).sessions[0].attendees == []


def test_register_error_is_shown(data):
    club_file_with_session(data)
    client = client_for(data)
    rsvp(client, 1, "register", "小明")
    html = rsvp(client, 1, "register", "小明").get_data(as_text=True)
    assert "已經報名" in html


def test_rsvp_form_offers_current_members_only(data):
    club_file_with_session(data)
    club = store.load(data)
    club.remove_member("小華", today=NOW.date())
    store.save(club, data)
    _, html = page(data)
    nxt = html.split('id="next"')[1].split("</section>")[0]
    assert '<option value="小明">' in nxt
    assert '<option value="小華">' not in nxt


def test_rsvp_redirects_with_303(data):
    club_file_with_session(data)
    resp = client_for(data).post("/sessions/1/register", data={"name": "小明"})
    assert resp.status_code == 303


def test_unknown_rsvp_action_is_404(data):
    club_file_with_session(data)
    resp = client_for(data).post("/sessions/1/delete", data={"name": "小明"})
    assert resp.status_code == 404
