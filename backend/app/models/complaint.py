from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
import uuid
from datetime import datetime, timezone
from app.core.database import Base
from app.models.indicator import complaint_indicators

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    case_number = Column(String(50), unique=True, nullable=False)
    reporter_id = Column(UUID(as_uuid=True), nullable=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    status = Column(String(50), default='NEW')
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    analysis = relationship("ComplaintAnalysis", back_populates="complaint", uselist=False, cascade="all, delete-orphan")
    indicators = relationship("Indicator", secondary="complaint_indicators", back_populates="complaints")
    campaigns = relationship("Campaign", secondary="campaign_complaints", back_populates="complaints")

class ComplaintAnalysis(Base):
    __tablename__ = "complaint_analysis"

    complaint_id = Column(UUID(as_uuid=True), ForeignKey('complaints.id', ondelete='CASCADE'), primary_key=True)
    category = Column(String(100))
    confidence = Column(Float)
    risk_score = Column(Integer)
    severity = Column(String(50))
    summary = Column(Text)
    reasoning = Column(Text)
    analyzed_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    embedding = Column(Vector(768))

    complaint = relationship("Complaint", back_populates="analysis")
