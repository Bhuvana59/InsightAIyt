from flask import Flask
from app.config import Config

def create_app():
    """
    Application factory pattern.
    Instead of creating the Flask app as a global variable,
    we build it inside a function. This makes testing easier
    and avoids circular-import issues as the app grows.
    """
    app = Flask(__name__)
    app.config.from_object(Config)

    # Routes will be registered here in the next steps
    from app.routes import main
    app.register_blueprint(main)

    return app