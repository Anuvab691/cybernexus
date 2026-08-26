from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.campaign import Campaign
from app.services.campaign_service import detect_campaigns

router = APIRouter()

@router.get("/")
def get_campaigns(db: Session = Depends(get_db)):
    campaigns = db.query(Campaign).order_by(Campaign.created_at.desc()).all()
    results = []
    for camp in campaigns:
        # Calculate shared indicators summary
        shared_phone = set()
        shared_url = set()
        shared_upi = set()
        shared_bank = set()
        for c in camp.complaints:
            for ind in c.indicators:
                if ind.type == "PHONE": shared_phone.add(ind.value)
                elif ind.type == "URL": shared_url.add(ind.value)
                elif ind.type == "UPI": shared_upi.add(ind.value)
                elif ind.type == "BANK_ACCOUNT": shared_bank.add(ind.value)
                
        results.append({
            "id": str(camp.id),
            "name": camp.name,
            "riskScore": camp.risk_score,
            "complaintCount": len(camp.complaints),
            "totalLoss": camp.total_loss,
            "primaryTechnique": camp.primary_technique,
            "explanation": camp.explanation,
            "date": camp.created_at.strftime("%Y-%m-%d"),
            "status": "ACTIVE",
            "commonIndicators": {
                "phones": len(shared_phone),
                "urls": len(shared_url),
                "upis": len(shared_upi),
                "banks": len(shared_bank)
            }
        })
    return results

@router.post("/detect")
def trigger_detection(db: Session = Depends(get_db)):
    new_campaigns = detect_campaigns(db)
    return {"status": "success", "campaigns_detected": len(new_campaigns)}

@router.get("/{id}/graph")
def get_campaign_graph(id: str, db: Session = Depends(get_db)):
    import uuid
    try:
        camp_id = uuid.UUID(id)
    except:
        return {"nodes": [], "edges": []}
        
    camp = db.query(Campaign).filter(Campaign.id == camp_id).first()
    if not camp:
        return {"nodes": [], "edges": []}
        
    nodes = []
    edges = []
    
    # Add Campaign Root Node
    nodes.append({
        "id": f"camp_{camp.id}",
        "position": {"x": 400, "y": 50},
        "data": {"label": camp.name},
        "style": {"background": '#ef4444', "color": 'white', "borderRadius": '8px', "padding": '12px', "fontWeight": "bold"}
    })
    
    # Process Complaints (Row 1)
    complaint_x = 100
    complaint_y = 200
    
    # Process Indicators (Row 2)
    indicator_nodes = {} # deduplicate indicators
    indicator_x = 100
    indicator_y = 350
    
    for c in camp.complaints:
        c_node_id = f"comp_{c.id}"
        nodes.append({
            "id": c_node_id,
            "position": {"x": complaint_x, "y": complaint_y},
            "data": {"label": c.case_number},
            "style": {"background": '#3b82f6', "color": 'white', "borderRadius": '8px', "padding": '10px'}
        })
        complaint_x += 200
        
        # Edge: Campaign -> Complaint
        edges.append({
            "id": f"edge_camp_{c.id}",
            "source": f"camp_{camp.id}",
            "target": c_node_id,
            "animated": True
        })
        
        for ind in c.indicators:
            # Only graph core indicators
            if ind.type not in ["PHONE", "URL", "UPI", "BANK_ACCOUNT", "EMAIL", "IP"]:
                continue
                
            ind_node_id = f"ind_{ind.value}"
            if ind_node_id not in indicator_nodes:
                indicator_nodes[ind_node_id] = {
                    "id": ind_node_id,
                    "position": {"x": indicator_x, "y": indicator_y},
                    "data": {"label": f"{ind.type}: {ind.value}"},
                    "style": {"background": '#1e293b', "color": 'white', "border": '1px solid #334155', "borderRadius": '4px'}
                }
                indicator_x += 220
                
            # Edge: Complaint -> Indicator
            edges.append({
                "id": f"edge_{c.id}_{ind.value}",
                "source": c_node_id,
                "target": ind_node_id
            })
            
    nodes.extend(indicator_nodes.values())
    
    return {
        "nodes": nodes,
        "edges": edges,
        "campaign_name": camp.name
    }
