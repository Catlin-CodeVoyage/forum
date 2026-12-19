"""APP 模块测试：Flask 应用实例的基础属性。"""

import flask

import APP


def test_app_is_flask_instance():
    assert isinstance(APP.app, flask.Flask)


def test_app_name():
    assert APP.app.name == "Luo Forum"


def test_unknown_path_returns_404():
    client = APP.app.test_client()
    assert client.get("/not-exist").status_code == 404
