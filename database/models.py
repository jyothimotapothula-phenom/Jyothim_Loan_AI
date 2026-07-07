from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum
from sqlalchemy.sql import func
from database.config import Base
from datetime import datetime
import enum

class ApplicationStatus(str, enum.Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    REVIEW = "REVIEW"
    PENDING = "PENDING"

class Applicant(Base):
    __tablename__ = "applicants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    applicant_id = Column(String(50), unique=True, nullable=False)
    age = Column(Integer, nullable=False)
    income = Column(Float, nullable=False)
    employment_type = Column(String(100), nullable=False)
    credit_score = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<Applicant(applicant_id={self.applicant_id}, income={self.income})>"

class LoanApplication(Base):
    __tablename__ = "loan_applications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(String(100), unique=True, nullable=False)
    applicant_id = Column(String(50), nullable=False)
    loan_amount = Column(Float, nullable=False)
    loan_tenure_months = Column(Integer, nullable=False)
    existing_liabilities = Column(Float, nullable=False)
    location = Column(String(100), nullable=False)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.PENDING, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    def __repr__(self):
        return f"<LoanApplication(application_id={self.application_id}, status={self.status})>"

class CreditHistory(Base):
    __tablename__ = "credit_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    applicant_id = Column(String(50), nullable=False)
    credit_score = Column(Integer, nullable=False)
    payment_history = Column(String(50), nullable=False)  # EXCELLENT, GOOD, FAIR, POOR
    number_of_inquiries = Column(Integer, default=0)
    defaulted_loans = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<CreditHistory(applicant_id={self.applicant_id}, score={self.credit_score})>"

class DecisionLog(Base):
    __tablename__ = "decision_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    application_id = Column(String(100), nullable=False, unique=True)
    applicant_id = Column(String(50), nullable=False)
    decision = Column(Enum(ApplicationStatus), nullable=False)
    risk_score = Column(Float, nullable=False)
    confidence_level = Column(Float, nullable=False)
    debt_to_income_ratio = Column(Float, nullable=False)
    location_risk_score = Column(Float, nullable=False)
    key_factors = Column(Text, nullable=True)  # JSON string
    explanation = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<DecisionLog(application_id={self.application_id}, decision={self.decision})>"
