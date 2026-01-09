"""Quick start script for database + backend"""

import subprocess
import sys
import os
from pathlib import Path

def main():
    print("=" * 60)
    print("Starting AI Monitoring Platform")
    print("=" * 60)
    
    # Check if database is initialized
    env_path = Path(".env")
    if not env_path.exists():
        print("\n[1/3] Creating .env file...")
        subprocess.run(["copy" if os.name == "nt" else "cp", ".env.example", ".env"], shell=True)
        print("✓ .env created. Please update DATABASE_URL if needed.")
    
    # Initialize database
    print("\n[2/3] Initializing database...")
    try:
        from database.init_db import initialize_database
        initialize_database()
        print("✓ Database initialized with seed data")
    except Exception as e:
        print(f"⚠ Database initialization: {e}")
        print("Continuing anyway...")
    
    # Start FastAPI server
    print("\n[3/3] Starting FastAPI server...")
    print("=" * 60)
    print("API will be available at:")
    print("  • http://localhost:8000")
    print("  • http://localhost:8000/docs (Swagger)")
    print("  • http://localhost:8000/redoc (ReDoc)")
    print("=" * 60)
    print("\nPress Ctrl+C to stop\n")
    
    # Start uvicorn
    os.chdir("api")
    subprocess.run([sys.executable, "main.py"])

if __name__ == "__main__":
    main()
