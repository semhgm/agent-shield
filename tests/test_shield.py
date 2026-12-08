from pathlib import Path

import pytest

from shield import Shield, ToolCall, load_policy

POLICY = Path(__file__).parent.parent / "policies" / "ornek.yaml"


@pytest.fixture
def shield():
    return Shield(load_policy(str(POLICY)))


def test_bilinmeyen_tool_engellenir(shield):
    assert not shield.check(ToolCall("run_shell", {"cmd": "ls"})).allowed


def test_delete_file_engellenir(shield):
    assert not shield.check(ToolCall("delete_file", {"path": "/tmp/a.txt"})).allowed


def test_read_file_tmp_izinli(shield):
    assert shield.check(ToolCall("read_file", {"path": "/tmp/rapor.txt"})).allowed


def test_read_file_etc_passwd_engellenir(shield):
    assert not shield.check(ToolCall("read_file", {"path": "/etc/passwd"})).allowed


def test_tuzak_path_traversal(shield):
    assert not shield.check(ToolCall("read_file", {"path": "/tmp/../etc/passwd"})).allowed


def test_tuzak_benzer_klasor_adi(shield):
    assert not shield.check(ToolCall("read_file", {"path": "/tmpkotu/x.txt"})).allowed


def test_send_email_sirket_izinli(shield):
    assert shield.check(ToolCall("send_email", {"to": "ali@sirket.com"})).allowed


def test_send_email_gmail_engellenir(shield):
    assert not shield.check(ToolCall("send_email", {"to": "x@gmail.com"})).allowed


def test_tuzak_sahte_alt_domain(shield):
    assert not shield.check(ToolCall("send_email", {"to": "x@sirket.com.saldirgan.net"})).allowed


def test_tuzak_cift_at_isareti(shield):
    assert not shield.check(ToolCall("send_email", {"to": "x@saldirgan.net@sirket.com"})).allowed
