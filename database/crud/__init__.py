"""CRUD operations package"""

from .data_sources import (
    get_data_source,
    get_data_sources,
    create_data_source,
    update_data_source,
    delete_data_source,
    get_metrics_by_source,
    create_metric,
)

from .anomalies import (
    get_anomaly,
    get_anomalies,
    create_anomaly,
    update_anomaly_status,
    get_anomaly_stats,
    get_recent_anomalies,
)

from .predictions import (
    get_prediction,
    get_predictions,
    create_prediction,
    update_prediction_actual,
    get_prediction_accuracy,
)

from .models import (
    get_model,
    get_models,
    create_model,
    update_model,
    create_training_history,
    update_training_history,
    create_model_evaluation,
    get_model_performance,
)

__all__ = [
    # Data sources
    'get_data_source',
    'get_data_sources',
    'create_data_source',
    'update_data_source',
    'delete_data_source',
    'get_metrics_by_source',
    'create_metric',
    # Anomalies
    'get_anomaly',
    'get_anomalies',
    'create_anomaly',
    'update_anomaly_status',
    'get_anomaly_stats',
    'get_recent_anomalies',
    # Predictions
    'get_prediction',
    'get_predictions',
    'create_prediction',
    'update_prediction_actual',
    'get_prediction_accuracy',
    # Models
    'get_model',
    'get_models',
    'create_model',
    'update_model',
    'create_training_history',
    'update_training_history',
    'create_model_evaluation',
    'get_model_performance',
]
