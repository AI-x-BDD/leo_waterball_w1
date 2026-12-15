from datetime import datetime

import pytest

from bookclub.club import Club, ClubError

NOW = datetime(2026, 12, 15, 12, 0)
WED1 = datetime(2026, 12, 16, 20, 0)
WED2 = datetime(2026, 12, 23, 20, 0)
WED3 = datetime(2026, 12, 30, 20, 0)


def test_new_club_has_no_next_session():
    assert Club(name="c").next_session(NOW) is None


def test_schedule_then_next_session():
    club = Club(name="c")
    s = club.schedule("第3章", WED1, now=NOW)
    assert s.number == 1
    nxt = club.next_session(NOW)
    assert (nxt.start, nxt.chapter) == (WED1, "第3章")


def test_next_session_is_earliest_upcoming_not_insert_order():
    club = Club(name="c")
    club.schedule("第4章", WED2, now=NOW)
    club.schedule("第3章", WED1, now=NOW)
    assert club.next_session(NOW).chapter == "第3章"


def test_next_session_skips_past_sessions():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    assert club.next_session(WED1).chapter == "第4章"


def test_next_session_skips_cancelled():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    club.cancel(1)
    assert club.next_session(NOW).chapter == "第4章"


def test_schedule_strips_chapter_and_rejects_empty():
    club = Club(name="c")
    assert club.schedule("  序章 ", WED1, now=NOW).chapter == "序章"
    with pytest.raises(ClubError, match="章節"):
        club.schedule("  ", WED2, now=NOW)


def test_schedule_in_the_past_is_error():
    club = Club(name="c")
    with pytest.raises(ClubError, match="已經過了"):
        club.schedule("第3章", NOW, now=NOW)


def test_schedule_same_time_twice_is_error():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    with pytest.raises(ClubError, match="已經有"):
        club.schedule("第4章", WED1, now=NOW)


def test_session_numbers_are_stable():
    club = Club(name="c")
    club.schedule("第3章", WED2, now=NOW)
    club.schedule("第4章", WED1, now=NOW)
    club.cancel(1)
    assert club.schedule("第5章", WED3, now=NOW).number == 3


def test_reschedule_moves_session():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.reschedule(1, WED2, now=NOW)
    assert club.next_session(NOW).start == WED2


def test_reschedule_into_past_or_clash_is_error():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    with pytest.raises(ClubError, match="已經過了"):
        club.reschedule(1, NOW, now=NOW)
    with pytest.raises(ClubError, match="已經有"):
        club.reschedule(1, WED2, now=NOW)


def test_unknown_session_is_error():
    club = Club(name="c")
    with pytest.raises(ClubError, match="找不到第 9 場"):
        club.cancel(9)
    with pytest.raises(ClubError, match="找不到第 9 場"):
        club.reschedule(9, WED1, now=NOW)


def test_cancelled_session_cannot_be_cancelled_or_rescheduled():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.cancel(1)
    with pytest.raises(ClubError, match="已經取消"):
        club.cancel(1)
    with pytest.raises(ClubError, match="已經取消"):
        club.reschedule(1, WED2, now=NOW)


def test_cancelled_session_frees_its_time_slot():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.cancel(1)
    club.schedule("第3章", WED1, now=NOW)
    assert club.next_session(NOW).number == 2


def test_upcoming_sessions_sorted_and_filtered():
    club = Club(name="c")
    club.schedule("第4章", WED2, now=NOW)
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第5章", WED3, now=NOW)
    club.cancel(3)
    assert [s.chapter for s in club.upcoming_sessions(NOW)] == ["第3章", "第4章"]


def test_round_trip_dict_with_sessions():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    club.cancel(2)
    restored = Club.from_dict(club.to_dict())
    assert restored.to_dict() == club.to_dict()


def test_old_data_without_sessions_still_loads():
    club = Club.from_dict({"name": "c", "members": []})
    assert club.sessions == []


# 不指定時間時：排在最晚一場的一週後、同一時間


def test_default_start_is_one_week_after_latest_session():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    assert club.default_next_start(NOW) == WED2


def test_default_start_uses_latest_not_last_inserted():
    club = Club(name="c")
    club.schedule("第4章", WED2, now=NOW)
    club.schedule("第3章", WED1, now=NOW)
    assert club.default_next_start(NOW) == WED3


def test_default_start_counts_cancelled_session_as_a_used_week():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    club.schedule("第4章", WED2, now=NOW)
    club.cancel(2)
    assert club.default_next_start(NOW) == WED3


def test_default_start_rolls_forward_past_now():
    club = Club(name="c")
    club.schedule("第3章", WED1, now=NOW)
    later = datetime(2027, 1, 1, 9, 0)  # 已經過了好幾週
    assert club.default_next_start(later) == datetime(2027, 1, 6, 20, 0)


def test_default_start_without_any_session_is_error():
    with pytest.raises(ClubError, match="--at"):
        Club(name="c").default_next_start(NOW)
