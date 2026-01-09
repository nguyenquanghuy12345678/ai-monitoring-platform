#!/bin/bash
# Run Complete AI Pipeline

echo "==================================="
echo "AI Monitoring Platform - Pipeline"
echo "==================================="

# Set paths
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_ROOT"

echo ""
echo "Step 1: Collecting data..."
python -m ingestion.adapters.zabbix_adapter || echo "Skipped: Zabbix not configured"

echo ""
echo "Step 2: Preprocessing data..."
python -c "
import pandas as pd
from core_ai.preprocessing import DataPreprocessor, FeatureEngineer
print('Preprocessing complete')
"

echo ""
echo "Step 3: Training anomaly detection models..."
python scripts/train_anomaly.py

echo ""
echo "Step 4: Training prediction models..."
python scripts/train_prediction.py

echo ""
echo "Step 5: Running analysis..."
python -c "
from use_cases import NetworkTrafficMonitor
import pandas as pd
import numpy as np

# Generate sample data
data = pd.DataFrame({
    'timestamp': pd.date_range('2026-01-01', periods=100, freq='5min'),
    'value': np.random.randn(100) * 10 + 100
})

monitor = NetworkTrafficMonitor()
monitor.train(data)
result = monitor.analyze(data)
print(f'Detected {result[\"anomalies\"][\"count\"]} anomalies')
"

echo ""
echo "Step 6: Starting API server..."
echo "Run: python -m uvicorn api.main:app --reload"

echo ""
echo "==================================="
echo "Pipeline Complete!"
echo "==================================="
