import time


def log(FromModel, message, level="INFO"):
    """
    level :
            INFO       color:green
            DEBUG      color:White
            ERROR      color:Red
            WARNING    color:Yellow
    """
    color_map = {
        "INFO": "\033[32m",
        "DEBUG": "\033[37m",
        "ERROR": "\033[31m",
        "WARNING": "\033[33m",
    }

    reset = "\033[0m"
    color = color_map.get(level.upper(), reset)

    t = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    print(f"{color}[{t}] [{FromModel}] [{level.upper()}] {message}{reset}")
