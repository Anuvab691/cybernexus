import os
import re
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential
from app.schemas.ai import AIAnalysisResult

from app.core.config import settings
_client = None

def get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GEMINI_API_KEY)
    return _client

def normalize_phone(phone: str) -> str:
    """Keep only digits and plus sign."""
    return re.sub(r'[^\d+]', '', phone)

def normalize_url(url: str) -> str:
    """Lowercase and strip trailing slashes."""
    url = url.strip().lower()
    if url.endswith('/'):
        url = url[:-1]
    return url

def normalize_email(email: str) -> str:
    return email.strip().lower()

def normalize_upi(upi: str) -> str:
    return upi.strip().lower()

def normalize_result(result: AIAnalysisResult) -> AIAnalysisResult:
    """Normalizes all extracted indicators in place."""
    result.phone_numbers = [normalize_phone(p) for p in result.phone_numbers]
    result.urls = [normalize_url(u) for u in result.urls]
    result.email_addresses = [normalize_email(e) for e in result.email_addresses]
    result.upi_ids = [normalize_upi(u) for u in result.upi_ids]
    return result

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def analyze_complaint(complaint_text: str) -> AIAnalysisResult:
    """
    Sends the unstructured complaint to Gemini and returns a structured AIAnalysisResult.
    Retries up to 3 times on failure.
    """
    prompt = f"""
    You are a highly skilled cybercrime intelligence analyst. 
    Analyze the following unstructured cybercrime complaint and extract all relevant indicators and categorizations.
    
    IMPORTANT RULES:
    1. NEVER invent or hallucinate an entity. Only extract information explicitly mentioned in the text.
    2. Adhere exactly to the provided JSON schema.
    
    COMPLAINT:
    "{complaint_text}"
    """
    
    response = get_client().models.generate_content(
        model='gemini-3.6-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AIAnalysisResult,
            temperature=0.1,
        ),
    )
    
    # Parse the response text as our Pydantic model
    result = AIAnalysisResult.model_validate_json(response.text)
    
    # Normalize the extracted data
    normalized_result = normalize_result(result)
    
    return normalized_result

def generate_embedding(text: str) -> list[float]:
    """Generates a 768-dimensional embedding using Gemini."""
    response = get_client().models.embed_content(
        model='models/embedding-001',
        contents=text
    )
    return response.embeddings[0].values

