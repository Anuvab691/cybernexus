from pydantic import BaseModel
from typing import List

class CategoryStat(BaseModel):
    name: str
    complaints: int

class RecentActivity(BaseModel):
    title: str
    description: str
    time: str

class DashboardStats(BaseModel):
    total_complaints: int
    total_growth: str
    high_risk_cases: int
    high_risk_growth: str
    active_investigations: int
    investigation_status: str
    detected_campaigns: int
    campaign_status: str
    category_distribution: List[CategoryStat]
    recent_activity: List[RecentActivity]
