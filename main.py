import flask
from dotenv import load_dotenv

load_dotenv()

app = flask.Flask("Luo Forum")

if __name__ == '__main__':
    app.run()
