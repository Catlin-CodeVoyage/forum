"""Tools.log 测试：级别配色、大小写归一化与格式。"""

import pytest

import Tools


class FrozenTime:
    """固定时间源，避免断言依赖当前时间。"""

    @staticmethod
    def localtime():
        return "localtime-marker"

    @staticmethod
    def strftime(fmt, value):
        assert fmt == "%Y-%m-%d %H:%M:%S"
        assert value == "localtime-marker"
        return "2026-12-19 08:00:00"


@pytest.fixture(autouse=True)
def frozen_time(monkeypatch):
    monkeypatch.setattr(Tools, "time", FrozenTime)


@pytest.mark.parametrize(
    ("level", "color", "shown_level"),
    [
        ("INFO", "\033[32m", "INFO"),
        ("DEBUG", "\033[37m", "DEBUG"),
        ("ERROR", "\033[31m", "ERROR"),
        ("WARNING", "\033[33m", "WARNING"),
    ],
)
def test_log_uses_level_color(capsys, level, color, shown_level):
    Tools.log("EmailAPI", "发送邮件", level)
    expected = (
        f"{color}[2026-12-19 08:00:00] [EmailAPI] [{shown_level}] 发送邮件\033[0m\n"
    )
    assert capsys.readouterr().out == expected


def test_log_default_level_is_info(capsys):
    Tools.log("APP", "hello")
    out = capsys.readouterr().out
    assert out.startswith("\033[32m[2026-12-19 08:00:00] [APP] [INFO] hello")
    assert out.endswith("\033[0m\n")


def test_log_level_is_case_insensitive(capsys):
    Tools.log("APP", "hello", "error")
    out = capsys.readouterr().out
    assert "\033[31m" in out
    assert "[ERROR]" in out


def test_log_unknown_level_falls_back_to_reset(capsys):
    Tools.log("APP", "hello", "TRACE")
    expected = "\033[0m[2026-12-19 08:00:00] [APP] [TRACE] hello\033[0m\n"
    assert capsys.readouterr().out == expected


def test_log_keeps_from_model_and_message(capsys):
    Tools.log("MyModel", "多行\n消息", "INFO")
    out = capsys.readouterr().out
    assert "[MyModel]" in out
    assert "多行\n消息" in out
