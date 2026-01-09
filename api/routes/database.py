"""Enhanced FastAPI endpoints with database integration"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel

from database.connection import get_db
from database import crud

router = APIRouter(prefix="/api/v1", tags=["api"])


# =====================================================
# Pydantic Models (Request/Response)
# =====================================================

class DataSourceCreate(BaseModel):
    source_name: str
    source_type: str
    connection_config: dict
    sync_interval_seconds: int = 300
    created_by: Optional[str] = None


class AnomalyUpdate(BaseModel):
    status: str
    assigned_to: Optional[str] = None
    resolution_notes: Optional[str] = None


class PredictionCreate(BaseModel):
    metric_id: str
    model_id: str
    forecast_timestamp: datetime
    predicted_value: float
    lower_bound: Optional[float] = None
    upper_bound: Optional[float] = None
    confidence_level: float = 0.95
    prediction_horizon: Optional[int] = None


# =====================================================
# Data Sources Endpoints
# =====================================================

@router.get("/data-sources")
def list_data_sources(
    skip: int = 0,
    limit: int = 100,
    source_type: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of data sources"""
    sources = crud.get_data_sources(
        db, skip=skip, limit=limit,
        source_type=source_type,
        is_active=is_active
    )
    return sources


@router.get("/data-sources/{source_id}")
def get_data_source(source_id: str, db: Session = Depends(get_db)):
    """Get data source by ID"""
    source = crud.get_data_source(db, source_id)
    if not source:
        raise HTTPException(status_code=404, detail="Data source not found")
    return source


@router.post("/data-sources")
def create_data_source(source: DataSourceCreate, db: Session = Depends(get_db)):
    """Create new data source"""
    return crud.create_data_source(db, source.dict())


@router.put("/data-sources/{source_id}")
def update_data_source(
    source_id: str,
    source: DataSourceCreate,
    db: Session = Depends(get_db)
):
    """Update data source"""
    updated = crud.update_data_source(db, source_id, source.dict())
    if not updated:
        raise HTTPException(status_code=404, detail="Data source not found")
    return updated


@router.delete("/data-sources/{source_id}")
def delete_data_source(source_id: str, db: Session = Depends(get_db)):
    """Delete data source"""
    deleted = crud.delete_data_source(db, source_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Data source not found")
    return {"status": "deleted"}


@router.get("/data-sources/{source_id}/metrics")
def get_source_metrics(source_id: str, db: Session = Depends(get_db)):
    """Get metrics for a data source"""
    metrics = crud.get_metrics_by_source(db, source_id)
    return metrics


# =====================================================
# Anomalies Endpoints
# =====================================================

@router.get("/anomalies")
def list_anomalies(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    metric_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of anomalies"""
    anomalies = crud.get_anomalies(
        db, skip=skip, limit=limit,
        status=status, severity=severity,
        metric_id=metric_id
    )
    return anomalies


@router.get("/anomalies/{anomaly_id}")
def get_anomaly(anomaly_id: str, db: Session = Depends(get_db)):
    """Get anomaly by ID"""
    anomaly = crud.get_anomaly(db, anomaly_id)
    if not anomaly:
        raise HTTPException(status_code=404, detail="Anomaly not found")
    return anomaly


@router.put("/anomalies/{anomaly_id}")
def update_anomaly(
    anomaly_id: str,
    update: AnomalyUpdate,
    db: Session = Depends(get_db)
):
    """Update anomaly status"""
    updated = crud.update_anomaly_status(
        db, anomaly_id,
        update.status,
        update.assigned_to,
        update.resolution_notes
    )
    if not updated:
        raise HTTPException(status_code=404, detail="Anomaly not found")
    return updated


@router.get("/anomalies/stats")
def get_anomaly_statistics(days: int = 7, db: Session = Depends(get_db)):
    """Get anomaly statistics"""
    return crud.get_anomaly_stats(db, days)


@router.get("/anomalies/recent")
def get_recent_anomalies(limit: int = 10, db: Session = Depends(get_db)):
    """Get recent anomalies"""
    return crud.get_recent_anomalies(db, limit)


# =====================================================
# Predictions Endpoints
# =====================================================

@router.get("/predictions")
def list_predictions(
    skip: int = 0,
    limit: int = 100,
    metric_id: Optional[str] = None,
    model_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get list of predictions"""
    predictions = crud.get_predictions(
        db, skip=skip, limit=limit,
        metric_id=metric_id, model_id=model_id
    )
    return predictions


@router.get("/predictions/{prediction_id}")
def get_prediction(prediction_id: str, db: Session = Depends(get_db)):
    """Get prediction by ID"""
    prediction = crud.get_prediction(db, prediction_id)
    if not prediction:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return prediction


@router.post("/predictions")
def create_prediction(prediction: PredictionCreate, db: Session = Depends(get_db)):
    """Create new prediction"""
    return crud.create_prediction(db, prediction.dict())


@router.put("/predictions/{prediction_id}/actual")
def update_prediction_actual(
    prediction_id: str,
    actual_value: float,
    db: Session = Depends(get_db)
):
    """Update prediction with actual value"""
    updated = crud.update_prediction_actual(db, prediction_id, actual_value)
    if not updated:
        raise HTTPException(status_code=404, detail="Prediction not found")
    return updated


@router.get("/predictions/accuracy/{model_id}")
def get_prediction_accuracy(
    model_id: str,
    days: int = 30,
    db: Session = Depends(get_db)
):
    """Get prediction accuracy metrics"""
    return crud.get_prediction_accuracy(db, model_id, days)


# =====================================================
# AI Models Endpoints
# =====================================================

@router.get("/models")
def list_models(
    skip: int = 0,
    limit: int = 100,
    model_type: Optional[str] = None,
    model_category: Optional[str] = None,
    is_active: Optional[bool] = None,
    db: Session = Depends(get_db)
):
    """Get list of AI models"""
    models = crud.get_models(
        db, skip=skip, limit=limit,
        model_type=model_type,
        model_category=model_category,
        is_active=is_active
    )
    return models


@router.get("/models/{model_id}")
def get_model(model_id: str, db: Session = Depends(get_db)):
    """Get model by ID"""
    model = crud.get_model(db, model_id)
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return model


@router.get("/models/{model_id}/performance")
def get_model_performance(model_id: str, db: Session = Depends(get_db)):
    """Get model performance metrics"""
    return crud.get_model_performance(db, model_id)
