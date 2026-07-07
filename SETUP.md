# Multi-Agent Agentic AI Loan Approval System - Setup Guide

## Project Overview

This is a distributed, microservices-based Agentic AI system that automates loan application analysis using:
- **Claude Sonnet 4.6** via Anthropic API
- **LangGraph** for orchestration
- **MCP Servers** for agent communication
- **MySQL** for persistence
- **FastAPI** for the REST API
- **Streamlit** for the chatbot UI

## Architecture

```
┌─────────────────┐
│   Streamlit UI  │ (Port 8501)
└────────┬────────┘
         │
┌────────▼────────┐
│   FastAPI API   │ (Port 8000)
└────────┬────────┘
         │
┌────────▼───────────────────────────────┐
│  LangGraph Orchestration Engine        │
└────────┬───────────────────────────────┘
         │
    ┌────┴─────┬─────────┬──────────┐
    │           │         │          │
┌───▼───┐ ┌───▼───┐ ┌───▼──┐ ┌────▼────┐
│MCP-1  │ │MCP-2  │ │MCP-3 │ │ MCP-4  │
│App DB │ │Risk   │ │Decis.│ │Notif.  │
└───┬───┘ └───┬───┘ └───┬──┘ └────┬────┘
    │         │         │         │
    └─────────┴─────────┴─────────┘
              │
         ┌────▼─────┐
         │   MySQL  │
         └──────────┘
```

## Prerequisites

- Python 3.8+
- Docker & Docker Compose
- MySQL (via Docker)
- Anthropic API key

## Quick Start

### 1. Clone and Navigate

```bash
cd /home/ubuntu/Desktop/demo
```

### 2. Setup Environment Variables

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Start MySQL

```bash
docker-compose up -d
```

Wait for MySQL to be ready (check logs):
```bash
docker-compose logs -f mysql
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Initialize Database

```bash
python -m database.init_db --seed
```

This creates all tables and seeds sample applicant data.

### 6. Start the API

```bash
python -m api.main
```

The API will run on `http://localhost:8000`

Check health: `http://localhost:8000/api/health`

### 7. Start Streamlit UI (in a new terminal)

```bash
streamlit run ui/streamlit_app.py
```

Open `http://localhost:8501` in your browser

## Project Structure

```
demo/
├── database/
│   ├── config.py           # Database connection & setup
│   ├── models.py           # SQLAlchemy ORM models
│   └── init_db.py          # Database initialization
├── mcp_servers/
│   ├── applicant_db.py     # Applicant profile analysis
│   ├── risk_rules.py       # Financial risk evaluation
│   ├── decision_synthesis.py # Decision logic
│   └── notification_system.py # Logging & notifications
├── orchestration/
│   └── graph.py            # LangGraph workflow
├── api/
│   ├── main.py             # FastAPI application
│   └── schemas.py          # Request/Response models
├── ui/
│   └── streamlit_app.py    # Streamlit chatbot UI
├── tests/
│   └── test_api.py         # Integration tests
├── requirements.txt        # Python dependencies
├── docker-compose.yml      # MySQL container
├── .env.example            # Environment template
└── run_local.sh           # All-in-one startup script
```

## API Endpoints

### Health Check
```bash
GET /api/health
```

### Submit Loan Application
```bash
POST /api/applications/submit
Content-Type: application/json

{
  "applicant_id": "APP001",
  "age": 35,
  "income": 75000,
  "employment_type": "Employed",
  "credit_score": 750,
  "loan_amount": 200000,
  "tenure_months": 60,
  "existing_liabilities": 50000,
  "location": "Metropolitan"
}
```

### Get Application Status
```bash
GET /api/applications/{application_id}
```

### List All Applications
```bash
GET /api/applications?skip=0&limit=10
```

## Testing

Run integration tests:
```bash
pytest tests/test_api.py -v
```

## Key Components

### 1. Orchestration Layer (`orchestration/graph.py`)
- **LangGraph StateGraph** with 6 stages:
  1. VALIDATE - Check data completeness
  2. PROFILE_ANALYSIS - Fetch applicant info
  3. RISK_ANALYSIS - Calculate financial metrics
  4. DECISION - Synthesize final decision
  5. COMPLIANCE - Log decision
  6. OUTPUT - Return results

### 2. MCP Servers
Each server exposes tools for domain-specific analysis:

