from datetime import date, datetime

import pytest

from bookclub.club import Club, ClubError
from bookclub.questions import question_list

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)


@pytest.fixture
def club():
    c = Club(name="週三讀書會")
    for name in ("小明", "小華", "阿美"):
        c.add_member(name, TODAY)
    c.schedule("第3章", WED1, now=NOW, place="星巴克 2 樓")
    return c


# 登記成員傳來的問題


def test_new_session_has_no_questions(club):
    assert club.sessions[0].questions == {}


def test_record_questions_for_several_members_trimmed(club):
    club.record_questions(1, {"小明": "  主角為什麼要離開？ ", "小華": "作者想說什麼？"}, now=NOW)
    assert club.sessions[0].questions == {"小明": "主角為什麼要離開？", "小華": "作者想說什麼？"}


def test_each_member_has_one_question_and_new_one_replaces_old(club):
    club.record_questions(1, {"小明": "第一個問題"}, now=NOW)
    club.record_questions(1, {"小明": "改成這個"}, now=NOW)
    assert club.sessions[0].questions == {"小明": "改成這個"}


def test_blank_question_clears_it(club):
    club.record_questions(1, {"小明": "問題"}, now=NOW)
    club.record_questions(1, {"小明": "   "}, now=NOW)
    assert club.sessions[0].questions == {}


def test_non_member_is_error_and_changes_nothing(club):
    club.remove_member("阿美", TODAY)
    with pytest.raises(ClubError, match="阿美"):
        club.record_questions(1, {"小明": "問題", "阿美": "問題"}, now=NOW)
    assert club.sessions[0].questions == {}


def test_cannot_record_for_started_or_cancelled_session(club):
    with pytest.raises(ClubError):
        club.record_questions(1, {"小明": "問題"}, now=WED1)
    club.cancel(1)
    with pytest.raises(ClubError):
        club.record_questions(1, {"小明": "問題"}, now=NOW)


def test_removing_member_clears_questions_of_future_sessions(club):
    club.schedule("第4章", WED2, now=NOW)
    club.record_questions(1, {"阿美": "問題一"}, now=NOW)
    club.record_questions(2, {"阿美": "問題二"}, now=NOW)
    club.remove_member("阿美", TODAY, now=NOW)
    assert club.sessions[0].questions == {}
    assert club.sessions[1].questions == {}


def test_round_trip_and_old_data_without_questions(club):
    club.record_questions(1, {"小明": "問題"}, now=NOW)
    data = club.to_dict()
    assert Club.from_dict(data).sessions[0].questions == {"小明": "問題"}
    del data["sessions"][0]["questions"]
    assert Club.from_dict(data).sessions[0].questions == {}


# 會前發給大家的問題清單


def test_list_numbers_questions_in_member_order_with_names(club):
    club.record_questions(1, {"阿美": "最有共鳴的是哪段？", "小明": "主角為什麼要離開？"}, now=NOW)
    q = question_list(club, 1, now=NOW)
    assert q.asked == ["小明", "阿美"]
    assert q.missing == ["小華"]
    assert "週三讀書會 第 1 場" in q.text
    assert "2026-12-16（三）20:00" in q.text
    assert "第3章" in q.text
    assert "1. 小明：主角為什麼要離開？" in q.text
    assert "2. 阿美：最有共鳴的是哪段？" in q.text


def test_list_skips_members_who_left(club):
    club.record_questions(1, {"阿美": "問題"}, now=NOW)
    club.remove_member("阿美", TODAY)
    q = question_list(club, 1, now=NOW)
    assert "阿美" not in q.text
    assert q.asked == []


def test_list_does_not_name_people_who_have_not_asked(club):
    club.record_questions(1, {"小明": "問題"}, now=NOW)
    text = question_list(club, 1, now=NOW).text
    assert "小華" not in text and "阿美" not in text


def test_empty_list_says_so(club):
    q = question_list(club, 1, now=NOW)
    assert q.asked == []
    assert "還沒有人交問題" in q.text
