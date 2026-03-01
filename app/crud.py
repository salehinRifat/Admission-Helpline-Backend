from .models import User
from .database import SessionLocal

def authenticate_user(username: str, password: str):
    # Placeholder: implement hashing and verification
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username==username).first()
        if not user:
            return None
        # In real app: verify hash
        if password == 'password':
            return user
        return None
    finally:
        db.close()
