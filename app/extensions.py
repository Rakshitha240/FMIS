"""Flask extensions, created here and initialised in ``create_app``.

Keeping extension objects in one module avoids circular imports between the
application factory, models and routes.
"""

from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

# Note: user loading, login_view and login messages are added in Phase 2
# together with authentication.
