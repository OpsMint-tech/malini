"""
Log Simulator for Testing AI-Powered Log Monitoring System
Generates realistic log entries and sends them to the API.
"""

import requests
import random
import time
from datetime import datetime
import sys

# API endpoint
API_URL = "http://localhost:8000/api/logs"

# Log templates with varying patterns
LOG_TEMPLATES = {
    "INFO": [
        "User {user_id} logged in successfully",
        "Request processed successfully in {response_time}ms",
        "Database query completed in {response_time}ms",
        "Cache hit for key {key}",
        "Email notification sent to {email}",
        "File upload completed: {filename}",
        "API endpoint /api/{endpoint} called",
        "Background job {job_id} started",
        "Configuration reloaded successfully",
        "Health check passed"
    ],
    "WARNING": [
        "High memory usage detected: {memory}%",
        "Slow database query: {response_time}ms",
        "Retry attempt {attempt} for operation {operation}",
        "Deprecated API endpoint used: /api/{endpoint}",
        "Rate limit approaching for user {user_id}",
        "Cache miss for key {key}, fetching from database",
        "SSL certificate expires in {days} days"
    ],
    "ERROR": [
        "Failed to connect to database: Connection timeout",
        "Authentication failed for user {user_id}",
        "File not found: {filename}",
        "API request failed with status code {status_code}",
        "Invalid input: {error_message}",
        "Payment processing failed: {error_message}",
        "Email delivery failed: SMTP connection refused",
        "Disk space critical: {disk_usage}% used"
    ],
    "CRITICAL": [
        "Database connection pool exhausted",
        "Out of memory: Cannot allocate buffer",
        "System crash detected - initiating recovery",
        "Security breach detected: Unauthorized access attempt",
        "Data corruption detected in table {table_name}",
        "Service unavailable: All instances down"
    ]
}

# Variability patterns for anomaly generation
ANOMALY_PATTERNS = {
    "slow_response": lambda: random.randint(2000, 5000),  # Very slow response times
    "rapid_errors": lambda: "ERROR" if random.random() < 0.7 else "INFO",  # High error rate
    "memory_spike": lambda: random.randint(85, 99),  # High memory usage
}


def generate_log_entry(level=None, force_anomaly=False):
    """Generate a realistic log entry."""
    
    # Determine log level
    if level is None:
        if force_anomaly:
            # Higher chance of errors during anomaly simulation
            level = random.choices(
                ["INFO", "WARNING", "ERROR", "CRITICAL"],
                weights=[0.2, 0.3, 0.4, 0.1]
            )[0]
        else:
            # Normal distribution
            level = random.choices(
                ["INFO", "WARNING", "ERROR", "CRITICAL"],
                weights=[0.7, 0.2, 0.08, 0.02]
            )[0]
    
    # Select random template
    template = random.choice(LOG_TEMPLATES[level])
    
    # Generate placeholders
    placeholders = {
        "user_id": f"user_{random.randint(1000, 9999)}",
        "response_time": random.randint(50, 500) if not force_anomaly else ANOMALY_PATTERNS["slow_response"](),
        "key": f"cache_key_{random.randint(1, 100)}",
        "email": f"user{random.randint(1, 100)}@example.com",
        "filename": random.choice(["document.pdf", "image.jpg", "data.csv", "report.xlsx"]),
        "endpoint": random.choice(["users", "products", "orders", "analytics"]),
        "job_id": f"job_{random.randint(10000, 99999)}",
        "memory": random.randint(60, 80) if not force_anomaly else ANOMALY_PATTERNS["memory_spike"](),
        "attempt": random.randint(1, 3),
        "operation": random.choice(["database_write", "api_call", "file_upload"]),
        "days": random.randint(5, 30),
        "status_code": random.choice([400, 401, 403, 404, 500, 502, 503]),
        "error_message": random.choice([
            "Invalid format",
            "Missing required field",
            "Validation error",
            "Timeout exceeded"
        ]),
        "disk_usage": random.randint(85, 95),
        "table_name": random.choice(["users", "orders", "products", "transactions"])
    }
    
    # Format message
    message = template.format(**{k: v for k, v in placeholders.items() if f"{{{k}}}" in template})
    
    # Create log entry
    log_entry = {
        "level": level,
        "message": message,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "source": random.choice(["web-server-01", "api-gateway", "worker-node-03", "auth-service"]),
        "metadata": {
            "environment": "production",
            "version": "1.0.0"
        }
    }
    
    return log_entry


