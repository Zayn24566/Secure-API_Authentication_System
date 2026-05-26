from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail

db   = SQLAlchemy()
mail = Mail()

BLOCKLIST = set() # [cite: 5]