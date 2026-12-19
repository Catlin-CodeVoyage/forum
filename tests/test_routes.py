"""routes 模块测试：根级健康检查路由。"""

import APP
import routes

HEALTH_PAYLOAD = {
    "ok": True,
    "service": "yj-forum",
    "db": "ok",
    "s3": "disabled",
}


def test_routes_registered_on_shared_app():
    assert routes.app is APP.app
    rules = {rule.rule for rule in APP.app.url_map.iter_rules()}
    assert "/heathz" in rules


def test_heathz_returns_health_payload():
    client = APP.app.test_client()
    response = client.get("/heathz")
    assert response.status_code == 200
    assert response.get_json() == HEALTH_PAYLOAD


def test_healthz_spelling_is_not_registered():
    """当前路由拼写为 /heathz；/healthz 不应存在（防止误改后测试漏检）。"""
    client = APP.app.test_client()
    assert client.get("/healthz").status_code == 404


def test_heathz_rejects_post():
    client = APP.app.test_client()
    assert client.post("/heathz").status_code == 405
