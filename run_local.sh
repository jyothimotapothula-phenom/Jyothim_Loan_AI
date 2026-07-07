#!/bin/bash

set -e

echo "================================"
echo "Loan Approval AI System - Local Setup"
echo "================================"
echo ""

echo "[1/5] Loading environment variables..."
if [ ! -f .env ]; then
    cp .env.example .env
    echo "Created .env from .env.example - please update with your values"
fi

source .env

echo "[2/5] MySQL database already running locally"
sleep 2

echo "[3/5] Installing Python dependencies..."
pip install -q -r requirements.txt

echo "[4/5] Initializing database..."
python -m database.init_db --seed

echo "[5/5] Starting services..."
echo ""

# Find available port for FastAPI
find_available_port() {
    local port=$1
    while lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; do
        port=$((port + 1))
    done
    echo $port
}

API_PORT=$(find_available_port 8000)
STREAMLIT_PORT=$(find_available_port 8501)

echo "Services will start in the following order:"
echo "- FastAPI on port $API_PORT"
echo "- Streamlit on port $STREAMLIT_PORT"
echo ""
echo "Once all services are running, open http://localhost:$STREAMLIT_PORT in your browser"
echo ""

export FASTAPI_PORT=$API_PORT
python -m api.main &
API_PID=$!

sleep 5

streamlit run ui/streamlit_app.py --server.port=$STREAMLIT_PORT --logger.level=error

kill $API_PID 2>/dev/null || true
docker-compose down

echo ""
echo "================================"
echo "Cleanup complete"
echo "================================"
