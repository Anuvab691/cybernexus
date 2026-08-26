from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.complaint import Complaint, ComplaintAnalysis
from app.services.correlation_service import find_similar_complaints
import uuid

router = APIRouter()

mock_complaint = {
    "id": "C-2024-001",
    "title": "Phishing attempt masquerading as Bank Support",
    "category": "Phishing",
    "confidence": 94.0,
    "riskScore": 85,
    "riskExplanation": "High risk due to repeat offender IP and multiple matching entities in 3 previous complaints.",
    "loss": "$1,500.00",
    "date": "2024-03-24",
    "status": "NEW",
    "description": "I received an SMS claiming my bank account was suspended. I clicked the link 'http://secure-update-bank.com' and entered my credentials. Shortly after, $1,500 was transferred out of my account. The SMS came from +1-555-0199.",
    "entities": [
        {"type": "URL", "value": "http://secure-update-bank.com", "isSuspicious": True},
        {"type": "PHONE", "value": "+1-555-0199", "isSuspicious": True},
        {"type": "AMOUNT", "value": "$1,500.00", "isSuspicious": False}
    ],
    "similar": [
        {"id": "C-2024-002", "title": "Bank suspension SMS scam", "score": 0.92},
        {"id": "C-2024-009", "title": "Fake bank alert text", "score": 0.88}
    ]
}

@router.post("/")
def create_complaint(complaint_data: dict, db: Session = Depends(get_db)):
    from app.services.ai_service import analyze_complaint
    from app.models.indicator import Indicator
    import random
    
    # 1. Create Complaint
    new_id = uuid.uuid4()
    # Generate a sequential case number based on count
    count = db.query(Complaint).count() + 1
    case_num = f"CS-2024-{count:03d}"
    
    new_complaint = Complaint(
        id=new_id,
        case_number=case_num,
        title=complaint_data.get("title", "Untitled Incident"),
        description=complaint_data.get("description", ""),
        status="NEW"
    )
    db.add(new_complaint)
    db.flush()
    
    # 2. Run AI Analysis
    analysis = analyze_complaint(new_complaint.description)
    
    # Generate mock embeddings to bypass API limits on user's tier
    mock_embedding = [random.uniform(-1.0, 1.0) for _ in range(768)]
    
    # 3. Save Indicators & Check for Repetition
    repeated_flags = {}
    
    # Map from the strict AI schema to generic indicators
    entities_to_save = []
    if analysis.phone_numbers:
        entities_to_save.extend([("PHONE", val) for val in analysis.phone_numbers])
    if analysis.urls:
        entities_to_save.extend([("URL", val) for val in analysis.urls])
    if analysis.upi_ids:
        entities_to_save.extend([("UPI", val) for val in analysis.upi_ids])
    if analysis.bank_account_numbers:
        entities_to_save.extend([("BANK_ACCOUNT", val) for val in analysis.bank_account_numbers])
    if analysis.email_addresses:
        entities_to_save.extend([("EMAIL", val) for val in analysis.email_addresses])
    if analysis.ip_addresses:
        entities_to_save.extend([("IP", val) for val in analysis.ip_addresses])
        
    for e_type, e_value in entities_to_save:
        # Check if indicator already exists (meaning it's repeated)
        exists = db.query(Indicator).filter(Indicator.value == e_value).first()
        if exists:
            repeated_flags[e_type] = True
            
        ind = Indicator(
            id=uuid.uuid4(),
            type=e_type,
            value=e_value
        )
        db.add(ind)
        new_complaint.indicators.append(ind)
        
    # 4. Calculate Deterministic Risk Score
    from app.services.risk_service import calculate_risk_score
    risk_score, severity, reasoning = calculate_risk_score(
        primary_category=analysis.primary_category,
        secondary_categories=analysis.secondary_categories,
        transaction_amounts=analysis.transaction_amounts,
        repeated_indicators=repeated_flags
    )

    new_analysis = ComplaintAnalysis(
        complaint_id=new_id,
        category=analysis.primary_category.value,
        confidence=analysis.confidence,
        summary=analysis.summary,
        embedding=mock_embedding,
        risk_score=risk_score,
        severity=severity,
        reasoning=reasoning
    )
    db.add(new_analysis)
        
    db.commit()
    
    return {"id": str(new_id)}

@router.get("/")
def get_complaints(db: Session = Depends(get_db)):
    complaints = db.query(Complaint).order_by(Complaint.created_at.desc()).all()
    
    # If DB is empty, return mock data so UI doesn't look broken during development
    if not complaints:
        return [
            mock_complaint,
            {**mock_complaint, "id": "C-2024-002", "status": "IN_PROGRESS", "riskScore": 42},
            {**mock_complaint, "id": "C-2024-003", "status": "RESOLVED", "riskScore": 91}
        ]

    results = []
    for c in complaints:
        category = c.analysis.category.capitalize() if c.analysis and c.analysis.category else "Uncategorized"
        confidence = c.analysis.confidence if c.analysis and c.analysis.confidence else 0
        riskScore = c.analysis.risk_score if c.analysis and c.analysis.risk_score else 50
        
        results.append({
            "id": str(c.id),
            "case_number": c.case_number,
            "title": c.title,
            "category": category,
            "confidence": confidence * 100,
            "riskScore": riskScore,
            "date": c.created_at.strftime("%Y-%m-%d"),
            "status": c.status,
            "description": c.description
        })
    return results

@router.get("/{id}")
def get_complaint(id: str, db: Session = Depends(get_db)):
    try:
        uuid_obj = uuid.UUID(id)
    except ValueError:
        return {**mock_complaint, "id": id} # Fallback for mock IDs

    c = db.query(Complaint).filter(Complaint.id == uuid_obj).first()
    if not c:
        raise HTTPException(status_code=404, detail="Complaint not found")
        
    category = c.analysis.category.capitalize() if c.analysis and c.analysis.category else "Uncategorized"
    confidence = c.analysis.confidence if c.analysis and c.analysis.confidence else 0
    riskScore = c.analysis.risk_score if c.analysis and c.analysis.risk_score else 50
    # Use deterministic reasoning if available, otherwise fallback to summary
    explanation = c.analysis.reasoning if c.analysis and c.analysis.reasoning else (c.analysis.summary if c.analysis and c.analysis.summary else "No AI analysis available.")
    
    entities = [{"type": ind.type, "value": ind.value, "isSuspicious": True} for ind in c.indicators]

    return {
        "id": str(c.id),
        "case_number": c.case_number,
        "title": c.title,
        "category": category,
        "confidence": confidence * 100,
        "riskScore": riskScore,
        "riskExplanation": explanation,
        "date": c.created_at.strftime("%Y-%m-%d"),
        "status": c.status,
        "description": c.description,
        "entities": entities
    }

@router.get("/{id}/similar")
def get_similar_complaints_endpoint(id: str, db: Session = Depends(get_db)):
    try:
        uuid.UUID(id)
    except ValueError:
        return mock_complaint["similar"]
        
    return find_similar_complaints(db, id)

@router.post("/{id}/analyze")
def analyze_complaint_endpoint(id: str, db: Session = Depends(get_db)):
    try:
        uuid_obj = uuid.UUID(id)
    except ValueError:
        return {}
        
    c = db.query(Complaint).filter(Complaint.id == uuid_obj).first()
    if not c:
        raise HTTPException(status_code=404)
        
    from app.services.ai_service import analyze_complaint
    analysis_result = analyze_complaint(c.description)
    
    return analysis_result
