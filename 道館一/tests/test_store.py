from datetime import date

import pytest

from bookclub import store
from bookclub.club import Club, ClubError


def test_saved_as_readable_utf8_and_round_trips(tmp_path):
    path = tmp_path / "club.json"
    club = Club(name="週三讀書會")
    club.add_member("小明", today=date(2026, 1, 1))
    store.save(club, path)
    assert "小明" in path.read_text(encoding="utf-8")
    assert store.load(path).to_dict() == club.to_dict()


def test_missing_file_explains_what_to_do(tmp_path):
    with pytest.raises(ClubError, match="網頁首頁建立讀書會"):
        store.load(tmp_path / "nope.json")


def test_corrupt_file_is_reported(tmp_path):
    path = tmp_path / "club.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(ClubError, match="無法讀取"):
        store.load(path)


def test_save_leaves_no_temp_file(tmp_path):
    path = tmp_path / "club.json"
    store.save(Club(name="c"), path)
    assert [p.name for p in tmp_path.iterdir()] == ["club.json"]
