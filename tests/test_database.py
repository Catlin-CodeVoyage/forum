"""database 模块测试：连接池的初始化参数（用替身替代 psycopg_pool，不联网）。"""

import atexit
import importlib
import sys
import types

import pytest


class FakeConnectionPool:
    """记录构造参数，避免测试真正连接数据库。"""

    instances = []

    def __init__(self, conninfo, min_size, max_size):
        self.conninfo = conninfo
        self.min_size = min_size
        self.max_size = max_size
        self.closed = False
        FakeConnectionPool.instances.append(self)

    def close(self):
        self.closed = True


@pytest.fixture
def dbconn(monkeypatch):
    """在替换 psycopg_pool、记录 atexit 的前提下导入 database.DBConn。"""
    FakeConnectionPool.instances = []
    registered = []

    module = types.ModuleType("psycopg_pool")
    module.ConnectionPool = FakeConnectionPool
    monkeypatch.setitem(sys.modules, "psycopg_pool", module)
    monkeypatch.setattr(
        atexit, "register", lambda func, *args, **kwargs: registered.append(func)
    )
    monkeypatch.delenv("CONNPOOLMINSIZE", raising=False)
    monkeypatch.delenv("CONNPOOLMAXSIZE", raising=False)
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql://postgres:secret@localhost:5432/forum"
    )

    sys.modules.pop("database.DBConn", None)
    try:
        reloaded = importlib.import_module("database.DBConn")
        yield reloaded, registered
    finally:
        sys.modules.pop("database.DBConn", None)


def test_dbconn_reads_database_url(dbconn):
    module, _ = dbconn
    assert module.database == "postgresql://postgres:secret@localhost:5432/forum"
    assert FakeConnectionPool.instances[0].conninfo == module.database


def test_dbconn_pool_default_sizes(dbconn):
    _, _ = dbconn
    pool = FakeConnectionPool.instances[0]
    assert pool.min_size == 2
    assert pool.max_size == 10


def test_dbconn_pool_custom_sizes(dbconn, monkeypatch):
    # 环境变量需在导入前设置；清理缓存后重新导入以触发读取
    monkeypatch.setenv("CONNPOOLMINSIZE", "5")
    monkeypatch.setenv("CONNPOOLMAXSIZE", "20")
    sys.modules.pop("database.DBConn", None)
    importlib.import_module("database.DBConn")
    pool = FakeConnectionPool.instances[-1]
    assert pool.min_size == 5
    assert pool.max_size == 20


def test_dbconn_registers_pool_close_with_atexit(dbconn):
    module, registered = dbconn
    pool = FakeConnectionPool.instances[0]
    assert pool.close in registered


def test_database_package_exists():
    import database

    assert database.__name__ == "database"
