from datetime import date

import pytest

from bookclub.club import Club, ClubError

D1 = date(2026, 1, 1)
D2 = date(2026, 2, 1)
D3 = date(2026, 3, 1)


def test_new_club_has_no_members():
    club = Club(name="週三讀書會")
    assert club.active_members() == []


def test_add_member_makes_them_active():
    club = Club(name="週三讀書會")
    club.add_member("小明", today=D1)
    assert [m.name for m in club.active_members()] == ["小明"]


def test_add_strips_whitespace():
    club = Club(name="c")
    club.add_member("  小明  ", today=D1)
    assert club.active_members()[0].name == "小明"


def test_add_rejects_empty_name():
    club = Club(name="c")
    with pytest.raises(ClubError):
        club.add_member("   ", today=D1)


def test_add_active_member_twice_is_error():
    club = Club(name="c")
    club.add_member("小明", today=D1)
    with pytest.raises(ClubError, match="已經是成員"):
        club.add_member("小明", today=D2)


def test_remove_member_keeps_record_but_not_active():
    club = Club(name="c")
    club.add_member("小明", today=D1)
    club.remove_member("小明", today=D2)
    assert club.active_members() == []
    member = club.find("小明")
    assert member is not None
    assert member.periods[-1].left == D2


def test_remove_unknown_member_is_error():
    club = Club(name="c")
    with pytest.raises(ClubError, match="找不到"):
        club.remove_member("小明", today=D1)


def test_remove_already_left_member_is_error():
    club = Club(name="c")
    club.add_member("小明", today=D1)
    club.remove_member("小明", today=D2)
    with pytest.raises(ClubError, match="已經離開"):
        club.remove_member("小明", today=D3)


def test_rejoin_reuses_record_and_adds_period():
    club = Club(name="c")
    club.add_member("小明", today=D1)
    club.remove_member("小明", today=D2)
    rejoined = club.add_member("小明", today=D3)
    assert rejoined is True
    member = club.find("小明")
    assert len(club.members) == 1
    assert [(p.joined, p.left) for p in member.periods] == [(D1, D2), (D3, None)]


def test_active_members_sorted_by_latest_join():
    club = Club(name="c")
    club.add_member("小華", today=D2)
    club.add_member("小明", today=D1)
    assert [m.name for m in club.active_members()] == ["小明", "小華"]


def test_round_trip_dict():
    club = Club(name="c")
    club.add_member("小明", today=D1)
    club.remove_member("小明", today=D2)
    club.add_member("小華", today=D3)
    restored = Club.from_dict(club.to_dict())
    assert restored.to_dict() == club.to_dict()
