from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timezone
from app.core.database import Base

campaign_complaints = Table(
    'campaign_complaints',
    Base.metadata,
    Column('campaign_id', UUID(as_uuid=True), ForeignKey('campaigns.id', ondelete='CASCADE'), primary_key=True),
    Column('complaint_id', UUID(as_uuid=True), ForeignKey('complaints.id', ondelete='CASCADE'), primary_key=True)
)

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    primary_technique = Column(String(100))
    risk_score = Column(Integer, default=50)
    total_loss = Column(Float, default=0.0)
    explanation = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    complaints = relationship("Complaint", secondary=campaign_complaints, back_populates="campaigns")
