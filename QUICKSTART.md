# Quick Start - Loan Approval AI System

## 1️⃣ Prerequisites

- ✅ Python 3.8+
- ✅ Docker & Docker Compose
- ✅ Anthropic API Key (get from https://console.anthropic.com/)

## 2️⃣ Setup (5 minutes)

### Clone the repo
```bash
cd /home/ubuntu/Desktop/demo
```

### Configure environment
```bash
cp .env.example .env
```
Edit `.env` and add your `ANTHROPIC_API_KEY`

### Install Python packages
```bash
pip install -r requirements.txt
```

### Start MySQL
```bash
docker-compose up -d
sleep 5  # Wait for MySQL to start
```

### Initialize database
```bash
python -m database.init_db --seed
```

## 3️⃣ Run the System

### Terminal 1 - Start FastAPI
```bash
python -m api.main
# Runs on http://localhost:8000
```

### Terminal 2 - Start Streamlit UI
```bash
streamlit run ui/streamlit_app.py
# Opens on http://localhost:8501
```

## 4️⃣ Test the System

### Via Streamlit UI (Recommended)
1. Open http://localhost:8501 in browser
2. Go to "New Application" tab
3. Fill in test data:
   - Applicant ID: `APP001`
   - Age: `35`
   - Income: `$75,000`
   - Employment: `Employed`
   - Credit Score: `750`
   - Loan Amount: `$200,000`
   - Tenure: `60 months`
   - Liabilities: `$50,000`
   - Location: `Metropolitan`
4. Click "Submit Application"
5. View decision in seconds!

### Via API (Manual Testing)
```bash
curl -X POST http://localhost:8000/api/applications/submit \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "income": 75000,
    "employment_type": "Employed",
    "credit_score": 750,
    "loan_amount": 200000,
    "tenure_months": 60,
    "existing_liabilities": 50000,
    "location": "Metropolitan"
  }'
```

## 5️⃣ What Happens Behind the Scenes

```
User Form → FastAPI → LangGraph Orchestrator
                         ↓
                    6-Stage Pipeline:
                    1. Validate Input
                    2. Fetch Applicant Profile
                    3. Analyze Financial Risk
                    4. Synthesize Decision
                    5. Log to Database
                    6. Return Result
                         ↓
                    Back to UI with:
                    - Decision (APPROVED/REJECTED/REVIEW)
                    - Risk Score (0-100)
                    - Confidence Level
                    - Key Factors
                    - Explanation
```

## 6️⃣ Sample Test Data

### Good Applicant (Should be APPROVED)
```
Applicant ID: GOOD001
Income: $100,000
Credit Score: 780
Employment: Employed
Debt-to-Income: 0.30
Location: Metropolitan
```

### Risky Applicant (Should go to REVIEW)
```
Applicant ID: RISKY001
Income: $40,000
Credit Score: 620
Employment: Freelancer
Debt-to-Income: 0.55
Location: Rural Area
```

### High Risk (Should be REJECTED)
```
Applicant ID: RISK001
Income: $30,000
Credit Score: 550
Employment: Unemployed
Debt-to-Income: 0.80
Location: Developing Region
```

## 7️⃣ Verify Everything Works

### Health Check
```bash
curl http://localhost:8000/api/health
# Should return: {"status": "healthy", ...}
```

### View Application History
```bash
curl http://localhost:8000/api/applications?limit=5
# Lists recent applications
```

### Check Application Status
```bash
curl http://localhost:8000/api/applications/{application_id}
# Shows full decision details
```

## 8️⃣ Stopping the System

### Stop Services
```bash
# Press Ctrl+C in each terminal

# Stop MySQL
docker-compose down
```

### Clean Up
```bash
# Remove Docker volume (database)
docker-compose down -v
```

## 📊 What's Actually Happening

The system runs a **6-stage pipeline** for each application:

### Stage 1: Validation
- Checks all required fields present
- Validates data types and ranges

### Stage 2: Profile Analysis
- Queries applicant database
- Calculates income stability (0.0-1.0)
- Determines employment risk level

### Stage 3: Risk Analysis
- Calculates Debt-to-Income ratio
- Assesses credit risk
- Detects loan anomalies
- Evaluates location risk

### Stage 4: Decision Synthesis
- Weighs all risk factors:
  - DTI Risk: 40%
  - Credit Risk: 35%
  - Anomalies: 25%
- Generates final risk score (0-100)
- Determines classification

### Stage 5: Compliance
- Logs decision to database
- Records risk score & confidence
- Stores key decision factors

### Stage 6: Output
- Returns results to API
- Displays in UI

## 🎯 Key Decision Rules

```
Risk Score 0-25   → APPROVED (Very confident)
Risk Score 25-50  → APPROVED (Confident)
Risk Score 50-70  → REVIEW (Manual review needed)
Risk Score 70+    → REJECTED (High risk)
```

## 🔧 Troubleshooting

### Port Already in Use
```bash
# Find process on port 8000
lsof -i :8000
# Kill it
kill -9 <PID>
```

### MySQL Connection Error
```bash
# Check MySQL is running
docker-compose ps

# View logs
docker-compose logs mysql

# Restart
docker-compose restart mysql
sleep 5
python -m database.init_db --seed
```

### Anthropic API Error
- Verify API key in `.env`
- Check key is not expired
- Ensure quota not exceeded

## 📖 Learn More

- **Full Setup Guide**: See `SETUP.md`
- **Architecture**: See `SETUP.md` - Architecture section
- **API Docs**: http://localhost:8000/docs (when API running)
- **Code Structure**: Browse `api/`, `orchestration/`, `mcp_servers/`

## 🚀 Next Steps

After testing locally:
1. Try different applicant profiles
2. Check database with: `docker exec loan_approval_db mysql -u loan_user -p loan_approval`
3. Explore API endpoints with Swagger UI
4. Review decision logs in database
5. Consider deploying with Docker containers

---

**Ready?** Let's go! 💰
