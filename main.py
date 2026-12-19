from dotenv import load_dotenv

load_dotenv()

import os

import APP
import routes  # noqa: F401 - 导入以注册路由

if __name__ == "__main__":
    APP.app.run(
        debug=os.getenv("APP_ENV") == "dev",
        host=os.getenv("HOST"),
        port=os.getenv("PORT"),
    )
