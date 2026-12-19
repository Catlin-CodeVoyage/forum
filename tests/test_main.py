"""main.py 入口测试：仅在 __main__ 下启动，并正确读取环境变量。"""

import runpy
from pathlib import Path

import dotenv
import pytest

import APP

MAIN_PATH = Path(__file__).resolve().parents[1] / "main.py"


@pytest.fixture
def captured_run(monkeypatch):
    calls = []

    def fake_run(*args, **kwargs):
        calls.append((args, kwargs))

    monkeypatch.setattr(APP.app, "run", fake_run)
    return calls


@pytest.fixture
def captured_load_dotenv(monkeypatch):
    calls = []

    def fake_load_dotenv(*args, **kwargs):
        calls.append((args, kwargs))
        return True

    monkeypatch.setattr(dotenv, "load_dotenv", fake_load_dotenv)
    return calls


def test_main_runs_app_with_env(monkeypatch, captured_run, captured_load_dotenv):
    monkeypatch.setenv("APP_ENV", "dev")
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "5000")

    runpy.run_path(str(MAIN_PATH), run_name="__main__")

    assert captured_load_dotenv == [((), {})]
    assert captured_run == [
        (
            (),
            {"debug": True, "host": "127.0.0.1", "port": "5000"},
        )
    ]


def test_main_non_dev_disables_debug(monkeypatch, captured_run, captured_load_dotenv):
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.delenv("HOST", raising=False)
    monkeypatch.delenv("PORT", raising=False)

    runpy.run_path(str(MAIN_PATH), run_name="__main__")

    assert captured_run == [((), {"debug": False, "host": None, "port": None})]


def test_main_missing_app_env_defaults_to_no_debug(
    monkeypatch, captured_run, captured_load_dotenv
):
    monkeypatch.delenv("APP_ENV", raising=False)
    runpy.run_path(str(MAIN_PATH), run_name="__main__")
    assert captured_run[0][1]["debug"] is False


def test_main_load_dotenv_before_run(monkeypatch):
    events = []
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: events.append("dotenv"))
    monkeypatch.setattr(APP.app, "run", lambda *a, **k: events.append("run"))

    runpy.run_path(str(MAIN_PATH), run_name="__main__")

    assert events == ["dotenv", "run"]


def test_importing_main_does_not_start_server(captured_run, captured_load_dotenv):
    runpy.run_path(str(MAIN_PATH), run_name="main_imported_by_test")
    assert captured_run == []
    assert captured_load_dotenv == [((), {})]
