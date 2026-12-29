from flask import Flask

from .config import configure
from .db import close_db
from .health import health


def create_app():
    app = Flask(__name__, static_folder=None)
    configure(app)
    app.teardown_appcontext(close_db)
    app.register_blueprint(health)
    return app
