"""Database migration utilities"""

import subprocess
import sys
from loguru import logger


def create_migration(message: str):
    """Create a new migration"""
    try:
        subprocess.run(
            ["alembic", "revision", "--autogenerate", "-m", message],
            check=True
        )
        logger.success(f"Migration created: {message}")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to create migration: {e}")
        sys.exit(1)


def upgrade_database():
    """Upgrade database to latest version"""
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        logger.success("Database upgraded to latest version")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to upgrade database: {e}")
        sys.exit(1)


def downgrade_database(revision: str = "-1"):
    """Downgrade database to previous version"""
    try:
        subprocess.run(["alembic", "downgrade", revision], check=True)
        logger.success(f"Database downgraded to: {revision}")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to downgrade database: {e}")
        sys.exit(1)


def show_current_revision():
    """Show current database revision"""
    try:
        subprocess.run(["alembic", "current"], check=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to show current revision: {e}")
        sys.exit(1)


def show_migration_history():
    """Show migration history"""
    try:
        subprocess.run(["alembic", "history", "--verbose"], check=True)
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to show migration history: {e}")
        sys.exit(1)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Database migration utilities")
    parser.add_argument("command", choices=["create", "upgrade", "downgrade", "current", "history"])
    parser.add_argument("-m", "--message", help="Migration message")
    parser.add_argument("-r", "--revision", default="-1", help="Revision to downgrade to")
    
    args = parser.parse_args()
    
    if args.command == "create":
        if not args.message:
            logger.error("Message required for creating migration")
            sys.exit(1)
        create_migration(args.message)
    elif args.command == "upgrade":
        upgrade_database()
    elif args.command == "downgrade":
        downgrade_database(args.revision)
    elif args.command == "current":
        show_current_revision()
    elif args.command == "history":
        show_migration_history()
