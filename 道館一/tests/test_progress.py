from datetime import date, datetime

import pytest

from bookclub.club import Club, ClubError

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)


@pytest.fixture
def club():
    c = Club(name="c")
    for name in ("小明", "小華", "阿美"):
        c.add_member(name, TODAY)
    c.schedule("第3章", WED1, now=NOW)
    return c


def test_new_session_has_no_progress(club):
    assert club.sessions[0].progress == {}


def test_record_progress_for_several_members(club):
    club.record_progress(1, {"小明": "done", "小華": "partial"}, now=NOW)
    assert club.sessions[0].progress == {"小明": "done", "小華": "partial"}


def test_empty_status_clears_progress(club):
    club.record_progress(1, {"小明": "done"}, now=NOW)
    club.record_progress(1, {"小明": ""}, now=NOW)
    assert club.sessions[0].progress == {}


def test_unknown_status_is_error_and_changes_nothing(club):
    with pytest.raises(ClubError):
        club.record_progress(1, {"小明": "done", "小華": "半本"}, now=NOW)
    assert club.sessions[0].progress == {}


def test_non_member_is_error(club):
    club.remove_member("阿美", TODAY)
    with pytest.raises(ClubError, match="阿美"):
        club.record_progress(1, {"阿美": "done"}, now=NOW)
    with pytest.raises(ClubError, match="路人"):
        club.record_progress(1, {"路人": "done"}, now=NOW)


def test_cannot_record_for_started_or_cancelled_session(club):
    with pytest.raises(ClubError):
        club.record_progress(1, {"小明": "done"}, now=WED1)
    club.cancel(1)
    with pytest.raises(ClubError):
        club.record_progress(1, {"小明": "done"}, now=NOW)


def test_report_groups_active_members_including_unreported(club):
    club.record_progress(1, {"小明": "done", "阿美": "not_started"}, now=NOW)
    report = club.progress_report(club.sessions[0])
    assert report == {
        "done": ["小明"],
        "partial": [],
        "not_started": ["阿美"],
        "unreported": ["小華"],
    }


def test_report_ignores_members_who_left(club):
    club.record_progress(1, {"阿美": "done"}, now=NOW)
    club.remove_member("阿美", TODAY)
    assert club.progress_report(club.sessions[0])["done"] == []


def test_removing_member_clears_progress_of_future_sessions(club):
    club.schedule("第4章", WED2, now=NOW)
    club.record_progress(1, {"阿美": "partial"}, now=NOW)
    club.record_progress(2, {"阿美": "done"}, now=NOW)
    club.remove_member("阿美", TODAY, now=NOW)
    assert club.sessions[0].progress == {}
    assert club.sessions[1].progress == {}


def test_round_trip_dict_with_progress(club):
    club.record_progress(1, {"小明": "done"}, now=NOW)
    again = Club.from_dict(club.to_dict())
    assert again.sessions[0].progress == {"小明": "done"}


def test_old_session_data_without_progress_still_loads(club):
    data = club.to_dict()
    del data["sessions"][0]["progress"]
    assert Club.from_dict(data).sessions[0].progress == {}
