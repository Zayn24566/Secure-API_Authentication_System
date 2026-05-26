from app import create_app
from models import User

app = create_app()
with app.app_context():
    users = User.query.all()
    if not users:
        print("No users found in DB")
    for u in users:
        print(f"ID: {u.id} | Username: {u.username} | Email: {u.email}")