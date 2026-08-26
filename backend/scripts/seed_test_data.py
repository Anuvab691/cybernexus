import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.core.database import SessionLocal, engine, Base
from app.models.complaint import Complaint, ComplaintAnalysis
from app.models.indicator import Indicator
from app.models.campaign import Campaign
from app.services.ai_service import generate_embedding
import uuid
import random

def seed_data():
    # Make sure tables exist in case the user missed the initial migration
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        print("Creating synthetic complaints with shared indicators...")
        
        # Complaint 1
        c1 = Complaint(
            id=uuid.uuid4(),
            case_number="CS-2024-001",
            title="Amazon Phishing SMS",
            description="Got a text from +1-555-0199 about Amazon account block. Link was http://amazon-secure.com",
            status="NEW"
        )
        
        # Complaint 2 (Shares phone number, semantic similarity)
        c2 = Complaint(
            id=uuid.uuid4(),
            case_number="CS-2024-002",
            title="Fake Amazon Alert",
            description="Text message received claiming my Amazon order failed. Sent from +1-555-0199. Link: http://amz-login.net",
            status="IN_PROGRESS"
        )
        
        # Complaint 3 (Shares URL with C1, different technique)
        c3 = Complaint(
            id=uuid.uuid4(),
            case_number="CS-2024-003",
            title="Email Phishing Amazon",
            description="Email from fake amazon support. Clicked http://amazon-secure.com and lost $500.",
            status="RESOLVED"
        )
        
        # Indicators
        phone_ind = Indicator(type="PHONE", value="+1-555-0199", normalized_value="+15550199")
        url1_ind = Indicator(type="URL", value="http://amazon-secure.com", normalized_value="http://amazon-secure.com")
        url2_ind = Indicator(type="URL", value="http://amz-login.net", normalized_value="http://amz-login.net")
        
        # Associate
        c1.indicators.extend([phone_ind, url1_ind])
        c2.indicators.extend([phone_ind, url2_ind])
        c3.indicators.extend([url1_ind])
        
        db.add_all([c1, c2, c3])
        db.commit()
        
        import random
        def mock_embedding():
            return [random.uniform(-1.0, 1.0) for _ in range(768)]

        print("Generating mock embeddings for testing...")
        # Generate Embeddings & Analysis
        a1 = ComplaintAnalysis(
            complaint_id=c1.id, category="phishing", confidence=0.95,
            summary="SMS Phishing", embedding=mock_embedding()
        )
        a2 = ComplaintAnalysis(
            complaint_id=c2.id, category="phishing", confidence=0.92,
            summary="SMS Phishing", embedding=mock_embedding()
        )
        a3 = ComplaintAnalysis(
            complaint_id=c3.id, category="phishing", confidence=0.88,
            summary="Email Phishing", embedding=mock_embedding()
        )
        
        db.add_all([a1, a2, a3])
        db.commit()
        
        print(f"Success! Inserted 3 complaints.")
        print(f"Test C1 ID to use in your API: {c1.id}")
        
    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
