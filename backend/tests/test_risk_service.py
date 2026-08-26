import pytest
from app.services.risk_service import calculate_risk_score, parse_financial_loss
from app.schemas.ai import CrimeCategory

def test_parse_financial_loss():
    assert parse_financial_loss(["$1,500.00"]) == 1500.0
    assert parse_financial_loss(["₹ 1,50,000"]) == 150000.0
    assert parse_financial_loss(["No loss", "500.50"]) == 500.5
    assert parse_financial_loss([]) == 0.0

def test_calculate_risk_score_high_loss():
    # Should get +20 for loss > 100k
    score, severity, reasoning = calculate_risk_score(
        primary_category=CrimeCategory.OTHER,
        secondary_categories=[],
        transaction_amounts=["₹ 1,50,000"],
        repeated_indicators={}
    )
    assert score == 20
    assert severity == "LOW"
    assert "+20: Financial loss > ₹1,00,000" in reasoning

def test_calculate_risk_score_repeated_indicators():
    # +15 phone, +20 bank account, +20 multiple victims
    score, severity, reasoning = calculate_risk_score(
        primary_category=CrimeCategory.OTHER,
        secondary_categories=[],
        transaction_amounts=[],
        repeated_indicators={"PHONE": True, "BANK_ACCOUNT": True}
    )
    assert score == 15 + 20 + 20
    assert severity == "MEDIUM"
    assert "+15: Repeated phone number" in reasoning
    assert "+20: Repeated bank account" in reasoning
    assert "+20: Multiple victims (Campaign correlation detected)" in reasoning

def test_calculate_risk_score_case_characteristics():
    # +15 account takeover, +15 threat
    score, severity, reasoning = calculate_risk_score(
        primary_category=CrimeCategory.ACCOUNT_TAKEOVER,
        secondary_categories=[CrimeCategory.SEXTORTION],
        transaction_amounts=[],
        repeated_indicators={}
    )
    assert score == 30
    assert severity == "MEDIUM"
    assert "+15: Account takeover" in reasoning
    assert "+15: Threat/Extortion" in reasoning

def test_calculate_risk_score_critical_normalization():
    # Score should cap at 100
    score, severity, reasoning = calculate_risk_score(
        primary_category=CrimeCategory.ACCOUNT_TAKEOVER, # +15
        secondary_categories=[CrimeCategory.UPI_FRAUD, CrimeCategory.SEXTORTION], # +15 + 15
        transaction_amounts=["200000"], # +20
        repeated_indicators={"PHONE": True, "UPI": True, "BANK_ACCOUNT": True} # +15 +15 +20 +20 (victims)
    )
    # Total mathematically is 135
    assert score == 100
    assert severity == "CRITICAL"

