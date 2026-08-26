from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.complaint import Complaint
from app.models.indicator import Indicator
from app.models.campaign import Campaign
from app.services.ai_service import get_client
import json

def detect_campaigns(db: Session):
    """
    Groups complaints into campaigns based on shared indicators and uses Gemini to summarize the campaign.
    """
    # 1. Fetch all complaints with their indicators
    complaints = db.query(Complaint).all()
    
    # 2. Build graph/clusters
    # Map indicator value -> list of complaint IDs
    indicator_to_complaints = {}
    for c in complaints:
        for ind in c.indicators:
            if ind.type in ["PHONE", "URL", "UPI", "EMAIL", "BANK_ACCOUNT", "IP"]:
                if ind.value not in indicator_to_complaints:
                    indicator_to_complaints[ind.value] = []
                indicator_to_complaints[ind.value].append(c.id)
                
    # Find connected components (clusters of complaints)
    def find_clusters():
        visited_complaints = set()
        clusters = []
        
        # Build adjacency list: complaint -> set of connected complaints
        adj_list = {c.id: set() for c in complaints}
        for complaints_list in indicator_to_complaints.values():
            for i in range(len(complaints_list)):
                for j in range(i+1, len(complaints_list)):
                    adj_list[complaints_list[i]].add(complaints_list[j])
                    adj_list[complaints_list[j]].add(complaints_list[i])
                    
        for c_id in adj_list.keys():
            if c_id not in visited_complaints:
                # BFS
                cluster = set()
                queue = [c_id]
                while queue:
                    curr = queue.pop(0)
                    if curr not in visited_complaints:
                        visited_complaints.add(curr)
                        cluster.add(curr)
                        for neighbor in adj_list[curr]:
                            if neighbor not in visited_complaints:
                                queue.append(neighbor)
                
                if len(cluster) > 1:
                    clusters.append(cluster)
        return clusters

    clusters = find_clusters()
    
    # Clean old campaigns
    db.query(Campaign).delete()
    db.commit()
    
    created_campaigns = []
    
    # 3. Process clusters
    for cluster_ids in clusters:
        cluster_complaints = [c for c in complaints if c.id in cluster_ids]
        
        # Calculate aggregates
        total_loss = 0.0
        avg_risk = 0
        
        descriptions = []
        for c in cluster_complaints:
            descriptions.append(c.description)
            if c.analysis and c.analysis.risk_score:
                avg_risk += c.analysis.risk_score
                
        avg_risk = int(avg_risk / len(cluster_complaints))
        
        # Use AI to summarize the campaign
        prompt = f"""
        You are a cybersecurity analyst. Analyze the following cluster of {len(descriptions)} related cybercrime complaints.
        They share common indicators of compromise.
        
        Provide a JSON response with:
        - "campaign_name": A catchy, descriptive name for this campaign (e.g., "KYC Expiry Scam Campaign").
        - "primary_technique": A 2-4 word summary of the main attack technique.
        - "explanation": A 2-3 sentence explanation of the suspected campaign's operation and why these cases are linked. Do not state it is confirmed criminal activity, label it as a 'suspected campaign requiring investigation'.
        - "estimated_loss": Estimate the total financial loss across these complaints based on the text. Return a float number.
        
        Complaints:
        {json.dumps(descriptions)}
        """
        
        try:
            response = get_client().models.generate_content(
                model='gemini-3.6-flash',
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            ai_data = json.loads(response.text)
        except Exception as e:
            # Fallback if AI fails
            ai_data = {
                "campaign_name": "Unknown Correlated Campaign",
                "primary_technique": "Unknown",
                "explanation": "Suspected campaign automatically detected due to shared indicators of compromise.",
                "estimated_loss": 0.0
            }
            
        campaign = Campaign(
            name=ai_data.get("campaign_name", "Unknown Campaign"),
            primary_technique=ai_data.get("primary_technique", "Unknown"),
            risk_score=avg_risk,
            total_loss=ai_data.get("estimated_loss", 0.0),
            explanation=ai_data.get("explanation", "")
        )
        db.add(campaign)
        
        # Link complaints
        for c in cluster_complaints:
            campaign.complaints.append(c)
            
        created_campaigns.append(campaign)
        
    db.commit()
    return created_campaigns
