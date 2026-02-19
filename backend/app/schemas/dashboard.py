from typing import List, Dict, Any
from pydantic import BaseModel

class StatMetric(BaseModel):
    name: str # e.g. "Total Documents"
    value: int
    change: float # % change from last period

class ChartDataPoint(BaseModel):
    name: str
    value: int
    
class DashboardStats(BaseModel):
    total_documents: int
    total_phi_detected: int
    avg_confidence: float
    pending_reviews: int
    
    status_distribution: List[ChartDataPoint]
    entity_distribution: List[ChartDataPoint]
    activity_timeline: List[ChartDataPoint]
