# AI-Powered Real-Time Log Monitoring System

> **A fully stateless, real-time log processing pipeline with AI-powered anomaly detection**

![System Status](https://img.shields.io/badge/status-active-success)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green)

## 🎯 Overview

This MVP demonstrates a real-time log monitoring system where logs flow from servers → AI analysis → frontend with **zero persistence**. Every log is analyzed on-the-fly using statistical anomaly detection, and results are instantly streamed to connected clients via WebSockets.

### Key Features

- ✅ **Real-time Processing**: Logs are analyzed immediately upon receipt
- ✅ **AI-Powered Anomaly Detection**: Statistical methods (Z-score, percentile-based)
- ✅ **Zero Persistence**: Fully stateless, in-memory processing only
- ✅ **WebSocket Streaming**: Live updates to all connected clients
- ✅ **Premium Frontend**: Dark mode UI with glassmorphism and animations
- ✅ **Pattern Recognition**: Detects errors, slow responses, and unusual patterns

## 🏗️ Architecture

```
┌──────────────┐         ┌─────────────────┐         ┌────────────┐
│ Live Server  │──HTTP──>│  FastAPI Backend │<──WS──>│  Frontend  │
│   (Logs)     │         │  + AI Analyzer   │         │  (Browser) │
└──────────────┘         └─────────────────┘         └────────────┘
                                  │
                                  ▼
                         In-Memory Analysis
                         (No Storage)
```

### Components

1. **Backend** (`backend/`)
   - **FastAPI Server**: HTTP + WebSocket endpoints
   - **AI Analyzer**: Real-time anomaly detection using statistical methods
   - **Connection Manager**: Broadcasts to all connected WebSocket clients

2. **Frontend** (`frontend/`)
   - **Modern UI**: Dark mode with glassmorphism effects
   - **WebSocket Client**: Real-time log streaming
   - **Statistics Dashboard**: Live metrics (total logs, anomalies, error rate)

3. **Log Simulator** (`log_simulator.py`)
   - Generates realistic log entries for testing
   - Supports normal traffic and anomaly burst modes

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation

1. **Clone or navigate to the project directory**
   ```bash
   cd /Users/vigneshkumar/opsmint/logging-ai
   ```

2. **Install backend dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

### Running the System

#### 1. Start the Backend Server

```bash
cd backend
python main.py
```

The server will start on `http://localhost:8000`

**Endpoints:**
- `POST /api/logs` - Receive log entries
- `WS /ws` - WebSocket for real-time streaming
- `GET /api/stats` - Get current statistics

#### 2. Start the Frontend

In a new terminal:

```bash
cd frontend
python -m http.server 8080
```

Open your browser to: **http://localhost:8080**

#### 3. Simulate Logs

In a new terminal:

```bash
cd /Users/vigneshkumar/opsmint/logging-ai
python log_simulator.py
```

**Simulator Modes:**

```bash
# Interactive mode (default)
python log_simulator.py

# Normal traffic (60 seconds, 2 logs/sec)
python log_simulator.py normal 60 2

# Anomaly burst (20 anomalous logs)
python log_simulator.py anomaly 20

# Mixed scenario (normal traffic + anomaly bursts)
python log_simulator.py mixed
```

## 📊 Usage Example

### Sending Logs via API

```bash
curl -X POST http://localhost:8000/api/logs \
  -H "Content-Type: application/json" \
  -d '{
    "level": "ERROR",
    "message": "Database connection failed: timeout after 5000ms",
    "timestamp": "2025-12-03T17:08:38.123Z",
    "source": "api-gateway",
    "metadata": {
      "environment": "production",
      "version": "1.0.0"
    }
  }'
```

### Python Example

```python
import requests

log_entry = {
    "level": "INFO",
    "message": "User user_1234 logged in successfully",
    "timestamp": "2025-12-03T17:08:38.123Z",
    "source": "web-server-01"
}

response = requests.post("http://localhost:8000/api/logs", json=log_entry)
print(response.json())
```

## 🤖 AI Anomaly Detection

The AI analyzer uses multiple techniques to detect anomalies in real-time:

### Detection Methods

1. **Severity Analysis**
   - ERROR and CRITICAL logs are flagged
   - Anomaly score increases based on severity

2. **Response Time Analysis**
   - Tracks response times using sliding window
   - Detects outliers using 95th/99th percentile thresholds

3. **Error Rate Monitoring**
   - Calculates error rate in recent logs
   - Alerts when error rate exceeds 30%

4. **Pattern Recognition**
   - Stack traces and exceptions
   - Database/connection issues
   - Authentication failures
   - Resource constraints (memory, disk, CPU)

5. **Statistical Anomaly Detection**
   - Z-score analysis for message length
   - Flags messages >2.5 standard deviations from mean

### Anomaly Score

Each log receives an anomaly score (0.0 - 1.0):
- **< 0.3**: Normal
- **0.3 - 0.6**: Suspicious
- **> 0.6**: Anomaly

## 🎨 Frontend Features

- **Real-time Log Stream**: Logs appear instantly as they're received
- **Color-Coded Levels**: INFO (blue), WARNING (yellow), ERROR (red), CRITICAL (bright red)
- **Anomaly Highlights**: Pulsing animation for detected anomalies
- **Live Statistics**: Total logs, anomaly count, error rate, avg response time
- **Auto-scroll**: Automatically scrolls to latest logs (toggleable)
- **Glassmorphism Design**: Premium dark mode with blur effects
- **Responsive Layout**: Works on desktop and mobile devices

## 🔧 Configuration

### Backend Settings

Edit `backend/main.py`:

```python
# Window size for AI analysis (number of logs to keep in memory)
analyzer = AILogAnalyzer(window_size=100)

# Server configuration
uvicorn.run("main:app", host="0.0.0.0", port=8000)
```

### AI Analyzer Tuning

Edit `backend/ai_analyzer.py`:

```python
# Error rate threshold (default: 30%)
if error_rate > 0.3:
    # Flag as anomaly

# Z-score threshold (default: 2.5)
if abs(z_score) > 2.5:
    # Flag as anomaly
```

## 📁 Project Structure

```
logging-ai/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── ai_analyzer.py       # AI anomaly detection module
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── index.html          # Main HTML structure
│   ├── style.css           # Premium dark mode styles
│   └── app.js              # WebSocket client logic
├── log_simulator.py        # Log generation tool
└── README.md              # This file
```

## 🧪 Testing

### Test Scenarios

1. **Normal Traffic**
   ```bash
   python log_simulator.py normal 30 2
   ```
   Verify logs appear in real-time with proper color coding.

2. **Anomaly Detection**
   ```bash
   python log_simulator.py anomaly 20
   ```
   Verify anomalies are highlighted with warnings and insights.

3. **WebSocket Reconnection**
   - Stop backend server
   - Verify "Disconnected - Reconnecting..." status
   - Restart server
   - Verify automatic reconnection

4. **Multiple Clients**
   - Open frontend in multiple browser tabs
   - Run log simulator
   - Verify all clients receive the same updates

## 🚦 System Status

Check system health:

```bash
# API health check
curl http://localhost:8000/

# Get current statistics
curl http://localhost:8000/api/stats
```

## 🛠️ Troubleshooting

### Backend won't start
- Check if port 8000 is available: `lsof -i :8000`
- Verify Python dependencies: `pip install -r backend/requirements.txt`

### Frontend not connecting
- Verify backend is running on port 8000
- Check browser console for WebSocket errors
- Ensure firewall allows WebSocket connections

### No logs appearing
- Verify backend is running
- Check if frontend is connected (green status dot)
- Try sending a test log via curl

## 📝 License

This is an MVP demonstration project.

## 🤝 Contributing

This is a demonstration MVP. Feel free to extend and customize for your needs.

---

**Built with ❤️ using FastAPI, WebSockets, and Modern Web Technologies**
