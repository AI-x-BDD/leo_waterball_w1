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
