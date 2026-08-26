import pytest
import os
from app.services.ai_service import analyze_complaint, normalize_phone, normalize_url, normalize_email, normalize_upi
from app.schemas.ai import CrimeCategory

# Synthetic complaints
COMPLAINT_1 = """
I received an SMS from a number +1 (555) 123-4567 claiming to be from Amazon Support.
They said my account was locked and provided a link: HTTP://www.AMAZON-secure-login.COM/ 
I clicked it and entered my details. Then I noticed an unauthorized transaction of $500 
on my card on 2023-10-15.
"""

COMPLAINT_2 = """
Someone contacted me on Instagram (username: crypto_king99) and promised double returns.
I sent money via UPI to scammer123@okaxis. I never got the money back.
"""

def test_normalization():
    assert normalize_phone("+1 (555) 123-4567") == "+15551234567"
    assert normalize_url("HTTP://www.AMAZON-secure-login.COM/") == "http://www.amazon-secure-login.com"
    assert normalize_email(" VICTIM@test.com ") == "victim@test.com"
    assert normalize_upi("SCAMMER123@okaxis") == "scammer123@okaxis"

@pytest.mark.skipif(not os.getenv('GEMINI_API_KEY'), reason="GEMINI_API_KEY not set")
def test_analyze_complaint_phishing():
    result = analyze_complaint(COMPLAINT_1)
    
    assert result.primary_category == CrimeCategory.PHISHING
    assert "+15551234567" in result.phone_numbers
    assert "http://www.amazon-secure-login.com" in result.urls
    assert "$500" in result.transaction_amounts
    assert "2023-10-15" in result.transaction_dates
    assert "Amazon" in result.mentioned_organizations

@pytest.mark.skipif(not os.getenv('GEMINI_API_KEY'), reason="GEMINI_API_KEY not set")
def test_analyze_complaint_upi():
    result = analyze_complaint(COMPLAINT_2)
    
    # Depending on model it might flag as INVESTMENT_SCAM or UPI_FRAUD, 
    # both are acceptable but INVESTMENT_SCAM is primary for 'double returns'
    assert result.primary_category in [CrimeCategory.INVESTMENT_SCAM, CrimeCategory.UPI_FRAUD]
    assert "crypto_king99" in result.social_media_usernames
    assert "scammer123@okaxis" in result.upi_ids
