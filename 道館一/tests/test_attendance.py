from datetime import date, datetime, timedelta

import pytest

from bookclub.club import Club, ClubError

NOW = datetime(2026, 12, 15, 12, 0)
TODAY = date(2026, 12, 15)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)
AFTER = datetime(2026, 12, 24, 12, 0)  # 兩場都已經開始


@pytest.fixture
def club():
    c = Club(name="c")
    for name in ("小明", "小華", "阿美"):
        c.add_member(name, TODAY)
    c.schedule("第3章", WED1, now=NOW)
    c.schedule("第4章", WED2, now=NOW)
    return c


def test_new_session_has_no_attendance_taken(club):
    assert club.sessions[0].present is None


def test_record_attendance_after_session_started(club):
    club.record_attendance(1, ["小明", "阿美"], now=AFTER)
    assert club.sessions[0].present == ["小明", "阿美"]


def test_record_attendance_replaces_previous(club):
    club.record_attendance(1, ["小明", "阿美"], now=AFTER)
    club.record_attendance(1, ["小華"], now=AFTER)
    assert club.sessions[0].present == ["小華"]


def test_nobody_present_is_recorded_as_empty_list(club):
    club.record_attendance(1, [], now=AFTER)
    assert club.sessions[0].present == []


def test_cannot_take_attendance_before_session_starts(club):
    with pytest.raises(ClubError, match="還沒開始"):
        club.record_attendance(1, ["小明"], now=NOW)
    assert club.sessions[0].present is None


def test_cannot_take_attendance_for_cancelled_session(club):
    club.cancel(1)
    with pytest.raises(ClubError, match="取消"):
        club.record_attendance(1, ["小明"], now=AFTER)


def test_unknown_name_is_error_and_changes_nothing(club):
    with pytest.raises(ClubError, match="路人"):
        club.record_attendance(1, ["小明", "路人"], now=AFTER)
    assert club.sessions[0].present is None


def test_member_who_left_before_session_cannot_be_marked(club):
    club.remove_member("小華", TODAY)
    with pytest.raises(ClubError, match="小華"):
        club.record_attendance(1, ["小華"], now=AFTER)


def test_member_who_left_after_session_can_still_be_marked(club):
    club.remove_member("小華", date(2026, 12, 20))
    club.record_attendance(1, ["小華"], now=AFTER)
    assert club.sessions[0].present == ["小華"]


def test_member_who_joined_after_session_cannot_be_marked(club):
    club.add_member("新人", date(2026, 12, 20))
    with pytest.raises(ClubError, match="新人"):
        club.record_attendance(1, ["新人"], now=AFTER)


def test_past_sessions_newest_first_without_cancelled(club):
    club.schedule("第5章", datetime(2026, 12, 30, 20, 0), now=NOW)
    club.cancel(2)
    later = datetime(2026, 12, 31, 12, 0)
    assert [s.number for s in club.past_sessions(later)] == [3, 1]
    assert club.past_sessions(NOW) == []


def test_members_on_lists_who_was_in_the_club_that_day(club):
    club.remove_member("小華", TODAY)
    club.add_member("新人", date(2026, 12, 20))
    assert [m.name for m in club.members_on(WED1.date())] == ["小明", "阿美"]
    assert [m.name for m in club.members_on(WED2.date())] == ["小明", "阿美", "新人"]


def test_attendance_survives_save_and_load(club):
    club.record_attendance(1, ["小明"], now=AFTER)
    loaded = Club.from_dict(club.to_dict())
    assert loaded.sessions[0].present == ["小明"]
    assert loaded.sessions[1].present is None


def test_old_data_without_attendance_loads(club):
    data = club.to_dict()
    for s in data["sessions"]:
        del s["present"]
    assert Club.from_dict(data).sessions[0].present is None
