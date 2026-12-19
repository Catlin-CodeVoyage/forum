import flask

import routes.API  # noqa: F401
import routes.error  # noqa: F401
import routes.page  # noqa: F401
from APP import app


@app.route("/heathz")
def heathz():
    return flask.jsonify(
        {"ok": True, "service": "yj-forum", "db": "ok", "s3": "disabled"}
    )
