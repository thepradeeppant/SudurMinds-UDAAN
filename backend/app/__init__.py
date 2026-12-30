from flask import Flask

from .commands import register_commands
from .config import configure
from .db import close_db
from .health import health
from .monitoring import install
from .routes import api
from .security import install_security


def create_app():
    app = Flask(__name__, static_folder=None)
    configure(app)
    app.teardown_appcontext(close_db)
    app.register_blueprint(health)
    install(app)
    install_security(app)
    app.register_blueprint(api, url_prefix="/api")
    register_commands(app)
    return app
