"""Shared Flask extensions (db, migrate) initialised without the app instance."""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
