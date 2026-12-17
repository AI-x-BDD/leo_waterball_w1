from datetime import date, datetime

import pytest

from bookclub.club import Club, ClubError
from bookclub.reminder import compose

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


def test_reminded_at_is_recorded_and_round_trips(club):
    assert club.sessions[0].reminded_at is None
    club.mark_reminded(1, at=NOW)
    assert club.sessions[0].reminded_at == NOW
    assert Club.from_dict(club.to_dict()).sessions[0].reminded_at == NOW


# 信件內容


def test_message_has_time_chapter_place_and_recipient(club):
    msg = compose(club, club.sessions[0], club.find("小明"), "done")
    assert msg["To"] == "ming@example.com"
    assert "第 1 場" in msg["Subject"]
    body = msg.get_content()
    assert "小明" in body
    assert "2026-12-16（三）20:00" in body
    assert "第3章" in body
    assert "星巴克 2 樓" in body


def test_member_who_finished_gets_no_reading_nudge(club):
    body = compose(club, club.sessions[0], club.find("小明"), "done").get_content()
    assert "先讀完" not in body


@pytest.mark.parametrize(
    "status, says",
    [
        ("partial", "讀了一部分"),
        ("not_started", "還沒開始"),
        ("unreported", "還沒收到你的閱讀進度"),
    ],
)
def test_member_who_has_not_finished_gets_reading_nudge(club, status, says):
    body = compose(club, club.sessions[0], club.find("小華"), status).get_content()
    assert "先讀完" in body
    assert says in body


def test_message_without_place_omits_place_line(club):
    club.reschedule(1, place="", now=NOW)
    body = compose(club, club.sessions[0], club.find("小明"), "done").get_content()
    assert "地點" not in body


# 寄件設定


def test_no_smtp_host_means_cannot_send():
    from bookclub.reminder import sender_from_env

    assert sender_from_env({}) is None
    assert sender_from_env({"BOOKCLUB_SMTP_HOST": "  "}) is None


class FakeSMTP:
    instances: list = []

    def __init__(self, host, port, timeout):
        self.host, self.port = host, port
        self.tls = False
        self.login_as = None
        self.sent = []
        FakeSMTP.instances.append(self)

    def starttls(self):
        self.tls = True

    def login(self, user, password):
        self.login_as = (user, password)

    def send_message(self, msg):
        import smtplib

        if "bad" in msg["To"]:
            raise smtplib.SMTPRecipientsRefused({msg["To"]: (550, b"no such user")})
        self.sent.append(msg)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def test_smtp_sender_uses_starttls_and_reports_failed_recipients(club, monkeypatch):
    import smtplib

    from bookclub.reminder import sender_from_env

    FakeSMTP.instances = []
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)
    send = sender_from_env(
        {
            "BOOKCLUB_SMTP_HOST": "smtp.example.com",
            "BOOKCLUB_SMTP_USER": "host@example.com",
            "BOOKCLUB_SMTP_PASSWORD": "pw",
        }
    )
    session = club.sessions[0]
    club.find("小華").email = "bad@example.com"
    msgs = [compose(club, session, club.find(n), "done") for n in ("小明", "小華")]
    failed = send(msgs)
    server = FakeSMTP.instances[0]
    assert (server.host, server.port, server.tls) == ("smtp.example.com", 587, True)
    assert server.login_as == ("host@example.com", "pw")
    assert [m["To"] for m in server.sent] == ["ming@example.com"]
    assert server.sent[0]["From"] == "host@example.com"
    assert [to for to, _ in failed] == ["bad@example.com"]
