from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum

class CrimeCategory(str, Enum):
    PHISHING = "phishing"
    UPI_FRAUD = "UPI fraud"
    OTP_SCAM = "OTP scam"
    IDENTITY_THEFT = "identity theft"
    ACCOUNT_TAKEOVER = "account takeover"
    IMPERSONATION = "impersonation"
    INVESTMENT_SCAM = "investment scam"
    LOAN_SCAM = "loan scam"
    JOB_SCAM = "job scam"
    E_COMMERCE_FRAUD = "e-commerce fraud"
    MALWARE = "malware"
    RANSOMWARE = "ransomware"
    SOCIAL_ENGINEERING = "social engineering"
    CYBER_HARASSMENT = "cyber harassment"
    SEXTORTION = "sextortion"
    OTHER = "other"

class AIAnalysisResult(BaseModel):
    primary_category: CrimeCategory
    secondary_categories: List[CrimeCategory] = Field(default_factory=list)
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score between 0.0 and 1.0")
    summary: str
    phone_numbers: List[str] = Field(default_factory=list)
    urls: List[str] = Field(default_factory=list)
    upi_ids: List[str] = Field(default_factory=list)
    bank_account_numbers: List[str] = Field(default_factory=list)
    email_addresses: List[str] = Field(default_factory=list)
    ip_addresses: List[str] = Field(default_factory=list)
    social_media_usernames: List[str] = Field(default_factory=list)
    transaction_amounts: List[str] = Field(default_factory=list)
    transaction_dates: List[str] = Field(default_factory=list)
    mentioned_organizations: List[str] = Field(default_factory=list)
    suspicious_keywords: List[str] = Field(default_factory=list)
    attack_technique: Optional[str] = None
