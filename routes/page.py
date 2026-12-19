import os

import flask

from APP import app

WEB_DIST = os.path.join(os.path.abspath("page"), "web", "dist")


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def vue_fallback(path):
    # api 前缀直接跳过，交给 api 路由
    if path.startswith("api/"):
        flask.abort(404)

    file_path = os.path.join(WEB_DIST, path)
    if os.path.isfile(file_path):
        return flask.send_from_directory(WEB_DIST, path)
    # SPA 路由 fallback
    return flask.send_from_directory(WEB_DIST, "index.html")
