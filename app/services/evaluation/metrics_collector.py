"""Metrics collector for tracking performance metrics."""

from typing import Any, Dict, List, Optional
import uuid
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.metric import Metric


class MetricsCollector:
    """Collector for performance and quality metrics."""

    def __init__(self, db: Session):
        """Initialize metrics collector.

        Args:
            db: Database session
        """
        self.db = db

    def record_metric(
        self,
        metric_type: str,
        metric_name: str,
        metric_value: float,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
        execution_log_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Record a metric.

        Args:
            metric_type: Type of metric (accuracy, latency, cost, etc.)
            metric_name: Name of the metric
            metric_value: Metric value
            agent_id: Associated agent ID
            workflow_id: Associated workflow ID
            conversation_id: Associated conversation ID
            execution_log_id: Associated execution log ID
            metadata: Additional metadata

        Returns:
            Metric ID
        """
        metric = Metric(
            agent_id=uuid.UUID(agent_id) if agent_id else None,
            workflow_id=uuid.UUID(workflow_id) if workflow_id else None,
            conversation_id=uuid.UUID(conversation_id) if conversation_id else None,
            execution_log_id=uuid.UUID(execution_log_id) if execution_log_id else None,
            metric_type=metric_type,
            metric_name=metric_name,
            metric_value=metric_value,
            metadata=metadata or {},
        )
        self.db.add(metric)
        self.db.commit()
        return str(metric.id)

    def get_metrics(
        self,
        metric_type: Optional[str] = None,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
        conversation_id: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        """Get metrics with filters.

        Args:
            metric_type: Filter by metric type
            agent_id: Filter by agent ID
            workflow_id: Filter by workflow ID
            conversation_id: Filter by conversation ID
            start_date: Filter by start date
            end_date: Filter by end date
            limit: Maximum number of metrics to return

        Returns:
            List of metric dicts
        """
        query = self.db.query(Metric)

        if metric_type:
            query = query.filter(Metric.metric_type == metric_type)
        if agent_id:
            query = query.filter(Metric.agent_id == uuid.UUID(agent_id))
        if workflow_id:
            query = query.filter(Metric.workflow_id == uuid.UUID(workflow_id))
        if conversation_id:
            query = query.filter(Metric.conversation_id == uuid.UUID(conversation_id))
        if start_date:
            query = query.filter(Metric.created_at >= start_date)
        if end_date:
            query = query.filter(Metric.created_at <= end_date)

        metrics = query.order_by(Metric.created_at.desc()).limit(limit).all()
        return [metric.to_dict() for metric in metrics]

    def get_aggregate_metrics(
        self,
        metric_type: str,
        agent_id: Optional[str] = None,
        workflow_id: Optional[str] = None,
    ) -> Dict[str, float]:
        """Get aggregate statistics for metrics.

        Args:
            metric_type: Type of metric
            agent_id: Filter by agent ID
            workflow_id: Filter by workflow ID

        Returns:
            Dictionary with min, max, avg, count
        """
        from sqlalchemy import func

        query = self.db.query(
            func.min(Metric.metric_value).label("min"),
            func.max(Metric.metric_value).label("max"),
            func.avg(Metric.metric_value).label("avg"),
            func.count(Metric.id).label("count"),
        ).filter(Metric.metric_type == metric_type)

        if agent_id:
            query = query.filter(Metric.agent_id == uuid.UUID(agent_id))
        if workflow_id:
            query = query.filter(Metric.workflow_id == uuid.UUID(workflow_id))

        result = query.first()

        return {
            "min": float(result.min) if result.min else 0.0,
            "max": float(result.max) if result.max else 0.0,
            "avg": float(result.avg) if result.avg else 0.0,
            "count": int(result.count) if result.count else 0,
        }

