from datetime import date, datetime

import pytest

from bookclub.club import Club, ClubError
from bookclub.reminder import prepare

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)


@pytest.fixture
def club():
    c = Club(name="週三讀書會")
    c.add_member("小明", TODAY, email="ming@example.com")
    c.add_member("小華", TODAY, email="hua@example.com")
    c.add_member("阿美", TODAY, email="mei@example.com")
    c.add_member("阿土", TODAY)  # 沒有 email
    c.schedule("第3章", WED1, now=NOW, place="星巴克 2 樓")
    return c


# 成員的 email


def test_member_email_is_optional_and_trimmed():
    c = Club(name="c")
    c.add_member("小明", TODAY, email="  ming@example.com ")
    c.add_member("小華", TODAY)
    assert c.find("小明").email == "ming@example.com"
    assert c.find("小華").email is None


@pytest.mark.parametrize("bad", ["ming", "ming@", "@example.com", "a b@example.com", "ming@example"])
def test_invalid_email_is_rejected(bad):
    c = Club(name="c")
    with pytest.raises(ClubError, match="email"):
        c.add_member("小明", TODAY, email=bad)
    assert c.members == []


def test_rejoin_with_new_email_replaces_old_one(club):
    club.remove_member("小明", TODAY)
    club.add_member("小明", TODAY, email="new@example.com")
    assert club.find("小明").email == "new@example.com"


def test_rejoin_without_email_keeps_old_one(club):
    club.remove_member("小明", TODAY)
    club.add_member("小明", TODAY)
    assert club.find("小明").email == "ming@example.com"


def test_set_email_for_existing_member(club):
    club.set_email("阿土", "tu@example.com")
    assert club.find("阿土").email == "tu@example.com"


def test_set_email_rejects_non_member_and_bad_address(club):
    with pytest.raises(ClubError, match="不是目前的成員"):
        club.set_email("路人", "x@example.com")
    with pytest.raises(ClubError, match="email"):
        club.set_email("阿土", "not-an-email")
    with pytest.raises(ClubError, match="email"):
        club.set_email("阿土", "  ")


def test_email_round_trips_and_old_data_has_none(club):
    again = Club.from_dict(club.to_dict())
    assert again.find("小明").email == "ming@example.com"
    old = club.to_dict()
    for m in old["members"]:
        del m["email"]
    assert Club.from_dict(old).find("小明").email is None


# 要提醒誰


def test_reminder_list_covers_every_active_member_with_progress(club):
    club.record_progress(1, {"小明": "done", "小華": "partial"}, now=NOW)
    club.remove_member("阿美", TODAY)
    targets = club.reminder_targets(1, now=NOW)
    assert [(m.name, status) for m, status in targets] == [
        ("小明", "done"),
        ("小華", "partial"),
        ("阿土", "unreported"),
    ]


def test_cannot_remind_for_cancelled_or_started_session(club):
    with pytest.raises(ClubError, match="已經開始"):
        club.reminder_targets(1, now=WED1)
    club.cancel(1)
    with pytest.raises(ClubError, match="取消"):
        club.reminder_targets(1, now=NOW)


# 可以複製的收件人與訊息


def test_emails_of_current_members_joined_with_semicolons(club):
    club.remove_member("阿美", TODAY)
    r = prepare(club, 1, now=NOW)
    assert r.emails == "ming@example.com; hua@example.com"
    assert r.missing == ["阿土"]


def test_count_of_members_who_have_not_finished(club):
    club.record_progress(1, {"小明": "done", "小華": "partial"}, now=NOW)
    r = prepare(club, 1, now=NOW)
    # 小華讀了一部分、阿美和阿土沒回報
    assert r.unfinished == 3


def test_subject_and_message_have_time_chapter_place(club):
    r = prepare(club, 1, now=NOW)
    assert r.subject == "【週三讀書會】第 1 場：2026-12-16（三）20:00，讀 第3章"
    assert "2026-12-16（三）20:00" in r.body
    assert "第3章" in r.body
    assert "星巴克 2 樓" in r.body
    assert "還沒讀完" in r.body


def test_message_names_nobody(club):
    body = prepare(club, 1, now=NOW).body
    for name in ("小明", "小華", "阿美", "阿土"):
        assert name not in body


def test_message_without_place_omits_place_line(club):
    club.reschedule(1, place="", now=NOW)
    assert "地點" not in prepare(club, 1, now=NOW).body


# 請大家回覆一個想討論的問題，並給切入點


def test_message_asks_everyone_for_one_question_with_prompts(club):
    body = prepare(club, 1, now=NOW).body
    assert "想討論的問題" in body
    assert "最有共鳴" in body
    assert "不同意" in body
    assert "問作者" in body


def test_message_says_partial_readers_can_still_ask(club):
    body = prepare(club, 1, now=NOW).body
    assert "只讀了一部分也沒關係" in body
