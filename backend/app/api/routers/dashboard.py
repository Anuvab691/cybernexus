from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.database import get_db
from app.schemas.dashboard import DashboardStats
from app.models.complaint import Complaint, ComplaintAnalysis
from app.models.campaign import Campaign
from datetime import datetime, timezone

router = APIRouter()

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    # 1. Total Complaints
    total_complaints = db.query(Complaint).count()
    
    # 2. High Risk Cases (Risk Score >= 75)
    high_risk_cases = db.query(ComplaintAnalysis).filter(ComplaintAnalysis.risk_score >= 75).count()
    
    # 3. Active Investigations
    active_investigations = db.query(Complaint).filter(Complaint.status != 'RESOLVED').count()
    
    # 4. Detected Campaigns
    detected_campaigns = db.query(Campaign).count()
    
    # 5. Category Distribution
    category_counts = db.query(
        ComplaintAnalysis.category, func.count(ComplaintAnalysis.complaint_id)
    ).group_by(ComplaintAnalysis.category).all()
    
    category_distribution = []
    for cat, count in category_counts:
        # Title case the category for UI
        display_name = cat.replace("_", " ").title() if cat else "Uncategorized"
        category_distribution.append({"name": display_name, "complaints": count})
        
    # If empty, provide a fallback so the pie chart isn't completely empty
    if not category_distribution:
        category_distribution = [{"name": "No Data", "complaints": 1}]
        
    # 6. Recent Activity
    recent_complaints = db.query(Complaint).order_by(Complaint.created_at.desc()).limit(4).all()
    recent_activity = []
    for c in recent_complaints:
        # Calculate rough time ago
        now = datetime.now(timezone.utc)
        created = c.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
            
        diff = now - created
        if diff.days > 0:
            time_str = f"{diff.days}d ago"
        elif diff.seconds > 3600:
            time_str = f"{diff.seconds // 3600}h ago"
        elif diff.seconds > 60:
            time_str = f"{diff.seconds // 60}m ago"
        else:
            time_str = "Just now"
            
        risk = c.analysis.risk_score if c.analysis else 50
        
        recent_activity.append({
            "title": f"New Incident: {c.case_number}",
            "description": f"Risk Score: {risk}/100. {c.title}",
            "time": time_str
        })
        
    if not recent_activity:
        recent_activity = [
            {"title": "System Online", "description": "CyberNexus SOC is waiting for telemetry.", "time": "Just now"}
        ]
        
    return DashboardStats(
        total_complaints=total_complaints,
        total_growth="Live Data Sync",
        high_risk_cases=high_risk_cases,
        high_risk_growth="Active Monitoring",
        active_investigations=active_investigations,
        investigation_status=f"{active_investigations} pending resolution",
        detected_campaigns=detected_campaigns,
        campaign_status="AI detection active",
        category_distribution=category_distribution,
        recent_activity=recent_activity
    )
