from datetime import date, datetime, timedelta

import pytest

from bookclub.club import Club
from bookclub.stats import member_stats

BEFORE = datetime(2026, 11, 1, 12, 0)
FIRST = datetime(2026, 11, 4, 20, 0)
LATER = datetime(2026, 12, 31, 12, 0)


def sessions(club, n):
    for i in range(n):
        club.schedule(f"第{i + 1}章", FIRST + timedelta(weeks=i), now=BEFORE)


@pytest.fixture
def club():
    c = Club(name="c")
    for name in ("小明", "小華", "阿美"):
        c.add_member(name, date(2026, 11, 1))
    sessions(c, 4)  # 11/4、11/11、11/18、11/25
    return c


def progress(club, number, entries):
    # 進度只能會前登記，所以用場次開始前的時間
    club.record_progress(number, entries, now=BEFORE)


def row(report, name):
    return next(r for r in report.rows if r.name == name)


def test_absence_counts_only_sessions_with_attendance_taken(club):
    club.record_attendance(1, ["小明", "阿美"], now=LATER)
    club.record_attendance(2, ["小明"], now=LATER)
    # 第 3、4 場沒點名，不算
    report = member_stats(club, LATER)
    assert report.sessions == 4
    assert report.taken == 2
    hua = row(report, "小華")
    assert (hua.absent, hua.attendance_sessions) == (2, 2)
    assert hua.absent_rate == 1.0
    mei = row(report, "阿美")
    assert (mei.absent, mei.attendance_sessions) == (1, 2)
    assert row(report, "小明").absent == 0


def test_not_finished_is_partial_or_not_started_and_unreported_is_separate(club):
    progress(club, 1, {"小明": "done", "小華": "partial", "阿美": "not_started"})
    progress(club, 2, {"小明": "done", "小華": "not_started"})
    report = member_stats(club, LATER)
    hua = row(report, "小華")
    assert (hua.not_finished, hua.unreported, hua.progress_sessions) == (2, 2, 4)
    assert hua.not_finished_rate == 0.5
    mei = row(report, "阿美")
    assert (mei.not_finished, mei.unreported) == (1, 3)
    ming = row(report, "小明")
    assert (ming.not_finished, ming.unreported) == (0, 2)


def test_upcoming_and_cancelled_sessions_are_not_counted(club):
    club.cancel(2)
    report = member_stats(club, datetime(2026, 11, 12, 12, 0))  # 第 1 場已過、第 2 場取消
    assert report.sessions == 1
    assert row(report, "小明").progress_sessions == 1


def test_only_sessions_during_membership_count(club):
    club.remove_member("小華", date(2026, 11, 10))  # 只待過第 1 場
    club.add_member("小華", date(2026, 11, 20))  # 回來後只有第 4 場
    club.add_member("新人", date(2026, 11, 15))  # 第 3、4 場
    for n in range(1, 5):
        club.record_attendance(n, [], now=LATER)
    report = member_stats(club, LATER)
    assert row(report, "小華").attendance_sessions == 2
    assert row(report, "新人").attendance_sessions == 2
    assert row(report, "小明").attendance_sessions == 4


def test_former_members_are_not_listed(club):
    club.remove_member("阿美", date(2026, 12, 1))
    assert [r.name for r in member_stats(club, LATER).rows] == ["小明", "小華"]


def test_last_n_uses_only_most_recent_sessions(club):
    club.record_attendance(1, ["小明"], now=LATER)
    club.record_attendance(4, ["小明", "小華"], now=LATER)
    report = member_stats(club, LATER, last=2)
    assert report.sessions == 2
    assert report.taken == 1
    assert (row(report, "小華").absent, row(report, "小華").attendance_sessions) == (0, 1)


def test_rates_are_none_without_any_sessions(club):
    report = member_stats(club, BEFORE)
    assert report.sessions == 0
    ming = row(report, "小明")
    assert ming.absent_rate is None
    assert ming.not_finished_rate is None


def test_rows_sorted_by_absence_then_not_finished(club):
    club.record_attendance(1, ["小明", "阿美"], now=LATER)
    club.record_attendance(2, ["小明", "阿美"], now=LATER)
    progress(club, 1, {"阿美": "partial", "小明": "done"})
    report = member_stats(club, LATER)
    assert [r.name for r in report.rows] == ["小華", "阿美", "小明"]


def test_members_without_attendance_data_sort_last(club):
    club.add_member("新人", date(2026, 12, 1))  # 沒有任何已過的場次
    club.record_attendance(1, ["小明", "小華", "阿美"], now=LATER)
    assert member_stats(club, LATER).rows[-1].name == "新人"
