import json

import pytest

from bookclub.cli import main


@pytest.fixture
def data(tmp_path):
    return tmp_path / "club.json"


def run(data, *args):
    return main(["--data", str(data), *args])


def test_init_creates_file(data, capsys):
    assert run(data, "init", "週三讀書會") == 0
    saved = json.loads(data.read_text(encoding="utf-8"))
    assert saved["name"] == "週三讀書會"
    assert saved["members"] == []


def test_init_refuses_to_overwrite(data, capsys):
    run(data, "init", "A")
    assert run(data, "init", "B") == 1
    assert "已經存在" in capsys.readouterr().err
    assert json.loads(data.read_text(encoding="utf-8"))["name"] == "A"


def test_commands_before_init_explain_what_to_do(data, capsys):
    assert run(data, "list") == 1
    assert "init" in capsys.readouterr().err


def test_add_remove_list_flow(data, capsys):
    run(data, "init", "週三讀書會")
    assert run(data, "add", "小明") == 0
    assert run(data, "add", "小華") == 0
    assert run(data, "remove", "小明") == 0
    capsys.readouterr()

    assert run(data, "list") == 0
    out = capsys.readouterr().out
    assert "小華" in out
    assert "小明" not in out
    assert "1 人" in out


def test_list_all_shows_left_members(data, capsys):
    run(data, "init", "c")
    run(data, "add", "小明")
    run(data, "remove", "小明")
    capsys.readouterr()
    run(data, "list", "--all")
    out = capsys.readouterr().out
    assert "小明" in out
    assert "已離開" in out


def test_rejoin_message(data, capsys):
    run(data, "init", "c")
    run(data, "add", "小明")
    run(data, "remove", "小明")
    capsys.readouterr()
    run(data, "add", "小明")
    assert "回來" in capsys.readouterr().out


def test_error_exit_code_and_stderr(data, capsys):
    run(data, "init", "c")
    assert run(data, "remove", "不存在的人") == 1
    assert "找不到" in capsys.readouterr().err


def test_data_saved_as_readable_utf8(data):
    run(data, "init", "c")
    run(data, "add", "小明")
    assert "小明" in data.read_text(encoding="utf-8")


def test_corrupt_file_is_reported_not_crashed(data, capsys):
    data.write_text("{not json", encoding="utf-8")
    assert run(data, "list") == 1
    assert "無法讀取" in capsys.readouterr().err


# 場次：用遠在未來的日期，測試才不會因為今天的日期而失效。


def test_next_without_sessions_says_so(data, capsys):
    run(data, "init", "c")
    capsys.readouterr()
    assert run(data, "next") == 0
    assert "還沒有排定" in capsys.readouterr().out


def test_schedule_and_next_flow(data, capsys):
    run(data, "init", "c")
    assert run(data, "schedule", "第4章", "--at", "2099-01-14 20:00") == 0
    assert run(data, "schedule", "第3章", "--at", "2099-01-07 20:00") == 0
    capsys.readouterr()

    assert run(data, "next") == 0
    out = capsys.readouterr().out
    assert "2099-01-07" in out
    assert "20:00" in out
    assert "第3章" in out
    assert "第4章" not in out


def test_schedule_without_time_goes_one_week_after_latest(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00")
    capsys.readouterr()
    assert run(data, "schedule", "第4章") == 0
    assert "2099-01-14（三）20:00" in capsys.readouterr().out


def test_first_schedule_without_time_explains_what_to_do(data, capsys):
    run(data, "init", "c")
    capsys.readouterr()
    assert run(data, "schedule", "第3章") == 1
    assert "第一場請指定" in capsys.readouterr().err


def test_bad_datetime_format_is_explained(data, capsys):
    run(data, "init", "c")
    capsys.readouterr()
    assert run(data, "schedule", "第3章", "--at", "下週三") == 1
    assert "YYYY-MM-DD HH:MM" in capsys.readouterr().err


def test_reschedule_and_cancel_flow(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00")
    run(data, "schedule", "第4章", "--at", "2099-01-14 20:00")
    assert run(data, "reschedule", "1", "--at", "2099-01-08 19:30") == 0
    capsys.readouterr()
    run(data, "next")
    assert "2099-01-08（四）19:30" in capsys.readouterr().out

    assert run(data, "cancel", "1") == 0
    capsys.readouterr()
    run(data, "next")
    out = capsys.readouterr().out
    assert "第4章" in out
    assert "第3章" not in out


def test_sessions_lists_upcoming_and_all(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00")
    run(data, "schedule", "第4章", "--at", "2099-01-14 20:00")
    run(data, "cancel", "2")
    capsys.readouterr()

    assert run(data, "sessions") == 0
    out = capsys.readouterr().out
    assert "第3章" in out
    assert "第4章" not in out

    assert run(data, "sessions", "--all") == 0
    out = capsys.readouterr().out
    assert "第4章" in out
    assert "已取消" in out


def test_cancel_unknown_session_is_error(data, capsys):
    run(data, "init", "c")
    capsys.readouterr()
    assert run(data, "cancel", "9") == 1
    assert "找不到第 9 場" in capsys.readouterr().err


def test_place_shown_and_carried_over(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00", "--place", "星巴克 2 樓")
    run(data, "schedule", "第4章")
    run(data, "cancel", "1")
    capsys.readouterr()
    run(data, "next")
    out = capsys.readouterr().out
    assert "第4章" in out
    assert "星巴克 2 樓" in out


def test_reschedule_place_only(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00", "--place", "咖啡廳")
    assert run(data, "reschedule", "1", "--place", "線上 meet.google.com/abc") == 0
    capsys.readouterr()
    run(data, "next")
    out = capsys.readouterr().out
    assert "2099-01-07（三）20:00" in out
    assert "線上 meet.google.com/abc" in out


def test_reschedule_without_options_is_error(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00")
    capsys.readouterr()
    assert run(data, "reschedule", "1") == 1
    assert "時間或地點" in capsys.readouterr().err


def test_session_without_place_shows_no_place_label(data, capsys):
    run(data, "init", "c")
    run(data, "schedule", "第3章", "--at", "2099-01-07 20:00")
    capsys.readouterr()
    run(data, "next")
    assert "地點" not in capsys.readouterr().out
