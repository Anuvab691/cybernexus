import re
from typing import List, Dict, Any, Tuple
from app.schemas.ai import CrimeCategory

def parse_financial_loss(amounts: List[str]) -> float:
    """Parses a list of amount strings and returns the maximum numerical value."""
    max_amount = 0.0
    for amt_str in amounts:
        # Remove currency symbols and commas
        clean_str = re.sub(r'[^\d.]', '', amt_str)
        try:
            val = float(clean_str)
            if val > max_amount:
                max_amount = val
        except ValueError:
            pass
    return max_amount

def calculate_risk_score(
    primary_category: CrimeCategory,
    secondary_categories: List[CrimeCategory],
    transaction_amounts: List[str],
    repeated_indicators: Dict[str, bool]
) -> Tuple[int, str, str]:
    """
    Calculates deterministic risk score based on parameters.
    Returns (normalized_score, severity, reasoning_string)
    """
    score = 0
    breakdown = []

    # 1. Financial Loss
    max_loss = parse_financial_loss(transaction_amounts)
    if max_loss > 100000:
        score += 20
        breakdown.append("+20: Financial loss > ₹1,00,000")
    elif max_loss >= 50000:
        score += 15
        breakdown.append("+15: Financial loss ₹50,000–₹1,00,000")
    elif max_loss >= 10000:
        score += 10
        breakdown.append("+10: Financial loss ₹10,000–₹50,000")

    # 2. Indicators (repeated_indicators dict has types as keys, True if repeated)
    if repeated_indicators.get("PHONE"):
        score += 15
        breakdown.append("+15: Repeated phone number")
    if repeated_indicators.get("UPI"):
        score += 15
        breakdown.append("+15: Repeated UPI ID")
    if repeated_indicators.get("URL"):
        score += 10
        breakdown.append("+10: Repeated URL")
    if repeated_indicators.get("BANK_ACCOUNT"):
        score += 20
        breakdown.append("+20: Repeated bank account")
    if repeated_indicators.get("IP"):
        score += 10
        breakdown.append("+10: Suspicious IP association")

    # 3. Case Characteristics
    all_categories = [primary_category] + secondary_categories
    
    if CrimeCategory.ACCOUNT_TAKEOVER in all_categories:
        score += 15
        breakdown.append("+15: Account takeover")
        
    active_financial_crimes = [
        CrimeCategory.UPI_FRAUD, 
        CrimeCategory.E_COMMERCE_FRAUD, 
        CrimeCategory.INVESTMENT_SCAM,
        CrimeCategory.LOAN_SCAM
    ]
    if any(c in all_categories for c in active_financial_crimes):
        score += 15
        breakdown.append("+15: Active financial fraud")
        
    threat_crimes = [CrimeCategory.SEXTORTION, CrimeCategory.CYBER_HARASSMENT, CrimeCategory.RANSOMWARE]
    if any(c in all_categories for c in threat_crimes):
        score += 15
        breakdown.append("+15: Threat/Extortion")

    # The prompt also mentioned "multiple victims: +20". 
    # Since repeated indicators imply multiple victims, we can conditionally add it if 
    # there are repeated indicators of high confidence, or just rely on the indicator scores themselves.
    # We will add it if there is any repeated indicator, as that implies a campaign affecting multiple people.
    if any(repeated_indicators.values()):
        score += 20
        breakdown.append("+20: Multiple victims (Campaign correlation detected)")

    # Normalize score
    normalized_score = min(score, 100)

    # Severity Banding
    if normalized_score <= 29:
        severity = "LOW"
    elif normalized_score <= 59:
        severity = "MEDIUM"
    elif normalized_score <= 79:
        severity = "HIGH"
    else:
        severity = "CRITICAL"

    # Format output
    breakdown.append("\n*Disclaimer: The risk score is an investigative prioritization mechanism and must not represent a finding of guilt.*")
    reasoning = "\n".join(breakdown)

    return normalized_score, severity, reasoning
