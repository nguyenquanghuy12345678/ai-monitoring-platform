"""CRUD operations for predictions"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database.models import Prediction
from datetime import datetime
import uuid


def get_prediction(db: Session, prediction_id: str) -> Optional[Prediction]:
    """Get prediction by ID"""
    return db.query(Prediction).filter(Prediction.id == prediction_id).first()


def get_predictions(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    metric_id: Optional[str] = None,
    model_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> List[Prediction]:
    """Get list of predictions with filters"""
    query = db.query(Prediction)
    
    if metric_id:
        query = query.filter(Prediction.metric_id == metric_id)
    if model_id:
        query = query.filter(Prediction.model_id == model_id)
    if start_date:
        query = query.filter(Prediction.forecast_timestamp >= start_date)
    if end_date:
        query = query.filter(Prediction.forecast_timestamp <= end_date)
    
    return query.order_by(desc(Prediction.generated_at)).offset(skip).limit(limit).all()


def create_prediction(db: Session, prediction_data: dict) -> Prediction:
    """Create new prediction"""
    prediction = Prediction(
        id=uuid.uuid4(),
        generated_at=datetime.utcnow(),
        **prediction_data
    )
    db.add(prediction)
    db.commit()
    db.refresh(prediction)
    return prediction


def update_prediction_actual(
    db: Session,
    prediction_id: str,
    actual_value: float
) -> Optional[Prediction]:
    """Update prediction with actual value and calculate error"""
    prediction = get_prediction(db, prediction_id)
    if not prediction:
        return None
    
    prediction.actual_value = actual_value
    prediction.error = abs(prediction.predicted_value - actual_value)
    
    db.commit()
    db.refresh(prediction)
    return prediction


def get_prediction_accuracy(db: Session, model_id: str, days: int = 30) -> dict:
    """Calculate prediction accuracy metrics"""
    from datetime import timedelta
    start_date = datetime.utcnow() - timedelta(days=days)
    
    predictions = db.query(Prediction).filter(
        Prediction.model_id == model_id,
        Prediction.generated_at >= start_date,
        Prediction.actual_value.isnot(None)
    ).all()
    
    if not predictions:
        return {"error": "No predictions with actual values found"}
    
    errors = [p.error for p in predictions if p.error is not None]
    
    return {
        "count": len(predictions),
        "mean_error": sum(errors) / len(errors) if errors else 0,
        "max_error": max(errors) if errors else 0,
        "min_error": min(errors) if errors else 0,
        "period_days": days
    }
