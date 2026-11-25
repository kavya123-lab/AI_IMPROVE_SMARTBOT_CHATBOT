from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# These are created here (not inside app.py) so that models.py, auth.py,
# and chat.py can all import them without needing to import app.py itself,
# which would create a circular import (app.py needs those files too).

db = SQLAlchemy()

login_manager = LoginManager()
# If someone tries to access a @login_required page without being logged in,
# Flask-Login redirects them to this route automatically.
login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to continue."
