"""Quick test script for database operations"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.connection import get_db_context
from database import crud
from loguru import logger


def test_data_sources():
    """Test data sources CRUD"""
    logger.info("Testing data sources...")
    
    with get_db_context() as db:
        # Get all data sources
        sources = crud.get_data_sources(db)
        logger.info(f"Found {len(sources)} data sources:")
        for source in sources:
            logger.info(f"  - {source.source_name} ({source.source_type}) - {source.status}")
        
        # Get metrics for first source
        if sources:
            metrics = crud.get_metrics_by_source(db, str(sources[0].id))
            logger.info(f"  Metrics: {len(metrics)}")


def test_models():
    """Test AI models"""
    logger.info("\nTesting AI models...")
    
    with get_db_context() as db:
        # Get all models
        models = crud.get_models(db)
        logger.info(f"Found {len(models)} AI models:")
        for model in models:
            logger.info(f"  - {model.model_name} ({model.model_type})")
            
            # Get performance
            perf = crud.get_model_performance(db, str(model.id))
            logger.info(f"    Active: {perf.get('is_active')}, Trained: {perf.get('trained_at')}")


def test_anomalies():
    """Test anomalies"""
    logger.info("\nTesting anomalies...")
    
    with get_db_context() as db:
        # Get statistics
        stats = crud.get_anomaly_stats(db, days=30)
        logger.info(f"Anomaly stats (30 days):")
        logger.info(f"  Total: {stats['total']}")
        logger.info(f"  By severity: {stats.get('by_severity', {})}")
        logger.info(f"  By status: {stats.get('by_status', {})}")


def test_predictions():
    """Test predictions"""
    logger.info("\nTesting predictions...")
    
    with get_db_context() as db:
        # Get all predictions
        predictions = crud.get_predictions(db, limit=10)
        logger.info(f"Found {len(predictions)} predictions")


def main():
    """Run all tests"""
    logger.info("=" * 60)
    logger.info("Database CRUD Test")
    logger.info("=" * 60)
    
    try:
        test_data_sources()
        test_models()
        test_anomalies()
        test_predictions()
        
        logger.success("\n✓ All tests completed successfully!")
        
    except Exception as e:
        logger.error(f"\n✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
