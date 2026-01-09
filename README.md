# 🤖 AI Monitoring Platform

**Nền tảng giám sát thông minh đa nguồn với AI/ML**  
Phát hiện bất thường & dự đoán tải mạng cho Zabbix, Prometheus, Application Logs

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

---

## 📋 Mục Lục

- [Tổng Quan](#-tổng-quan)
- [Kiến Trúc Hệ Thống](#-kiến-trúc-hệ-thống)
- [Tính Năng](#-tính-năng)
- [Cài Đặt](#-cài-đặt)
- [Sử Dụng](#-sử-dụng)
- [API Documentation](#-api-documentation)
- [Use Cases](#-use-cases)
- [Đánh Giá & So Sánh](#-đánh-giá--so-sánh)

---

## 🎯 Tổng Quan

**AI Monitoring Platform** là nền tảng giám sát thông minh sử dụng AI/ML để:

✅ **Phát hiện bất thường** (Anomaly Detection) - Isolation Forest, LSTM Autoencoder  
✅ **Dự đoán tải mạng** (Prediction) - Prophet, LSTM, ARIMA  
✅ **Đa nguồn dữ liệu** - Zabbix, Prometheus, Application Logs  
✅ **Tích hợp dễ dàng** - REST API, Zabbix Sender, Webhooks  
✅ **Cảnh báo thông minh** - Email, Slack, Webhook

### 🎓 Phù Hợp Cho

- ✅ Đồ án / Luận văn tốt nghiệp
- ✅ Nghiên cứu AI/ML trong network monitoring
- ✅ Triển khai thực tế giám sát hệ thống

---

## 🏗 Kiến Trúc Hệ Thống

### Kiến Trúc 3 Lớp (Modular & Scalable)

```
┌─────────────────────────────────────────────────────────────┐
│                    DATA SOURCES                              │
│  Zabbix  │  Prometheus  │  App Logs  │  NetFlow  │  Custom  │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              INGESTION LAYER (Adapters)                      │
│  • BaseAdapter (Unified Interface)                           │
│  • ZabbixAdapter      • PrometheusAdapter                    │
│  • AppLogAdapter      • Extensible for new sources           │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                 CORE AI ENGINE                               │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Anomaly Detection│  │   Prediction     │                 │
│  │ • Isolation Forest│  │ • Prophet       │                 │
│  │ • LSTM Autoencoder│  │ • LSTM          │                 │
│  │ • One-Class SVM  │  │ • ARIMA         │                 │
│  └──────────────────┘  └──────────────────┘                │
│                                                              │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │  Preprocessing   │  │   Evaluation     │                 │
│  │ • Clean          │  │ • Metrics        │                 │
│  │ • Resample       │  │ • Validation     │                 │
│  │ • Feature Eng.   │  └──────────────────┘                │
│  └──────────────────┘                                       │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│                  USE CASE LAYER                              │
│  • Network Traffic Monitor                                   │
│  • Application Performance Monitor                           │
│  • Security Monitor                                          │
│  • Custom Use Cases (Extensible)                            │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│              INTEGRATION & OUTPUT                            │
│  • REST API (FastAPI)                                       │
│  • Zabbix Sender                                            │
│  • Alert Manager (Email, Slack, Webhook)                    │
│  • Grafana Dashboard                                         │
└─────────────────────────────────────────────────────────────┘
```

### Ưu Điểm Kiến Trúc

1. **Độc lập nguồn dữ liệu**: Core AI không phụ thuộc Zabbix
2. **Plug & Play**: Thêm nguồn mới chỉ cần implement BaseAdapter
3. **Tái sử dụng**: Use cases khác nhau dùng chung AI Engine
4. **Dễ bảo vệ**: Kiến trúc rõ ràng, phân tầng chuẩn

---

## ✨ Tính Năng

### 1. Anomaly Detection (Phát hiện bất thường)

| Mô Hình | Ưu Điểm | Use Case |
|---------|---------|----------|
| **Isolation Forest** | Nhanh, không cần nhãn, phù hợp high-dim data | Network traffic, Server metrics |
| **LSTM Autoencoder** | Học pattern phức tạp, temporal dependencies | Time series patterns, Sequential data |
| **One-Class SVM** | Kernel methods, clear boundary | Small datasets, Classification |

### 2. Prediction (Dự đoán)

| Mô Hình | Ưu Điểm | Use Case |
|---------|---------|----------|
| **Prophet** | Auto seasonality, trend detection, robust | Long-term forecasting (24-48h) |
| **LSTM** | Deep learning, complex patterns | Multi-step ahead, Non-linear patterns |
| **ARIMA** | Statistical, fast, interpretable | Short-term, Stationary data |

### 3. Multi-Source Support

- ✅ **Zabbix**: API integration, real-time metrics
- ✅ **Prometheus**: PromQL queries, time-range data
- ✅ **Application Logs**: JSON, syslog, custom formats
- ✅ **Extensible**: Thêm nguồn mới dễ dàng

---

## 🚀 Cài Đặt

### Yêu Cầu Hệ Thống

- Python 3.11+
- 4GB RAM minimum
- Docker & Docker Compose (optional)

### Cài Đặt Cơ Bản

```bash
# Clone repository
git clone <repository-url>
cd ai-monitoring-platform

# Tạo virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# hoặc
venv\Scripts\activate     # Windows

# Cài đặt dependencies
pip install -r requirements.txt

# Copy environment config
cp .env.example .env

# Chỉnh sửa config
nano src/config/config.yaml
```

### Cài Đặt với Docker

```bash
# Build và start tất cả services
docker-compose up -d

# Check logs
docker-compose logs -f ai-monitoring-api

# Stop services
docker-compose down
```

---

## 📖 Sử Dụng

### 1. Thu Thập Dữ Liệu

```python
from ingestion import ZabbixAdapter, PrometheusAdapter
from datetime import datetime, timedelta

# Zabbix
zabbix_adapter = ZabbixAdapter({
    'api_url': 'http://localhost/zabbix/api_jsonrpc.php',
    'username': 'Admin',
    'password': 'zabbix'
})

data = zabbix_adapter.get_data(
    metrics=['net.if.in[eth0]', 'net.if.out[eth0]'],
    start_time=datetime.now() - timedelta(days=7),
    end_time=datetime.now()
)

print(f"Collected {len(data)} records")
```

### 2. Phát Hiện Bất Thường

```python
from core_ai.anomaly import IsolationForestDetector
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer

# Preprocess
preprocessor = DataPreprocessor()
df_clean = preprocessor.preprocess(data)

# Feature engineering
feature_engineer = FeatureEngineer()
df_features = feature_engineer.engineer_features(df_clean)

# Train & detect
detector = IsolationForestDetector({'contamination': 0.02})
detector.fit(df_features[feature_cols].values)

result = detector.detect_anomalies(df_features[feature_cols].values)
print(f"Detected {result['anomaly_count']} anomalies")
```

### 3. Dự Đoán Tải Mạng

```python
from core_ai.prediction import ProphetPredictor

predictor = ProphetPredictor()
forecast = predictor.forecast(
    df_clean,
    target_column='value',
    forecast_horizon=48  # 48 periods ahead
)

print(forecast['forecast'])
```

### 4. Use Case: Network Traffic Monitoring

```python
from use_cases import NetworkTrafficMonitor

monitor = NetworkTrafficMonitor({
    'anomaly_sensitivity': 'medium',
    'forecast_horizon': 48
})

# Analyze
result = monitor.analyze(data)
print(f"Anomalies: {result['anomalies']['count']}")
print(f"Predictions: {result['predictions']['horizon']} periods")
```

### 5. Training Models

```bash
# Train anomaly detection models
python scripts/train_anomaly.py

# Train prediction models
python scripts/train_prediction.py

# Run full pipeline
bash scripts/run_pipeline.sh  # Linux/Mac
scripts\run_pipeline.bat      # Windows
```

### 6. Start API Server

```bash
# Development mode
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn api.main:app --workers 4 --host 0.0.0.0 --port 8000
```

Access API docs: http://localhost:8000/docs

---

## 🔌 API Documentation

### Authentication

```bash
# All API calls require API key
curl -H "X-API-Key: dev-key-12345" http://localhost:8000/health
```

### Endpoints

#### 1. Analyze Data

```bash
POST /api/v1/analyze
```

**Request:**
```json
{
  "use_case": "network_traffic",
  "data": [
    {"timestamp": "2026-01-09T10:00:00", "value": 1250.5},
    {"timestamp": "2026-01-09T10:05:00", "value": 1180.3}
  ],
  "config": {
    "anomaly_sensitivity": "medium"
  }
}
```

**Response:**
```json
{
  "use_case": "network_traffic",
  "anomalies": {
    "count": 5,
    "percentage": 2.5,
    "indices": [12, 45, 78, 102, 156]
  },
  "predictions": {
    "horizon": 48,
    "forecast": [...]
  }
}
```

#### 2. Predict Future Values

```bash
POST /api/v1/predict
```

**Request:**
```json
{
  "data": [...],
  "horizon": 48,
  "model_type": "prophet"
}
```

#### 3. Get Available Sources

```bash
GET /api/v1/sources
```

---

## 🎯 Use Cases

### 1. Network Traffic Monitoring

**Mục tiêu**: Giám sát băng thông, phát hiện DDoS, dự đoán tải

```python
from use_cases import NetworkTrafficMonitor

monitor = NetworkTrafficMonitor()
result = monitor.analyze(traffic_data)
```

**Metrics**: `bandwidth_in`, `bandwidth_out`, `packet_loss`, `latency`

### 2. Application Performance Monitoring

**Mục tiêu**: Giám sát response time, error rate, SLA violations

```python
from use_cases import AppPerformanceMonitor

monitor = AppPerformanceMonitor({
    'sla_threshold': {
        'response_time_ms': 500,
        'error_rate_percent': 1.0
    }
})
result = monitor.analyze(app_data, metric_type='response_time')
```

### 3. Security Monitoring

**Mục tiêu**: Phát hiện login bất thường, suspicious connections

```python
from use_cases import SecurityMonitor

monitor = SecurityMonitor({'alert_priority': 'high'})
result = monitor.analyze(security_data, security_metric='login_attempts')
```

---

## 📊 Đánh Giá & So Sánh

### Metrics for Anomaly Detection

```python
from core_ai.evaluation import AnomalyMetrics

metrics = AnomalyMetrics.calculate(y_true, y_pred)
```

**Output:**
```
{
  "precision": 0.85,
  "recall": 0.78,
  "f1_score": 0.81,
  "false_positive_rate": 0.02
}
```

### Metrics for Prediction

```python
from core_ai.evaluation import PredictionMetrics

metrics = PredictionMetrics.calculate(y_true, y_pred)
```

**Output:**
```
{
  "rmse": 12.5,
  "mae": 8.3,
  "mape": 5.2,
  "r2_score": 0.92
}
```

### So Sánh Các Mô Hình (Example)

| Mô Hình | Precision | Recall | F1-Score | Training Time |
|---------|-----------|--------|----------|---------------|
| Isolation Forest | 0.85 | 0.78 | 0.81 | 2s |
| LSTM Autoencoder | 0.88 | 0.82 | 0.85 | 5min |
| One-Class SVM | 0.82 | 0.75 | 0.78 | 10s |

---

## 📂 Cấu Trúc Thư Mục

```
ai-monitoring-platform/
├── data/                      # Dữ liệu
│   ├── raw/                   # Dữ liệu gốc
│   ├── processed/             # Dữ liệu đã xử lý
│   └── labels/                # Nhãn (nếu có)
│
├── ingestion/                 # Thu thập dữ liệu
│   └── adapters/              # Adapters cho các nguồn
│       ├── base_adapter.py
│       ├── zabbix_adapter.py
│       ├── prometheus_adapter.py
│       └── app_log_adapter.py
│
├── core_ai/                   # Core AI Engine
│   ├── anomaly/               # Phát hiện bất thường
│   ├── prediction/            # Dự đoán
│   ├── preprocessing/         # Tiền xử lý
│   └── evaluation/            # Đánh giá
│
├── use_cases/                 # Use cases cụ thể
│   ├── network_traffic.py
│   ├── app_performance.py
│   └── security_monitor.py
│
├── api/                       # REST API
│   └── main.py
│
├── integration/               # Tích hợp
│   ├── zabbix_sender.py
│   ├── alert_manager.py
│   └── webhook_handler.py
│
├── models/                    # Model đã train
│   ├── anomaly/
│   └── prediction/
│
├── notebooks/                 # Jupyter notebooks
│   ├── exploratory.ipynb
│   └── anomaly_test.ipynb
│
├── scripts/                   # Scripts tự động
│   ├── train_anomaly.py
│   ├── train_prediction.py
│   └── run_pipeline.sh
│
├── src/config/                # Configuration
│   └── config.yaml
│
├── requirements.txt           # Dependencies
├── docker-compose.yml         # Docker setup
└── README.md                  # Documentation
```

---

## 🧪 Testing

```bash
# Run tests
pytest tests/

# With coverage
pytest --cov=core_ai tests/
```

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork repository
2. Create feature branch
3. Commit changes
4. Submit pull request

---

## 📝 License

MIT License - see [LICENSE](LICENSE) file

---

## 👨‍💻 Author

**AI Monitoring Platform**  
Developed for thesis/research project

---

## 📚 References

1. **Isolation Forest**: Liu et al. (2008) - "Isolation Forest"
2. **LSTM**: Hochreiter & Schmidhuber (1997) - "Long Short-Term Memory"
3. **Prophet**: Taylor & Letham (2018) - "Forecasting at Scale"
4. **Zabbix API**: https://www.zabbix.com/documentation/
5. **Prometheus**: https://prometheus.io/docs/

---

## 🎓 Phù Hợp Cho Luận Văn

### Chương 3: Thiết Kế & Triển Khai

✅ Kiến trúc hệ thống rõ ràng  
✅ Thuật toán AI/ML có cơ sở khoa học  
✅ So sánh nhiều mô hình  
✅ Đánh giá định lượng (metrics)  
✅ Triển khai thực tế (Docker, API)

### Chương 4: Kết Quả & Đánh Giá

✅ Dataset thật từ Zabbix  
✅ Metrics đầy đủ (Precision, Recall, F1, RMSE, MAE)  
✅ So sánh với rule-based traditional  
✅ Case study cụ thể

---

**Chúc thành công với đồ án/luận văn! 🎉**
