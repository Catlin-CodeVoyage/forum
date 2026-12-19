from APP import app


@app.errorhandler(404)
def not_found(error):
    return "404 Not Found", 404


@app.errorhandler(500)
def server_error(e):
    return (
        "Sorry, Some error with us, you can try reload page or contact the developer via email at 3890320020@qq.com",
        500,
    )