def send_log(log_entry):
    """Send log entry to the API."""
    try:
        response = requests.post(API_URL, json=log_entry, timeout=2)
        if response.status_code == 200:
            result = response.json()
            anomaly_indicator = "🚨" if result.get("anomaly_detected") else "✓"
            print(f"{anomaly_indicator} [{log_entry['level']:8}] {log_entry['message'][:80]}")
        else:
            print(f"❌ Error: {response.status_code}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Connection error: {e}")


def simulate_normal_traffic(duration_seconds=60, rate=2):
    """Simulate normal log traffic."""
    print(f"\n📊 Simulating normal traffic for {duration_seconds}s at {rate} logs/sec\n")
    
    end_time = time.time() + duration_seconds
    log_count = 0
    
    while time.time() < end_time:
        log_entry = generate_log_entry()
        send_log(log_entry)
        log_count += 1
        
        time.sleep(1 / rate)
    
    print(f"\n✓ Sent {log_count} logs\n")


def simulate_anomaly_burst(count=20):
    """Simulate a burst of anomalous logs."""
    print(f"\n⚠️  Simulating anomaly burst ({count} logs)\n")
    
    for i in range(count):
        log_entry = generate_log_entry(force_anomaly=True)
        send_log(log_entry)
        time.sleep(0.2)
    
    print(f"\n✓ Anomaly burst completed\n")


def interactive_mode():
    """Interactive mode for manual log generation."""
    print("\n🎮 Interactive Mode")
    print("=" * 60)
    print("Commands:")
    print("  1 - Send INFO log")
    print("  2 - Send WARNING log")
    print("  3 - Send ERROR log")
    print("  4 - Send CRITICAL log")
    print("  a - Simulate anomaly burst")
    print("  n - Start normal traffic (30s)")
    print("  q - Quit")
    print("=" * 60)
    
    while True:
        command = input("\nEnter command: ").strip().lower()
        
        if command == 'q':
            break
        elif command == '1':
            send_log(generate_log_entry("INFO"))
        elif command == '2':
            send_log(generate_log_entry("WARNING"))
        elif command == '3':
            send_log(generate_log_entry("ERROR"))
        elif command == '4':
            send_log(generate_log_entry("CRITICAL"))
        elif command == 'a':
            simulate_anomaly_burst(20)
        elif command == 'n':
            simulate_normal_traffic(30, 2)
        else:
            print("Invalid command")


def main():
    """Main entry point."""
    print("=" * 60)
    print("🚀 Log Simulator for AI-Powered Log Monitoring System")
    print("=" * 60)
    print(f"Target API: {API_URL}")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        mode = sys.argv[1]
        
        if mode == "normal":
            duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
            rate = float(sys.argv[3]) if len(sys.argv) > 3 else 2
            simulate_normal_traffic(duration, rate)
        
        elif mode == "anomaly":
            count = int(sys.argv[2]) if len(sys.argv) > 2 else 20
            simulate_anomaly_burst(count)
        
        elif mode == "mixed":
            # Mixed scenario: normal traffic with occasional anomaly bursts
            print("\n🔀 Mixed scenario: Normal traffic with anomaly bursts\n")
            for i in range(3):
                print(f"\n--- Round {i+1}/3 ---")
                simulate_normal_traffic(20, 2)
                simulate_anomaly_burst(10)
        
        else:
            print(f"Unknown mode: {mode}")
            print("Usage: python log_simulator.py [normal|anomaly|mixed|interactive]")
    
    else:
        # Default: interactive mode
        interactive_mode()
    
    print("\n👋 Simulation complete")


if __name__ == "__main__":
    main()
