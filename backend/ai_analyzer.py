"""
AI Analysis Module for Real-Time Log Anomaly Detection
Performs in-memory analysis without any persistence.
"""

import re
from typing import Dict, List, Any
from collections import deque
from datetime import datetime
import numpy as np


class AILogAnalyzer:
    """Real-time AI-powered log analyzer using statistical methods."""
    
    def __init__(self, window_size: int = 100):
        """
        Initialize the analyzer with a sliding window for real-time analysis.
        
        Args:
            window_size: Number of recent logs to keep in memory for pattern analysis
        """
        self.window_size = window_size
        self.log_history = deque(maxlen=window_size)
        self.error_patterns = deque(maxlen=window_size)
        self.response_times = deque(maxlen=window_size)
        
    def analyze(self, log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a log entry in real-time and detect anomalies.
        
        Args:
            log_entry: Dictionary containing log data (level, message, timestamp, etc.)
            
        Returns:
            Enriched log entry with AI analysis results
        """
        # Store in history
        self.log_history.append(log_entry)
        
        # Initialize analysis result
        analysis = {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "insights": [],
            "patterns_detected": []
        }
        
        # Extract log level
        level = log_entry.get("level", "INFO").upper()
        message = log_entry.get("message", "")
        
        # 1. Severity-based analysis
        if level in ["ERROR", "CRITICAL"]:
            analysis["is_anomaly"] = True
            analysis["anomaly_score"] += 0.5
            analysis["insights"].append(f"High severity: {level} level detected")
        
        # 2. Response time analysis
        response_time = self._extract_response_time(message)
        if response_time is not None:
            self.response_times.append(response_time)
            if len(self.response_times) >= 10:
                is_slow, percentile = self._is_slow_response(response_time)
                if is_slow:
                    analysis["is_anomaly"] = True
                    analysis["anomaly_score"] += 0.4
                    analysis["insights"].append(
                        f"High response time: {response_time}ms (>{percentile}th percentile)"
                    )
        
        # 3. Error pattern detection
        if level in ["ERROR", "CRITICAL", "WARNING"]:
            self.error_patterns.append(message)
            error_rate = self._calculate_error_rate()
            if error_rate > 0.3:  # More than 30% errors in recent logs
                analysis["is_anomaly"] = True
                analysis["anomaly_score"] += 0.3
                analysis["insights"].append(
                    f"High error rate: {error_rate:.1%} in recent logs"
                )
        
        # 4. Unusual patterns in message
        unusual_patterns = self._detect_unusual_patterns(message)
        if unusual_patterns:
            analysis["is_anomaly"] = True
            analysis["anomaly_score"] += 0.2
            analysis["patterns_detected"].extend(unusual_patterns)
        
        # 5. Statistical anomaly detection using Z-score
        if len(self.log_history) >= 20:
            z_score = self._calculate_message_length_zscore(message)
            if abs(z_score) > 2.5:  # More than 2.5 standard deviations
                analysis["is_anomaly"] = True
                analysis["anomaly_score"] += 0.1
                analysis["insights"].append(
                    f"Unusual message length (Z-score: {z_score:.2f})"
                )
        
        # Cap anomaly score at 1.0
        analysis["anomaly_score"] = min(analysis["anomaly_score"], 1.0)
        
        # Add analysis to log entry
        enriched_log = {**log_entry, "analysis": analysis}
        
        return enriched_log
    
    def _extract_response_time(self, message: str) -> float:
        """Extract response time from log message if present."""
        # Look for patterns like "response_time: 123ms" or "took 456ms"
        patterns = [
            r'response[_\s]time[:\s]+(\d+(?:\.\d+)?)\s*ms',
            r'took\s+(\d+(?:\.\d+)?)\s*ms',
            r'(\d+(?:\.\d+)?)\s*ms\s+response',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, message, re.IGNORECASE)
            if match:
                return float(match.group(1))
        
        return None
    
    def _is_slow_response(self, response_time: float) -> tuple[bool, int]:
        """
        Check if response time is anomalously slow using percentile-based detection.
        
        Returns:
            Tuple of (is_slow, percentile_exceeded)
        """
        if len(self.response_times) < 10:
            return False, 0
        
        times_array = np.array(self.response_times)
        p95 = np.percentile(times_array, 95)
        p99 = np.percentile(times_array, 99)
        
        if response_time > p99:
            return True, 99
        elif response_time > p95:
            return True, 95
        
        return False, 0
    
    def _calculate_error_rate(self) -> float:
        """Calculate error rate in recent logs."""
        if len(self.log_history) == 0:
            return 0.0
        
        error_count = sum(
            1 for log in self.log_history
            if log.get("level", "").upper() in ["ERROR", "CRITICAL", "WARNING"]
        )
        
        return error_count / len(self.log_history)
    
    def _detect_unusual_patterns(self, message: str) -> List[str]:
        """Detect unusual patterns in log messages."""
        patterns_found = []
        
        # Check for stack traces
        if "Traceback" in message or "Exception" in message:
            patterns_found.append("Stack trace detected")
        
        # Check for database errors
        if any(keyword in message.lower() for keyword in ["sql", "database", "connection refused", "timeout"]):
            patterns_found.append("Database/Connection issue")
        
        # Check for authentication/authorization issues
        if any(keyword in message.lower() for keyword in ["unauthorized", "forbidden", "authentication failed", "access denied"]):
            patterns_found.append("Auth issue detected")
        
        # Check for memory/resource issues
        if any(keyword in message.lower() for keyword in ["out of memory", "memory leak", "disk full", "cpu"]):
            patterns_found.append("Resource constraint")
        
        return patterns_found
    
    def _calculate_message_length_zscore(self, message: str) -> float:
        """Calculate Z-score for message length compared to recent history."""
        current_length = len(message)
        lengths = [len(log.get("message", "")) for log in self.log_history]
        
        mean_length = np.mean(lengths)
        std_length = np.std(lengths)
        
        if std_length == 0:
            return 0.0
        
        z_score = (current_length - mean_length) / std_length
        return z_score
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get current statistics from the analyzer."""
        total_logs = len(self.log_history)
        
        if total_logs == 0:
            return {
                "total_logs": 0,
                "error_rate": 0.0,
                "avg_response_time": 0.0,
                "anomaly_count": 0
            }
        
        error_count = sum(
            1 for log in self.log_history
            if log.get("level", "").upper() in ["ERROR", "CRITICAL"]
        )
        
        anomaly_count = sum(
            1 for log in self.log_history
            if log.get("analysis", {}).get("is_anomaly", False)
        )
        
        avg_response_time = (
            np.mean(self.response_times) if len(self.response_times) > 0 else 0.0
        )
        
        return {
            "total_logs": total_logs,
            "error_rate": error_count / total_logs if total_logs > 0 else 0.0,
            "avg_response_time": float(avg_response_time),
            "anomaly_count": anomaly_count
        }
