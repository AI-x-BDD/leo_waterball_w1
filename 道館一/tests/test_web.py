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
