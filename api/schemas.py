from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class LoanApplicationRequest(BaseModel):
    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Age of applicant")
    income: float = Field(..., gt=0, description="Annual income")
    employment_type: str = Field(..., description="Type of employment")
    credit_score: int = Field(..., ge=300, le=850, description="Credit score")
    loan_amount: float = Field(..., gt=0, description="Loan amount requested")
    tenure_months: int = Field(..., gt=0, description="Loan tenure in months")
    existing_liabilities: float = Field(..., ge=0, description="Existing liabilities")
    location: str = Field(..., description="Geographic location")

class DecisionResponse(BaseModel):
    application_id: str
    applicant_id: str
    decision: str
    risk_score: float
    confidence_level: float
    key_factors: List[str]
    explanation: str
    timestamp: str

class ApplicationStatusResponse(BaseModel):
    application_id: str
    applicant_id: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    decision: Optional[DecisionResponse] = None

class HealthCheckResponse(BaseModel):
    status: str
    timestamp: str
    database: str
    version: str = "1.0.0"
