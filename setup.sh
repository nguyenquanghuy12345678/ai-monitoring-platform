#!/bin/bash

# AI Monitoring Platform - Quick Setup Script
# This script sets up the entire full-stack application

set -e  # Exit on error

echo "=========================================="
echo "AI Monitoring Platform - Full Setup"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo -e "\n${YELLOW}[1/7] Checking prerequisites...${NC}"

if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

if ! command -v node &> /dev/null; then
    echo -e "${RED}Error: Node.js is not installed${NC}"
    exit 1
fi

if ! command -v psql &> /dev/null; then
    echo -e "${RED}Error: PostgreSQL is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✓ All prerequisites found${NC}"

# Setup Python virtual environment
echo -e "\n${YELLOW}[2/7] Setting up Python virtual environment...${NC}"

if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source .venv/bin/activate

# Install Python dependencies
echo -e "\n${YELLOW}[3/7] Installing Python dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Setup database
echo -e "\n${YELLOW}[4/7] Setting up PostgreSQL database...${NC}"

# Create database if not exists
psql -U postgres -tc "SELECT 1 FROM pg_database WHERE datname = 'ai_monitoring'" | grep -q 1 || psql -U postgres -c "CREATE DATABASE ai_monitoring"

echo -e "${GREEN}✓ Database created${NC}"

# Copy environment file if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${YELLOW}⚠ Created .env file from template. Please update with your settings.${NC}"
fi

# Initialize database schema and seed data
echo -e "\n${YELLOW}[5/7] Initializing database schema...${NC}"
python database/init_db.py
echo -e "${GREEN}✓ Database initialized with seed data${NC}"

# Setup frontend
echo -e "\n${YELLOW}[6/7] Setting up React frontend...${NC}"
cd frontend

if [ ! -d "node_modules" ]; then
    npm install
    echo -e "${GREEN}✓ Frontend dependencies installed${NC}"
else
    echo -e "${GREEN}✓ Frontend dependencies already installed${NC}"
fi

# Copy frontend environment file if not exists
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${YELLOW}⚠ Created frontend .env file${NC}"
fi

cd ..

# Success message
echo -e "\n${GREEN}=========================================="
echo "✓ Setup Complete!"
echo "==========================================${NC}"

echo -e "\n${YELLOW}Next Steps:${NC}"
echo "1. Update .env files with your configuration"
echo "2. Start the backend:"
echo "   ${GREEN}python api/main.py${NC}"
echo ""
echo "3. In a new terminal, start the frontend:"
echo "   ${GREEN}cd frontend && npm run dev${NC}"
echo ""
echo "4. Open your browser:"
echo "   ${GREEN}Frontend: http://localhost:3000${NC}"
echo "   ${GREEN}API Docs: http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}Default Login:${NC}"
echo "   Username: admin"
echo "   Password: admin123"
echo ""
echo -e "${YELLOW}Documentation:${NC}"
echo "   - FULLSTACK_SETUP.md"
echo "   - PROJECT_SUMMARY.md"
echo ""
echo "Happy monitoring! 🚀"
