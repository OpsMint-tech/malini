"""
FastAPI Backend for AI-Powered Log Monitoring System
Real-time log processing with WebSocket streaming.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import asyncio

from ai_analyzer import AILogAnalyzer


# Pydantic models
class LogEntry(BaseModel):
    """Log entry schema."""
    level: str = Field(..., description="Log level (INFO, WARNING, ERROR, CRITICAL)")
    message: str = Field(..., description="Log message")
    timestamp: Optional[str] = Field(None, description="ISO timestamp")
    source: Optional[str] = Field(None, description="Log source/service name")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional metadata")


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections for broadcasting."""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept and store new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✓ Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove disconnected WebSocket."""
        self.active_connections.remove(websocket)
        print(f"✗ Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error broadcasting to client: {e}")
                disconnected.append(connection)
        
        # Clean up disconnected clients
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)


# Initialize FastAPI app
app = FastAPI(
    title="AI Log Monitoring API",
    description="Real-time log monitoring with AI-powered anomaly detection",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
manager = ConnectionManager()
analyzer = AILogAnalyzer(window_size=100)


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "AI-Powered Log Monitoring System",
        "version": "1.0.0",
        "endpoints": {
            "logs": "/api/logs (POST)",
            "websocket": "/ws (WebSocket)",
            "stats": "/api/stats (GET)"
        },
        "status": "running",
        "active_connections": len(manager.active_connections)
    }


@app.post("/api/logs")
async def receive_log(log_entry: LogEntry):
    """
    Receive a log entry, analyze it with AI, and broadcast to connected clients.
    
    This is the main entry point for logs from external servers.
    """
    try:
        # Add timestamp if not provided
        if not log_entry.timestamp:
            log_entry.timestamp = datetime.utcnow().isoformat() + "Z"
        
        # Convert to dict
        log_dict = log_entry.dict()
        
        # Analyze with AI
        enriched_log = analyzer.analyze(log_dict)
        
        # Broadcast to all WebSocket clients
        await manager.broadcast({
            "type": "log",
            "data": enriched_log
        })
        
        # Log anomalies to console for monitoring
        if enriched_log["analysis"]["is_anomaly"]:
            print(f"⚠️  ANOMALY: {log_entry.level} - {log_entry.message[:100]}")
        
        return {
            "status": "success",
            "message": "Log received and analyzed",
            "anomaly_detected": enriched_log["analysis"]["is_anomaly"],
            "anomaly_score": enriched_log["analysis"]["anomaly_score"]
        }
    
    except Exception as e:
        print(f"Error processing log: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing log: {str(e)}")


@app.get("/api/stats")
async def get_statistics():
    """Get current statistics from the AI analyzer."""
    try:
        stats = analyzer.get_statistics()
        return {
            "status": "success",
            "statistics": stats,
            "active_connections": len(manager.active_connections)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting statistics: {str(e)}")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time log streaming to frontend clients.
    
    Clients connect here to receive live log updates and AI analysis results.
    """
    await manager.connect(websocket)
    
    try:
        # Send initial connection success message
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "message": "Connected to AI Log Monitoring System"
        })
        
        # Keep connection alive and listen for client messages
        while True:
            try:
                # Receive messages from client (e.g., ping/pong for keepalive)
                data = await websocket.receive_text()
                
                # Handle client requests
                try:
                    message = json.loads(data)
                    
                    if message.get("type") == "ping":
                        await websocket.send_json({"type": "pong"})
                    
                    elif message.get("type") == "get_stats":
                        stats = analyzer.get_statistics()
                        await websocket.send_json({
                            "type": "stats",
                            "data": stats
                        })
                
                except json.JSONDecodeError:
                    pass  # Ignore non-JSON messages
            
            except WebSocketDisconnect:
                break
            except Exception as e:
                print(f"WebSocket error: {e}")
                break
    
    finally:
        manager.disconnect(websocket)


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    print("=" * 60)
    print("🚀 AI-Powered Log Monitoring System Started")
    print("=" * 60)
    print("📡 Log Receiver API: http://localhost:8000/api/logs")
    print("🔌 WebSocket Endpoint: ws://localhost:8000/ws")
    print("📊 Statistics API: http://localhost:8000/api/stats")
    print("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    print("👋 Shutting down AI Log Monitoring System...")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
