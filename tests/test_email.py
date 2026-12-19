"""EmailAPIs 测试：环境变量读取与 SMTP 发送流程（不联网）。"""

import importlib
import smtplib

import pytest

import EmailAPIs as email_module
import Tools

SMTP_ENV = {
    "SMTP_ENABLED": "true",
    "SMTP_HOST": "smtp.example.com",
    "SMTP_PORT": "2525",
    "SMTP_USER": "sender@example.com",
    "SMTP_PASSWORD": "secret",
    "SMTP_FROM_NAME": "妖精论坛",
}


class FakeSMTP:
    """记录构造参数、登录凭据与发出的邮件。"""

    instances = []

    def __init__(self, host, port):
        self.host = host
        self.port = port
        self.logged_in = None
        self.message = None
        FakeSMTP.instances.append(self)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def login(self, user, password):
        self.logged_in = (user, password)

    def send_message(self, message):
        self.message = message


@pytest.fixture
def smtp_env(monkeypatch):
    """设置完整 SMTP 环境变量，测试结束后由 monkeypatch 还原。"""
    for key, value in SMTP_ENV.items():
        monkeypatch.setenv(key, value)
    return email_module


@pytest.fixture
def fake_smtp(monkeypatch):
    FakeSMTP.instances = []
    monkeypatch.setattr(smtplib, "SMTP", FakeSMTP)
    return FakeSMTP


# ---------------------------------------------------------------- 初始化


def test_init_reads_env(smtp_env):
    mailer = smtp_env.EmailAPIs()
    assert mailer.OpenEmail is True
    assert mailer.EmailHost == "smtp.example.com"
    assert mailer.EmailPort == 2525
    assert mailer.EmailUser == "sender@example.com"
    assert mailer.SMTPPassword == "secret"
    assert mailer.SenderName == "妖精论坛"


def test_init_logs_debug_message(smtp_env, monkeypatch):
    calls = []
    monkeypatch.setattr(Tools, "log", lambda *args: calls.append(args))
    smtp_env.EmailAPIs()
    assert calls == [
        ("Email", "Init Env Arg", "DEBUG"),
        ("Email", "Email unopen", "DEBUG"),
    ]


def test_init_skips_unopen_log_when_disabled(smtp_env, monkeypatch):
    calls = []
    monkeypatch.setenv("SMTP_ENABLED", "false")
    monkeypatch.setattr(Tools, "log", lambda *args: calls.append(args))
    smtp_env.EmailAPIs()
    assert calls == [("Email", "Init Env Arg", "DEBUG")]


def test_init_requires_int_port(smtp_env, monkeypatch):
    monkeypatch.setenv("SMTP_PORT", "not-a-port")
    with pytest.raises(ValueError):
        smtp_env.EmailAPIs()


def test_smtp_enabled_defaults_to_true(smtp_env, monkeypatch):
    monkeypatch.delenv("SMTP_ENABLED", raising=False)
    assert smtp_env.EmailAPIs().OpenEmail is True


@pytest.mark.parametrize("value", ["true", "TRUE", "True"])
def test_smtp_enabled_accepts_true_case_insensitive(smtp_env, monkeypatch, value):
    monkeypatch.setenv("SMTP_ENABLED", value)
    assert smtp_env.EmailAPIs().OpenEmail is True


@pytest.mark.parametrize("value", ["false", "FALSE", "0", "no", ""])
def test_smtp_enabled_rejects_other_values(smtp_env, monkeypatch, value):
    monkeypatch.setenv("SMTP_ENABLED", value)
    assert smtp_env.EmailAPIs().OpenEmail is False


# ---------------------------------------------------------------- 发送


def test_send_skipped_when_email_disabled(smtp_env, monkeypatch, fake_smtp):
    monkeypatch.setenv("SMTP_ENABLED", "false")
    mailer = smtp_env.EmailAPIs()
    mailer.send("<p>hello</p>", "to@example.com")
    assert fake_smtp.instances == []


def test_send_builds_html_message(smtp_env, fake_smtp):
    mailer = smtp_env.EmailAPIs()
    mailer.send("<p>你好</p>", "to@example.com", title="测试标题")

    assert len(fake_smtp.instances) == 1
    server = fake_smtp.instances[0]
    assert server.host == "smtp.example.com"
    assert server.port == 2525
    assert server.logged_in == ("sender@example.com", "secret")

    message = server.message
    assert message["Subject"] == "测试标题"
    assert message["From"] == "sender@example.com"
    assert message["To"] == "to@example.com"
    assert message.get_content_type() == "text/html"
    assert message.get_content_charset() == "utf-8"
    assert message.get_payload(decode=True).decode("utf-8") == "<p>你好</p>"


def test_send_uses_default_title_from_import_time(smtp_env, fake_smtp, monkeypatch):
    """title 默认值在模块导入时求值：重载模块后再发送应使用当时的 SMTP_FROM_NAME。"""
    with monkeypatch.context() as patch:
        patch.setenv("SMTP_FROM_NAME", "默认标题")
        reloaded = importlib.reload(email_module)
        mailer = reloaded.EmailAPIs()
        mailer.send("<p>x</p>", "to@example.com")
        assert fake_smtp.instances[-1].message["Subject"] == "默认标题"

    # 环境已还原，重新加载模块，避免 default 参数残留测试值
    importlib.reload(email_module)


def test_send_passes_missing_host_through(smtp_env, fake_smtp):
    """OpenEmail 为真时即便主机未配置也会尝试建连，由 smtplib 报错（当前行为）。"""
    mailer = smtp_env.EmailAPIs()
    mailer.EmailHost = None
    mailer.EmailPort = 2525
    mailer.send("<p>x</p>", "to@example.com")
    server = fake_smtp.instances[0]
    assert server.host is None
    assert server.port == 2525
