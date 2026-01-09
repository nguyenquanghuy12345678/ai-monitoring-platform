"""CRUD operations for data sources"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
from database.models import DataSource, MetricsCatalog
from datetime import datetime
import uuid


def get_data_source(db: Session, source_id: str) -> Optional[DataSource]:
    """Get data source by ID"""
    return db.query(DataSource).filter(DataSource.id == source_id).first()


def get_data_sources(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    source_type: Optional[str] = None,
    is_active: Optional[bool] = None
) -> List[DataSource]:
    """Get list of data sources with filters"""
    query = db.query(DataSource)
    
    if source_type:
        query = query.filter(DataSource.source_type == source_type)
    if is_active is not None:
        query = query.filter(DataSource.is_active == is_active)
    
    return query.offset(skip).limit(limit).all()


def create_data_source(db: Session, source_data: dict) -> DataSource:
    """Create new data source"""
    data_source = DataSource(
        id=uuid.uuid4(),
        **source_data
    )
    db.add(data_source)
    db.commit()
    db.refresh(data_source)
    return data_source


def update_data_source(db: Session, source_id: str, source_data: dict) -> Optional[DataSource]:
    """Update data source"""
    data_source = get_data_source(db, source_id)
    if not data_source:
        return None
    
    for key, value in source_data.items():
        setattr(data_source, key, value)
    
    db.commit()
    db.refresh(data_source)
    return data_source


def delete_data_source(db: Session, source_id: str) -> bool:
    """Delete data source"""
    data_source = get_data_source(db, source_id)
    if not data_source:
        return False
    
    db.delete(data_source)
    db.commit()
    return True


def update_sync_status(db: Session, source_id: str, status: str, last_sync: datetime = None):
    """Update data source sync status"""
    data_source = get_data_source(db, source_id)
    if data_source:
        data_source.status = status
        if last_sync:
            data_source.last_sync = last_sync
        db.commit()


def get_metrics_by_source(db: Session, source_id: str) -> List[MetricsCatalog]:
    """Get all metrics for a data source"""
    return db.query(MetricsCatalog).filter(
        MetricsCatalog.data_source_id == source_id
    ).all()


def create_metric(db: Session, metric_data: dict) -> MetricsCatalog:
    """Create new metric in catalog"""
    metric = MetricsCatalog(
        id=uuid.uuid4(),
        **metric_data
    )
    db.add(metric)
    db.commit()
    db.refresh(metric)
    return metric
