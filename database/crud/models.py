"""CRUD operations for AI models"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database.models import AIModel, ModelTrainingHistory, ModelEvaluation
from datetime import datetime
import uuid


def get_model(db: Session, model_id: str) -> Optional[AIModel]:
    """Get AI model by ID"""
    return db.query(AIModel).filter(AIModel.id == model_id).first()


def get_models(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    model_type: Optional[str] = None,
    model_category: Optional[str] = None,
    is_active: Optional[bool] = None
) -> List[AIModel]:
    """Get list of AI models with filters"""
    query = db.query(AIModel)
    
    if model_type:
        query = query.filter(AIModel.model_type == model_type)
    if model_category:
        query = query.filter(AIModel.model_category == model_category)
    if is_active is not None:
        query = query.filter(AIModel.is_active == is_active)
    
    return query.offset(skip).limit(limit).all()


def create_model(db: Session, model_data: dict) -> AIModel:
    """Create new AI model"""
    model = AIModel(
        id=uuid.uuid4(),
        **model_data
    )
    db.add(model)
    db.commit()
    db.refresh(model)
    return model


def update_model(db: Session, model_id: str, model_data: dict) -> Optional[AIModel]:
    """Update AI model"""
    model = get_model(db, model_id)
    if not model:
        return None
    
    for key, value in model_data.items():
        setattr(model, key, value)
    
    db.commit()
    db.refresh(model)
    return model


def create_training_history(db: Session, training_data: dict) -> ModelTrainingHistory:
    """Create training history record"""
    history = ModelTrainingHistory(
        id=uuid.uuid4(),
        started_at=datetime.utcnow(),
        **training_data
    )
    db.add(history)
    db.commit()
    db.refresh(history)
    return history


def update_training_history(
    db: Session,
    history_id: str,
    status: str,
    training_metrics: Optional[dict] = None,
    error_message: Optional[str] = None
) -> Optional[ModelTrainingHistory]:
    """Update training history"""
    history = db.query(ModelTrainingHistory).filter(
        ModelTrainingHistory.id == history_id
    ).first()
    
    if not history:
        return None
    
    history.status = status
    history.completed_at = datetime.utcnow()
    if training_metrics:
        history.training_metrics = training_metrics
    if error_message:
        history.error_message = error_message
    
    db.commit()
    db.refresh(history)
    return history


def create_model_evaluation(db: Session, evaluation_data: dict) -> ModelEvaluation:
    """Create model evaluation record"""
    evaluation = ModelEvaluation(
        id=uuid.uuid4(),
        evaluated_at=datetime.utcnow(),
        **evaluation_data
    )
    db.add(evaluation)
    db.commit()
    db.refresh(evaluation)
    return evaluation


def get_model_performance(db: Session, model_id: str) -> dict:
    """Get model performance metrics"""
    model = get_model(db, model_id)
    if not model:
        return {"error": "Model not found"}
    
    latest_evaluation = db.query(ModelEvaluation).filter(
        ModelEvaluation.model_id == model_id
    ).order_by(desc(ModelEvaluation.evaluated_at)).first()
    
    training_count = db.query(ModelTrainingHistory).filter(
        ModelTrainingHistory.model_id == model_id,
        ModelTrainingHistory.status == "success"
    ).count()
    
    return {
        "model_name": model.model_name,
        "model_type": model.model_type,
        "is_active": model.is_active,
        "trained_at": model.trained_at,
        "training_count": training_count,
        "latest_evaluation": latest_evaluation.metrics if latest_evaluation else None,
        "evaluated_at": latest_evaluation.evaluated_at if latest_evaluation else None
    }
