"""Seed data for users"""

from sqlalchemy.orm import Session
from database.models import User, APIKey
from datetime import datetime
import uuid
import hashlib


def hash_password(password: str) -> str:
    """Simple password hashing (use proper bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()


def seed_users(db: Session):
    """Seed initial users"""
    
    # Check if users already exist
    if db.query(User).count() > 0:
        return
    
    users = [
        User(
            id=uuid.uuid4(),
            username="admin",
            email="admin@ai-monitoring.com",
            password_hash=hash_password("admin123"),
            full_name="System Administrator",
            role="admin",
            is_active=True
        ),
        User(
            id=uuid.uuid4(),
            username="analyst",
            email="analyst@ai-monitoring.com",
            password_hash=hash_password("analyst123"),
            full_name="Data Analyst",
            role="analyst",
            is_active=True
        ),
        User(
            id=uuid.uuid4(),
            username="operator",
            email="operator@ai-monitoring.com",
            password_hash=hash_password("operator123"),
            full_name="System Operator",
            role="operator",
            is_active=True
        ),
        User(
            id=uuid.uuid4(),
            username="viewer",
            email="viewer@ai-monitoring.com",
            password_hash=hash_password("viewer123"),
            full_name="Viewer User",
            role="viewer",
            is_active=True
        )
    ]
    
    db.add_all(users)
    db.flush()
    
    # Create API key for admin
    api_key = APIKey(
        user_id=users[0].id,
        key_name="Admin API Key",
        api_key="admin_" + str(uuid.uuid4()).replace("-", ""),
        is_active=True
    )
    
    db.add(api_key)
