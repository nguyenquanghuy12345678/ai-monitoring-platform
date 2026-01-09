# 🚀 Quick Start - Full-Stack AI Monitoring Platform

## Prerequisites
- Python 3.12+
- Node.js 18+
- PostgreSQL 14+

## One-Command Setup

### Windows
```bash
setup.bat
```

### Linux/Mac
```bash
chmod +x setup.sh
./setup.sh
```

This will:
1. ✅ Create Python virtual environment
2. ✅ Install all Python dependencies
3. ✅ Create PostgreSQL database
4. ✅ Initialize schema with 15+ tables
5. ✅ Seed initial data (users, models, etc.)
6. ✅ Install frontend dependencies
7. ✅ Setup environment files

## Start Services

### Terminal 1 - Backend API
```bash
# Windows
.venv\Scripts\activate
python api\main.py

# Linux/Mac
source .venv/bin/activate
python api/main.py
```

**Backend running at:** http://localhost:8000
- API Docs: http://localhost:8000/docs

### Terminal 2 - Frontend
```bash
cd frontend
npm run dev
```

**Frontend running at:** http://localhost:3000

## Default Login
```
Username: admin
Password: admin123
```

## What You Get

### 📊 Database
- 15+ PostgreSQL tables
- 100+ seed records
- Full relationships
- Optimized indexes

### 🎨 Frontend
- 7 complete pages
- Material-UI dark theme
- Real-time charts
- Type-safe API

### 🤖 Backend
- 6 AI models
- REST API
- Multi-source ingestion
- Alert management

## Documentation
- 📖 [FULLSTACK_SETUP.md](FULLSTACK_SETUP.md) - Complete setup guide
- 📊 [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - What we built
- 🏗️ [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture
- ⚡ [QUICKSTART.md](QUICKSTART.md) - Quick start guide

## Next Steps
1. Update `.env` with your configuration
2. Configure data sources (Zabbix, Prometheus)
3. Train AI models
4. Create dashboards

---

**Need help?** Check the full documentation or open an issue.
