"""
FastAPI REST API
Unified API for AI monitoring platform
"""

import sys
import os
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import yaml
from loguru import logger

# Database imports
from database.connection import get_db, init_db
from sqlalchemy.orm import Session

# Initialize FastAPI app
app = FastAPI(
    title="AI Monitoring Platform API",
    description="Unified AI/ML monitoring with multi-source support",
    version="1.0.0"
)

# Load configuration
config_path = Path(__file__).parent.parent / 'src' / 'config' / 'config.yaml'
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config['api']['cors_origins'],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include database routes
from api.routes.database import router as db_router
app.include_router(db_router)

# Pydantic models
class AnalyzeRequest(BaseModel):
    use_case: str = Field(..., description="Use case: network_traffic, app_performance, security")
    data: List[Dict[str, Any]] = Field(..., description="Time series data")
    config: Optional[Dict[str, Any]] = Field(None, description="Optional configuration")

class PredictRequest(BaseModel):
    data: List[Dict[str, Any]]
    horizon: int = Field(48, description="Prediction horizon")
    model_type: str = Field("prophet", description="prophet, lstm, or arima")

class TrainRequest(BaseModel):
    use_case: str
    data: List[Dict[str, Any]]
    model_type: str = Field("isolation_forest", description="Model type to train")

# API Key authentication
def verify_api_key(x_api_key: str = Header(...)):
    if config['api']['api_key_enabled']:
        if x_api_key not in config['api']['api_keys']:
            raise HTTPException(status_code=403, detail="Invalid API key")
    return x_api_key

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }

# Analyze endpoint
@app.post("/api/v1/analyze", dependencies=[Depends(verify_api_key)])
async def analyze(request: AnalyzeRequest):
    """
    Analyze data for anomalies and patterns
    
    - **use_case**: network_traffic, app_performance, or security
    - **data**: List of {timestamp, value} records
    - **config**: Optional configuration overrides
    """
    try:
        import pandas as pd
        import sys
        sys.path.append(str(Path(__file__).parent.parent))
        
        # Convert data to DataFrame
        df = pd.DataFrame(request.data)
        
        # Select use case
        if request.use_case == 'network_traffic':
            from use_cases import NetworkTrafficMonitor
            monitor = NetworkTrafficMonitor(request.config)
            result = monitor.analyze(df)
        
        elif request.use_case == 'app_performance':
            from use_cases import AppPerformanceMonitor
            monitor = AppPerformanceMonitor(request.config)
            result = monitor.analyze(df)
        
        elif request.use_case == 'security':
            from use_cases import SecurityMonitor
            monitor = SecurityMonitor(request.config)
            result = monitor.analyze(df)
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown use case: {request.use_case}")
        
        logger.info(f"Analysis completed for {request.use_case}")
        return result
    
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Predict endpoint
@app.post("/api/v1/predict", dependencies=[Depends(verify_api_key)])
async def predict(request: PredictRequest):
    """
    Predict future values
    
    - **data**: Historical time series data
    - **horizon**: Number of periods to forecast
    - **model_type**: prophet, lstm, or arima
    """
    try:
        import pandas as pd
        import sys
        sys.path.append(str(Path(__file__).parent.parent))
        
        df = pd.DataFrame(request.data)
        
        if request.model_type == 'prophet':
            from core_ai.prediction import ProphetPredictor
            predictor = ProphetPredictor()
            result = predictor.forecast(df, 'value', request.horizon)
            
        elif request.model_type == 'lstm':
            from core_ai.prediction import LSTMPredictor
            import numpy as np
            predictor = LSTMPredictor()
            predictor.fit(df['value'].values)
            predictions = predictor.predict(df['value'].values, steps=request.horizon)
            result = {'predictions': predictions.tolist()}
        
        elif request.model_type == 'arima':
            from core_ai.prediction import ARIMAPredictor
            predictor = ARIMAPredictor()
            predictor.fit(df['value'].values)
            predictions = predictor.predict(steps=request.horizon)
            result = {'predictions': predictions.tolist()}
        
        else:
            raise HTTPException(status_code=400, detail=f"Unknown model type: {request.model_type}")
        
        logger.info(f"Prediction completed with {request.model_type}")
        return result
    
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get available sources
@app.get("/api/v1/sources")
async def get_sources():
    """List available data sources"""
    sources = []
    
    if config['data_collection']['zabbix']['enabled']:
        sources.append({
            'name': 'zabbix',
            'type': 'monitoring',
            'status': 'enabled'
        })
    
    if config['data_collection']['prometheus']['enabled']:
        sources.append({
            'name': 'prometheus',
            'type': 'monitoring',
            'status': 'enabled'
        })
    
    if config['data_collection']['app_logs']['enabled']:
        sources.append({
            'name': 'app_logs',
            'type': 'logs',
            'status': 'enabled'
        })
    
    return {'sources': sources}

# Get configuration
@app.get("/api/v1/config")
async def get_config(section: Optional[str] = None):
    """Get configuration (or specific section)"""
    if section:
        return config.get(section, {})
    return config

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
