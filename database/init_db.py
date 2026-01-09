"""Database initialization and seed data"""

import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.connection import engine, SessionLocal, init_db
from database.models import (
    User, DataSource, UseCase, AlertRule, Dashboard,
    SystemConfig, DataRetentionPolicy, AIModel
)
from database.seeds.seed_users import seed_users
from database.seeds.seed_data_sources import seed_data_sources
from database.seeds.seed_models import seed_models
from database.seeds.seed_config import seed_system_config
from loguru import logger


def initialize_database():
    """Initialize database with schema and seed data"""
    logger.info("Initializing database...")
    
    # Create tables
    logger.info("Creating database tables...")
    init_db()
    
    # Seed data
    db = SessionLocal()
    try:
        # Seed users
        logger.info("Seeding users...")
        seed_users(db)
        
        # Seed data sources
        logger.info("Seeding data sources...")
        seed_data_sources(db)
        
        # Seed AI models
        logger.info("Seeding AI models...")
        seed_models(db)
        
        # Seed system configuration
        logger.info("Seeding system configuration...")
        seed_system_config(db)
        
        db.commit()
        logger.success("Database initialized successfully!")
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error initializing database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()
