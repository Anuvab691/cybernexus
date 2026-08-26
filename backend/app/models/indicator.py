from sqlalchemy import Column, String, DateTime, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timezone
from app.core.database import Base

complaint_indicators = Table(
    'complaint_indicators',
    Base.metadata,
    Column('complaint_id', UUID(as_uuid=True), ForeignKey('complaints.id', ondelete='CASCADE'), primary_key=True),
    Column('indicator_id', UUID(as_uuid=True), ForeignKey('indicators.id', ondelete='CASCADE'), primary_key=True)
)

class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type = Column(String(50), nullable=False)
    value = Column(String(255), nullable=False)
    normalized_value = Column(String(255))
    first_seen = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    last_seen = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    complaints = relationship("Complaint", secondary=complaint_indicators, back_populates="indicators")
