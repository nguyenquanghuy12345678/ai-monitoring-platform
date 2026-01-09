# 🏗️ Full-Stack Architecture Diagram

## System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          REACT FRONTEND (Port 3000)                     │
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                │
│  │  Dashboard   │  │  Anomalies   │  │  Predictions │                │
│  └──────────────┘  └──────────────┘  └──────────────┘                │
│                                                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                │
│  │ Data Sources │  │  AI Models   │  │    Alerts    │                │
│  └──────────────┘  └──────────────┘  └──────────────┘                │
│                                                                         │
│  Material-UI • React Router • React Query • Recharts                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                           Axios HTTP/WebSocket
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         FastAPI BACKEND (Port 8000)                     │
│                                                                         │
│  ┌────────────────────────────────────────────────────────────┐       │
│  │                      REST API Layer                        │       │
│  │  • Authentication  • CORS  • Request Validation            │       │
│  └────────────────────────────────────────────────────────────┘       │
│                                    │                                   │
│  ┌─────────────────┬──────────────┴──────────────┬──────────────────┐│
│  │                 │                             │                  ││
│  │  Use Cases      │    Core AI Engine          │   Integration    ││
│  │  ┌───────────┐  │    ┌─────────────────┐    │   ┌───────────┐  ││
│  │  │ Network   │  │    │ Anomaly Models  │    │   │  Alerts   │  ││
│  │  │ Traffic   │  │    │ • IsolationForest│   │   │  Manager  │  ││
│  │  ├───────────┤  │    │ • LSTM AE       │    │   ├───────────┤  ││
│  │  │   App     │  │    │ • OCSVM         │    │   │  Webhook  │  ││
│  │  │Performance│  │    └─────────────────┘    │   │  Handler  │  ││
│  │  ├───────────┤  │    ┌─────────────────┐    │   ├───────────┤  ││
│  │  │ Security  │  │    │Prediction Models│    │   │  Zabbix   │  ││
│  │  │ Monitor   │  │    │ • Prophet       │    │   │  Sender   │  ││
│  │  └───────────┘  │    │ • LSTM Pred     │    │   └───────────┘  ││
│  │                 │    │ • ARIMA         │    │                  ││
│  │                 │    └─────────────────┘    │                  ││
│  └─────────────────┴─────────────────────────┬─┴──────────────────┘│
│                                               │                     │
│  ┌────────────────────────────────────────────┴──────────────────┐ │
│  │                    Data Ingestion Layer                        │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │ │
│  │  │   Zabbix    │  │ Prometheus  │  │   App Logs  │           │ │
│  │  │   Adapter   │  │   Adapter   │  │   Adapter   │           │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘           │ │
│  └────────────────────────────────────────────────────────────────┘ │
│                                                                       │
│  SQLAlchemy ORM • Pydantic • Loguru                                  │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                            Database Connection Pool
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      PostgreSQL DATABASE (Port 5432)                    │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                        Core Tables                                │ │
│  │  • users (4 default)        • api_keys                           │ │
│  │  • data_sources (3 seeded)  • metrics_catalog (5 metrics)        │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                      Time-Series Tables                           │ │
│  │  • raw_metrics (optimized with indexes)                          │ │
│  │  • processed_metrics (engineered features)                       │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                        AI Tables                                  │ │
│  │  • ai_models (6 models)     • model_training_history             │ │
│  │  • model_evaluation         • detected_anomalies                 │ │
│  │  • predictions                                                    │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                      Application Tables                           │ │
│  │  • use_cases                • alert_rules                         │ │
│  │  • alerts                   • alert_notifications                 │ │
│  │  • dashboards               • dashboard_widgets                   │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  ┌──────────────────────────────────────────────────────────────────┐ │
│  │                      System Tables                                │ │
│  │  • audit_logs               • system_config                       │ │
│  │  • data_retention_policies                                        │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│  Views: v_active_anomalies • v_latest_metrics • v_model_performance   │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                            External Integrations
                                    │
            ┌───────────────────────┼───────────────────────┐
            │                       │                       │
            ▼                       ▼                       ▼
    ┌───────────────┐      ┌───────────────┐      ┌───────────────┐
    │    Zabbix     │      │  Prometheus   │      │     Email     │
    │  Monitoring   │      │   Metrics     │      │     SMTP      │
    └───────────────┘      └───────────────┘      └───────────────┘
            │                       │                       │
            ▼                       ▼                       ▼
    ┌───────────────┐      ┌───────────────┐      ┌───────────────┐
    │  Application  │      │   Grafana     │      │     Slack     │
    │     Logs      │      │  Dashboard    │      │   Webhook     │
    └───────────────┘      └───────────────┘      └───────────────┘
```

## Data Flow

### 1. Ingestion Flow
```
External Source → Adapter → Normalize → raw_metrics → Preprocess → processed_metrics
```

### 2. Anomaly Detection Flow
```
processed_metrics → AI Model (IF/LSTM/OCSVM) → detected_anomalies → Alert Rules → alerts
```

### 3. Prediction Flow
```
processed_metrics → AI Model (Prophet/LSTM/ARIMA) → predictions → Dashboard
```

### 4. Alert Flow
```
detected_anomalies → Alert Rules → alerts → alert_notifications → Email/Slack/Webhook
```

### 5. Frontend Flow
```
User Action → React Component → API Client → FastAPI → SQLAlchemy → PostgreSQL
```

## Technology Stack Summary

### Frontend (React)
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite 5
- **UI Library**: Material-UI 5
- **State**: React Query + Zustand
- **Charts**: Recharts 2
- **HTTP**: Axios

### Backend (Python)
- **Framework**: FastAPI
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 14+
- **ML**: TensorFlow, scikit-learn, Prophet
- **Async**: Uvicorn
- **Logging**: Loguru

### Database (PostgreSQL)
- **Tables**: 15+
- **Indexes**: 25+
- **Views**: 3
- **Triggers**: 6
- **Extensions**: uuid-ossp, pg_trgm

## Key Features by Layer

### Frontend Layer
✅ 7 complete pages
✅ Material-UI dark theme
✅ Real-time data updates
✅ Interactive charts
✅ Responsive design
✅ Type-safe API client

### Backend Layer
✅ REST API with Swagger
✅ 6 AI/ML models
✅ Multi-source ingestion
✅ Alert management
✅ Use case templates
✅ Real-time processing

### Database Layer
✅ 15+ normalized tables
✅ Time-series optimized
✅ Full-text search
✅ Audit logging
✅ Data retention policies
✅ JSONB flexibility

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Production Setup                        │
│                                                             │
│  ┌────────────┐      ┌────────────┐      ┌────────────┐   │
│  │   Nginx    │      │  Gunicorn  │      │ PostgreSQL │   │
│  │  (Frontend)│──────│  (Backend) │──────│   Master   │   │
│  │   :80/443  │      │    :8000   │      │   :5432    │   │
│  └────────────┘      └────────────┘      └────────────┘   │
│                                                   │         │
│                                          ┌────────────┐     │
│                                          │ PostgreSQL │     │
│                                          │   Replica  │     │
│                                          └────────────┘     │
│                                                             │
│  Load Balancer • Redis Cache • Background Workers          │
└─────────────────────────────────────────────────────────────┘
```

## Security Layers

1. **Frontend**: HTTPS, CSP, XSS Protection
2. **API**: JWT Auth, CORS, Rate Limiting
3. **Database**: SSL, Row-Level Security, Encryption
4. **Network**: Firewall, VPN, Private Subnets

---

**Architecture designed for scale, security, and maintainability** 🏗️
