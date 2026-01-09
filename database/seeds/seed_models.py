"""Seed data for AI models"""

from sqlalchemy.orm import Session
from database.models import AIModel, User
from datetime import datetime
import uuid


def seed_models(db: Session):
    """Seed initial AI models"""
    
    # Check if models already exist
    if db.query(AIModel).count() > 0:
        return
    
    # Get admin user
    admin = db.query(User).filter_by(username="admin").first()
    
    models = [
        # Anomaly detection models
        AIModel(
            id=uuid.uuid4(),
            model_name="Isolation Forest - Network Traffic",
            model_type="isolation_forest",
            model_category="anomaly_detection",
            version="1.0.0",
            model_path="models/anomaly/isolation_forest_network_v1.pkl",
            hyperparameters={
                "contamination": 0.02,
                "n_estimators": 100,
                "max_samples": "auto"
            },
            training_config={
                "features": ["value", "rolling_mean_5", "rolling_std_5"],
                "scaling": "standard"
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        ),
        AIModel(
            id=uuid.uuid4(),
            model_name="LSTM Autoencoder - System Metrics",
            model_type="lstm_autoencoder",
            model_category="anomaly_detection",
            version="1.0.0",
            model_path="models/anomaly/lstm_autoencoder_v1.h5",
            hyperparameters={
                "sequence_length": 50,
                "encoding_dim": 16,
                "threshold": 2.5
            },
            training_config={
                "epochs": 50,
                "batch_size": 32,
                "optimizer": "adam"
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        ),
        AIModel(
            id=uuid.uuid4(),
            model_name="One-Class SVM - Application Performance",
            model_type="ocsvm",
            model_category="anomaly_detection",
            version="1.0.0",
            model_path="models/anomaly/ocsvm_app_v1.pkl",
            hyperparameters={
                "kernel": "rbf",
                "nu": 0.05,
                "gamma": "scale"
            },
            training_config={
                "features": ["value", "lag_1", "lag_2", "hour_of_day"],
                "scaling": "minmax"
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        ),
        # Prediction models
        AIModel(
            id=uuid.uuid4(),
            model_name="Prophet - Network Load Forecasting",
            model_type="prophet",
            model_category="prediction",
            version="1.0.0",
            model_path="models/prediction/prophet_network_v1.pkl",
            hyperparameters={
                "seasonality_mode": "multiplicative",
                "changepoint_prior_scale": 0.05
            },
            training_config={
                "periods": 24,
                "freq": "H",
                "include_history": True
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        ),
        AIModel(
            id=uuid.uuid4(),
            model_name="LSTM Predictor - Traffic Volume",
            model_type="lstm_predictor",
            model_category="prediction",
            version="1.0.0",
            model_path="models/prediction/lstm_predictor_v1.h5",
            hyperparameters={
                "sequence_length": 24,
                "units": 64,
                "dropout": 0.2
            },
            training_config={
                "epochs": 100,
                "batch_size": 32,
                "validation_split": 0.2
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        ),
        AIModel(
            id=uuid.uuid4(),
            model_name="ARIMA - CPU Load Prediction",
            model_type="arima",
            model_category="prediction",
            version="1.0.0",
            model_path="models/prediction/arima_cpu_v1.pkl",
            hyperparameters={
                "order": [5, 1, 2],
                "seasonal_order": [1, 1, 1, 24]
            },
            training_config={
                "method": "mle",
                "trend": "c"
            },
            is_active=True,
            trained_at=datetime.utcnow(),
            trained_by=admin.id if admin else None
        )
    ]
    
    db.add_all(models)
