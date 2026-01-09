"""CRUD operations for anomalies"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, desc
from database.models import DetectedAnomaly, MetricsCatalog, AIModel
from datetime import datetime, timedelta
import uuid


def get_anomaly(db: Session, anomaly_id: str) -> Optional[DetectedAnomaly]:
    """Get anomaly by ID"""
    return db.query(DetectedAnomaly).filter(DetectedAnomaly.id == anomaly_id).first()


def get_anomalies(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    metric_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None
) -> List[DetectedAnomaly]:
    """Get list of anomalies with filters"""
    query = db.query(DetectedAnomaly)
    
    if status:
        query = query.filter(DetectedAnomaly.status == status)
    if severity:
        query = query.filter(DetectedAnomaly.severity == severity)
    if metric_id:
        query = query.filter(DetectedAnomaly.metric_id == metric_id)
    if start_date:
        query = query.filter(DetectedAnomaly.timestamp >= start_date)
    if end_date:
        query = query.filter(DetectedAnomaly.timestamp <= end_date)
    
    return query.order_by(desc(DetectedAnomaly.detected_at)).offset(skip).limit(limit).all()


def create_anomaly(db: Session, anomaly_data: dict) -> DetectedAnomaly:
    """Create new detected anomaly"""
    anomaly = DetectedAnomaly(
        id=uuid.uuid4(),
        detected_at=datetime.utcnow(),
        **anomaly_data
    )
    db.add(anomaly)
    db.commit()
    db.refresh(anomaly)
    return anomaly


def update_anomaly_status(
    db: Session,
    anomaly_id: str,
    status: str,
    assigned_to: Optional[str] = None,
    resolution_notes: Optional[str] = None
) -> Optional[DetectedAnomaly]:
    """Update anomaly status"""
    anomaly = get_anomaly(db, anomaly_id)
    if not anomaly:
        return None
    
    anomaly.status = status
    if assigned_to:
        anomaly.assigned_to = assigned_to
    if resolution_notes:
        anomaly.resolution_notes = resolution_notes
    if status == "resolved":
        anomaly.resolved_at = datetime.utcnow()
    
    db.commit()
    db.refresh(anomaly)
    return anomaly


def get_anomaly_stats(db: Session, days: int = 7) -> dict:
    """Get anomaly statistics"""
    start_date = datetime.utcnow() - timedelta(days=days)
    
    total = db.query(DetectedAnomaly).filter(
        DetectedAnomaly.detected_at >= start_date
    ).count()
    
    by_severity = db.query(
        DetectedAnomaly.severity,
        db.func.count(DetectedAnomaly.id)
    ).filter(
        DetectedAnomaly.detected_at >= start_date
    ).group_by(DetectedAnomaly.severity).all()
    
    by_status = db.query(
        DetectedAnomaly.status,
        db.func.count(DetectedAnomaly.id)
    ).filter(
        DetectedAnomaly.detected_at >= start_date
    ).group_by(DetectedAnomaly.status).all()
    
    return {
        "total": total,
        "by_severity": dict(by_severity),
        "by_status": dict(by_status),
        "period_days": days
    }


def get_recent_anomalies(db: Session, limit: int = 10) -> List[DetectedAnomaly]:
    """Get most recent anomalies"""
    return db.query(DetectedAnomaly).order_by(
        desc(DetectedAnomaly.detected_at)
    ).limit(limit).all()
