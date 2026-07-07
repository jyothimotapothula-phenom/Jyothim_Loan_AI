# 💰 Multi-Agent Agentic AI Loan Approval System

> **Intelligent, Explainable, and Scalable Automated Loan Application Processing**

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Orchestration-purple.svg)](https://langchain-ai.github.io/langgraph/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-red.svg)](https://streamlit.io/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-blue.svg)](https://www.mysql.com/)

---

## 🎯 Overview

A **distributed, microservices-based Agentic AI system** that automates loan application analysis using multiple domain-specific agents coordinated by LangGraph orchestration.

### Key Capabilities

- 🤖 **Multi-Agent Architecture** - Independent agents for specialized analysis
- 🧠 **Claude Sonnet Integration** - State-of-the-art language model for reasoning
- 📊 **Explainable Decisions** - Transparent risk scoring with key factors
- ⚡ **Real-time Processing** - Sub-second application analysis
- 🔐 **Audit Trail** - Complete decision history and compliance logging
- 🎨 **Modern UI** - Interactive Streamlit chatbot interface
- 🚀 **Production-Ready** - Docker containerization, error handling, tests

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Chatbot UI                     │
│                    (http://localhost:8501)                  │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  FastAPI REST Service                        │
│                  (http://localhost:8000)                     │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│            LangGraph Orchestration Engine                    │
│                  (6-Stage Pipeline)                          │
└────┬────────────┬────────────┬──────────────┬────────────────┘
     │            │            │              │
┌────▼──┐    ┌───▼───┐    ┌───▼───┐    ┌────▼──────┐
│MCP-1  │    │MCP-2  │    │MCP-3  │    │MCP-4      │
│Agent: │    │Agent: │    │Agent: │    │Agent:     │
│App DB │    │Risk   │    │Decis. │    │Notif.     │
└────┬──┘    └───┬───┘    └───┬───┘    └────┬──────┘
     │           │            │             │
     └───────────┴────────────┴─────────────┘
                │
         ┌──────▼──────┐
         │   MySQL DB  │
         │  (Persist)  │
         └─────────────┘
```

---

## ⚡ Quick Start (5 minutes)

### Prerequisites
- Python 3.8+
- Docker & Docker Compose
- Anthropic API Key (https://console.anthropic.com/)

### Setup

```bash
# 1. Clone/Navigate
cd /home/ubuntu/Desktop/demo

# 2. Configure
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY

# 3. Install
pip install -r requirements.txt

# 4. Start Database
docker-compose up -d
sleep 5

# 5. Initialize
python -m database.init_db --seed

# 6. Run API (Terminal 1)
python -m api.main
# Available at http://localhost:8000

# 7. Run UI (Terminal 2)
streamlit run ui/streamlit_app.py
# Opens at http://localhost:8501
```

**That's it!** Navigate to http://localhost:8501 and start submitting applications.

---

## 📋 Loan Application Processing

### The 6-Stage Pipeline

1. **VALIDATE** ✔️
   - Verify all required fields present
   - Validate data types and ranges

2. **PROFILE_ANALYSIS** 👤
   - Query applicant database
   - Calculate income stability score
   - Assess employment risk level

3. **RISK_ANALYSIS** 📊
   - Calculate debt-to-income ratio
   - Evaluate credit risk
   - Detect loan anomalies
   - Assess location-based risk

4. **DECISION** 🎯
   - Synthesize all risk factors
   - Generate final risk score (0-100)
   - Determine classification

5. **COMPLIANCE** ✅
   - Log decision to database
   - Record all metrics
   - Send notifications

6. **OUTPUT** 📤
   - Return to user with full details

### Decision Outcomes

| Risk Score | Decision | Confidence | Action |
|-----------|----------|-----------|--------|
| 0-25 | ✅ **APPROVED** | 90% | Auto-approve, proceed |
| 25-50 | ✅ **APPROVED** | 75% | Auto-approve, proceed |
| 50-70 | ⏳ **REVIEW** | 70% | Manual review needed |
| 70+ | ❌ **REJECTED** | 85% | Auto-reject |

---

## 🎨 User Interface

### Features

- **New Application Tab**
  - Interactive form with all required fields
  - Real-time validation
  - Instant decision display
  - Risk metrics visualization

- **Check Status Tab**
  - Query application by ID
  - View complete decision details
  - Track decision timeline

- **History Tab**
  - Browse recent applications
  - Filter by applicant or status
  - Export decision records

---

## 🔌 REST API Endpoints

### Health Check
```bash
GET /api/health
```

### Submit Application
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

Response:
{
  "application_id": "uuid",
  "decision": "APPROVED",
  "risk_score": 32.5,
  "confidence_level": 85.0,
  "key_factors": [...],
  "explanation": "..."
}
```

### Get Status
```bash
GET /api/applications/{application_id}
```

### List Applications
```bash
GET /api/applications?skip=0&limit=10
```

Interactive documentation: http://localhost:8000/docs

---

## 🗄️ Database Schema

### applicants
```sql
- applicant_id (PK, unique)
- age, income
- employment_type
- credit_score
- created_at
```

### loan_applications
```sql
- application_id (PK, unique)
- applicant_id (FK)
- loan_amount, tenure_months
- existing_liabilities, location
- status (PENDING/APPROVED/REJECTED/REVIEW)
- created_at, updated_at
```

### credit_history
```sql
- applicant_id (FK)
- credit_score
- payment_history (EXCELLENT/GOOD/FAIR/POOR)
- number_of_inquiries
- defaulted_loans
```

### decision_logs
```sql
- application_id (FK, unique)
- decision, risk_score, confidence_level
- debt_to_income_ratio, location_risk_score
- key_factors, explanation
- created_at
```

---

## 📁 Project Structure

```
demo/
├── 📊 database/                    # Data Layer
│   ├── config.py                   # Connection setup
│   ├── models.py                   # SQLAlchemy ORM
│   └── init_db.py                  # Initialization
│
├── 🤖 mcp_servers/                 # Domain Agents (4)
│   ├── applicant_db.py            # Agent 1: Profile
│   ├── risk_rules.py              # Agent 2: Risk
│   ├── decision_synthesis.py      # Agent 3: Decision
│   └── notification_system.py     # Agent 4: Compliance
│
├── 🔄 orchestration/               # Workflow Orchestration
│   └── graph.py                    # LangGraph StateGraph
│
├── 🌐 api/                         # REST Service
│   ├── main.py                     # FastAPI app
│   └── schemas.py                  # Data models
│
├── 🎨 ui/                          # Frontend
│   └── streamlit_app.py            # Chatbot UI
│
├── 🧪 tests/                       # Quality Assurance
│   └── test_api.py                 # Integration tests
│
├── 📦 requirements.txt             # Dependencies
├── 🐳 docker-compose.yml           # MySQL setup
├── 📝 .env.example                 # Config template
└── 📚 Documentation
    ├── README.md                   # This file
    ├── QUICKSTART.md               # 5-min guide
    ├── SETUP.md                    # Full setup
    └── PROJECT_SUMMARY.md          # Project overview
```

---

## 🧪 Testing

### Run Integration Tests
```bash
pytest tests/test_api.py -v
```

### Test Scenarios

**Good Applicant (APPROVED)**
```
Income: $100,000 | Credit: 780 | Employment: Employed | Location: Metropolitan
```

**Risky Applicant (REVIEW)**
```
Income: $40,000 | Credit: 620 | Employment: Freelancer | Location: Rural
```

**High Risk (REJECTED)**
```
Income: $30,000 | Credit: 550 | Employment: Unemployed | Location: Developing Region
```

---

## 🔐 Security & Compliance

- ✅ **Input Validation** - Pydantic schemas enforce data types
- ✅ **SQL Injection Protection** - SQLAlchemy ORM prevents injection
- ✅ **Audit Trail** - Complete decision history for compliance
- ✅ **Environment Secrets** - API keys in .env (not in code)
- ✅ **CORS Enabled** - Secure cross-origin requests
- ✅ **Error Handling** - Graceful error responses
- ✅ **Database Transactions** - ACID compliance

---

## 🚀 Deployment

### Docker Deployment
```bash
docker build -t loan-approval-api -f Dockerfile.api .
docker run -p 8000:8000 --env-file .env loan-approval-api

docker build -t loan-approval-ui -f Dockerfile.ui .
docker run -p 8501:8501 --env-file .env loan-approval-ui
```

### Cloud Deployment (AWS)
- Use ECS for FastAPI and Streamlit
- RDS for MySQL database
- ALB for load balancing
- CloudWatch for monitoring

---

## 📊 Monitoring & Observability

### Logs
- Application logs → `./logs/`
- Database logs → `docker-compose logs mysql`
- API access logs → Uvicorn stdout

### Metrics
- Application processing time
- Decision distribution (APPROVED/REJECTED/REVIEW)
- Average risk scores
- API response times

### Health Checks
```bash
curl http://localhost:8000/api/health
# Output: {"status": "healthy", "database": "connected", ...}
```

---

## 🛠️ Troubleshooting

### Issue: Port Already in Use
```bash
# Find and kill process
lsof -i :8000
kill -9 <PID>
```

### Issue: MySQL Connection Refused
```bash
# Check MySQL container
docker-compose ps

# Restart MySQL
docker-compose restart mysql
sleep 5
python -m database.init_db --seed
```

### Issue: API Not Responding
```bash
# Check API logs
python -m api.main

# Verify database connection
python -c "from database.config import SessionLocal; db = SessionLocal(); db.execute('SELECT 1')"
```

### Issue: Anthropic API Error
- Verify API key in `.env`
- Check quota at https://console.anthropic.com/
- Ensure key hasn't expired

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **README.md** | Project overview (this file) |
| **QUICKSTART.md** | 5-minute setup guide |
| **SETUP.md** | Comprehensive setup & architecture |
| **PROJECT_SUMMARY.md** | Technical details & roadmap |
| **API Docs** | Interactive Swagger at `/docs` |

---

## 🎓 Key Concepts

### Multi-Agent Architecture
Each agent handles a specific domain and communicates via MCP protocol:
- **Applicant DB Agent** - Profile data retrieval
- **Risk Rules Agent** - Financial calculations
- **Decision Agent** - Classification logic
- **Notification Agent** - Compliance & logging

### LangGraph Orchestration
State machine managing agent workflow with:
- Conditional routing
- Error handling
- State persistence
- Async execution

### Explainability
Every decision includes:
- Risk score breakdown
- Key influencing factors
- Confidence level
- Detailed explanation

---

## 🔮 Roadmap

### Phase 1 (Current) ✅
- [x] Multi-agent framework
- [x] LangGraph orchestration
- [x] FastAPI REST API
- [x] Streamlit UI
- [x] MySQL database
- [x] Integration tests

### Phase 2 (Planned)
- [ ] Advanced ML risk models
- [ ] Real-time dashboard
- [ ] Batch processing
- [ ] Elasticsearch integration
- [ ] Kubernetes deployment
- [ ] Payment gateway
- [ ] Document OCR
- [ ] Video KYC

### Phase 3 (Future)
- [ ] Blockchain audit trail
- [ ] API marketplace
- [ ] Mobile app
- [ ] Third-party integrations
- [ ] Regulatory compliance reporting
- [ ] Advanced analytics

---

## 🤝 Contributing

This is a demonstration project. For modifications:

1. Create a feature branch
2. Implement changes
3. Run tests: `pytest tests/ -v`
4. Verify with: `python -m api.main`
5. Document changes

---

## 📞 Support

- **Questions?** Check `SETUP.md` or `QUICKSTART.md`
- **Issues?** See Troubleshooting section
- **API Help?** Visit http://localhost:8000/docs
- **Anthropic Docs?** https://docs.anthropic.com

---

## 📄 License

Internal Use Only - Banking System Demo

---

## 🙏 Acknowledgments

Built with:
- [Anthropic Claude](https://www.anthropic.com/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Streamlit](https://streamlit.io/)
- [SQLAlchemy](https://www.sqlalchemy.org/)

---

## ✨ Highlights

> **"The future of banking is intelligent, explainable, and fast."**

This system demonstrates:
- ✅ Production-grade Python architecture
- ✅ AI/ML integration at scale
- ✅ Comprehensive documentation
- ✅ Enterprise security practices
- ✅ Real-world business logic
- ✅ Complete audit trail

**Ready to deploy and scale?** Let's go! 🚀

---

<div align="center">

### 💰 Multi-Agent Agentic AI Loan Approval System

**Making intelligent lending decisions at the speed of thought**

[📖 Full Documentation](./SETUP.md) • [⚡ Quick Start](./QUICKSTART.md) • [📊 Architecture](./PROJECT_SUMMARY.md)

---

**Built by**: Claude Code | **Version**: 1.0.0 | **Status**: Production-Ready ✨

</div>
