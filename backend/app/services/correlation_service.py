from sqlalchemy.orm import Session
from app.models.complaint import Complaint, ComplaintAnalysis
from app.services.ai_service import generate_embedding

def find_similar_complaints(db: Session, complaint_id: str, limit: int = 5) -> list[dict]:
    # 1. Fetch the source complaint
    source_complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not source_complaint or not source_complaint.analysis:
        return []

    source_embedding = source_complaint.analysis.embedding
    if source_embedding is None:
        source_embedding = generate_embedding(source_complaint.description)
        source_complaint.analysis.embedding = source_embedding
        db.commit()

    source_indicators = {ind.normalized_value for ind in source_complaint.indicators if ind.normalized_value}

    # 2. Find semantically similar complaints using pgvector (<=> is cosine distance)
    similar_records = db.query(
        ComplaintAnalysis, 
        ComplaintAnalysis.embedding.cosine_distance(source_embedding).label('distance')
    ).filter(
        ComplaintAnalysis.complaint_id != complaint_id,
        ComplaintAnalysis.embedding != None
    ).order_by(
        ComplaintAnalysis.embedding.cosine_distance(source_embedding)
    ).limit(10).all()

    results = []
    for record in similar_records:
        target_analysis = record.ComplaintAnalysis
        target_complaint = target_analysis.complaint
        
        # 3. Calculate semantic similarity (1 - cosine distance)
        semantic_sim = max(0.0, 1.0 - float(record.distance))
        
        # 4. Compare exact indicators
        target_indicators = {ind.normalized_value for ind in target_complaint.indicators if ind.normalized_value}
        shared_indicators = source_indicators.intersection(target_indicators)
        
        # 5. Calculate combined correlation score
        # Base is semantic similarity (weighted 60%)
        # Exact indicator matches add flat bonuses (up to 40%)
        indicator_bonus = min(0.4, len(shared_indicators) * 0.15)
        correlation_score = (semantic_sim * 0.6) + indicator_bonus
        
        # Cap at 99% unless perfectly identical
        correlation_score = min(0.99, correlation_score)

        # Generate human-readable explanation without claiming absolute proof
        reasons = []
        if len(shared_indicators) > 0:
            reasons.append(f"Shares {len(shared_indicators)} exact indicators ({', '.join(list(shared_indicators)[:3])}).")
        if semantic_sim > 0.8:
            reasons.append("Highly similar scam technique and language.")
        elif semantic_sim > 0.6:
            reasons.append("Similar structural pattern in the complaint.")
            
        explanation = " ".join(reasons)
        if not explanation:
            explanation = "Weak semantic similarity, no shared indicators."
            
        explanation += " Note: Similarity suggests a possible connection but does not prove they are from the same threat actor."

        results.append({
            "complaint_id": str(target_complaint.id),
            "case_number": target_complaint.case_number,
            "title": target_complaint.title,
            "similarity_score": round(correlation_score, 2),
            "semantic_similarity": round(semantic_sim, 2),
            "shared_indicators": list(shared_indicators),
            "explanation": explanation
        })

    # Sort by correlation score descending
    results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return results[:limit]
