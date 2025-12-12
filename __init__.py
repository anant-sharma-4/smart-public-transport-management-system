from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from .config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app(config_class=Config):
    app = Flask(__name__, template_folder="templates")
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message_category = "info"

    from .routes import bp as main_bp
    app.register_blueprint(main_bp)

    try:
        from .auth import auth_bp
        app.register_blueprint(auth_bp, url_prefix="/auth")
    except Exception as e:
        app.logger.error(f"Failed to register auth blueprint: {e}")

    try:
        from .admin import admin_bp
        app.register_blueprint(admin_bp, url_prefix="/admin")
    except Exception as e:
        app.logger.error(f"Failed to register admin blueprint: {e}")

    return app

from .models import User
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
