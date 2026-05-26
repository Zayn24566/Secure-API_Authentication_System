from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timezone, timedelta
import random

class User(db.Model):
    id             = db.Column(db.Integer, primary_key=True)
    email          = db.Column(db.String(120), unique=True)
    username       = db.Column(db.String(120))
    password_hash  = db.Column(db.String(255))
    otp_code       = db.Column(db.String(10))
    otp_expires_at = db.Column(db.DateTime)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def generate_otp(self):
        self.otp_code       = str(random.randint(100000, 999999))
        self.otp_expires_at = datetime.now(timezone.utc) + timedelta(minutes=5)
        return self.otp_code

    def is_otp_valid(self, code):
        if not self.otp_code or self.otp_code != code:
            return False
        expires = self.otp_expires_at
        if expires.tzinfo is None:
          expires = expires.replace(tzinfo=timezone.utc)
        return datetime.now(timezone.utc) <= expires

    def clear_otp(self):
        self.otp_code       = None
        self.otp_expires_at = None

    def to_dict(self):
        return {
            "id":       self.id,
            "username": self.username,
            "email":    self.email,
        }