**ApplicantDB**
- `get_applicant_profile()` - Income stability, employment risk
- `get_credit_history()` - Payment history, credit summary
- `validate_application_completeness()` - Data validation

**RiskRulesDB**
- `calculate_debt_to_income()` - DTI ratio analysis
- `assess_credit_risk()` - Risk classification
- `check_loan_anomalies()` - Fraud detection
- `evaluate_location_risk()` - Geographic risk

**DecisionSynthesis**
- `synthesize_decision()` - Final classification (APPROVED/REJECTED/REVIEW)

**NotificationSystem**
- `log_decision()` - Persist decision to database
- `send_notification()` - Notify applicant
- `get_decision_history()` - Query past decisions

### 3. Decision Logic
Risk Score Calculation:
```
Final Risk Score = (DTI Risk × 0.40) + (Credit Risk × 0.35) + (Anomalies × 0.25)

Classification:
- Risk < 25  → APPROVED (High confidence)
- Risk < 50  → APPROVED (Moderate confidence)
- Risk < 70  → REVIEW (Manual review needed)
- Risk ≥ 70  → REJECTED
```

## Database Schema

### applicants
- applicant_id (unique)
- age, income
- employment_type
- credit_score
- created_at

### loan_applications
- application_id (unique)
- applicant_id (FK)
- loan_amount, tenure_months
- existing_liabilities, location
- status (PENDING/APPROVED/REJECTED/REVIEW)
- created_at, updated_at

### credit_history
- applicant_id (FK)
- credit_score
- payment_history (EXCELLENT/GOOD/FAIR/POOR)
- number_of_inquiries, defaulted_loans
- created_at

### decision_logs
- application_id (FK)
- applicant_id (FK)
- decision (APPROVED/REJECTED/REVIEW)
- risk_score, confidence_level
- debt_to_income_ratio, location_risk_score
- key_factors, explanation
- created_at

## Environment Variables

```
# Database
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=loan_user
MYSQL_PASSWORD=loan_password_123
MYSQL_DATABASE=loan_approval

# API
API_HOST=0.0.0.0
API_PORT=8000
API_DEBUG=true

# Anthropic
ANTHROPIC_API_KEY=your_key_here

# MCP Servers
APPLICANT_DB_PORT=8001
RISK_RULES_PORT=8002
DECISION_SYNTHESIS_PORT=8003
NOTIFICATION_SYSTEM_PORT=8004
```

## Sample Test Flow

1. **Submit Application** (Streamlit UI)
   - Fill form with sample data
   - Click "Submit Application"

2. **Orchestration Process**
   - LangGraph validates input
   - Fetches applicant & credit history
   - Calculates financial metrics
   - Synthesizes decision
   - Logs to database

3. **View Result**
   - Decision displayed in UI
   - Risk score & confidence shown
   - Key factors & explanation provided

4. **Check Status** (Check Status tab)
   - Query by application ID
   - View full decision history

## Troubleshooting

### MySQL Connection Failed
```bash
# Check if MySQL is running
docker-compose ps

# View MySQL logs
docker-compose logs mysql

# Restart MySQL
docker-compose restart mysql
```

### API Not Responding
```bash
# Check if API process is running
ps aux | grep "api.main"

# Check logs for errors
python -m api.main
```

### Streamlit Not Loading
```bash
# Clear cache and restart
streamlit cache clear
streamlit run ui/streamlit_app.py
```

### Database Connection Refused
```bash
# Reinitialize database
python -m database.init_db --seed
```

## Next Steps

1. **Deploy to Production**
   - Use Docker containers for each service
   - Set up proper environment configuration
   - Configure logging and monitoring

2. **Add Authentication**
   - API key authentication
   - OAuth for Streamlit UI

3. **Scale the System**
   - Implement queue-based processing (Celery)
   - Add caching layer (Redis)
   - Use load balancer for multiple API instances

4. **Enhance Decision Logic**
   - Fine-tune risk scoring models
   - Add more data sources
   - Implement A/B testing for decision rules

5. **Compliance & Audit**
   - Add comprehensive audit logging
   - Implement regulatory compliance checks
   - Export decisions in audit-friendly format

## Support & Documentation

- **API Documentation**: http://localhost:8000/docs (Swagger UI)
- **LangGraph Docs**: https://langchain-ai.github.io/langgraph/
- **Anthropic Claude**: https://console.anthropic.com/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **Streamlit Docs**: https://docs.streamlit.io/

## License

Internal Use Only - Banking System
