/**
 * Frontend WebSocket Client for AI Log Monitoring System
 * Handles real-time log streaming and display
 */

class LogMonitor {
    constructor() {
        this.ws = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 10;
        this.reconnectDelay = 1000;
        this.autoScroll = true;
        this.stats = {
            totalLogs: 0,
            anomalyCount: 0,
            errorRate: 0,
            avgResponseTime: 0
        };

        this.init();
    }

    init() {
        this.setupEventListeners();
        this.connect();
    }

    setupEventListeners() {
        // Clear logs button
        document.getElementById('clearLogs').addEventListener('click', () => {
            this.clearLogs();
        });

        // Toggle auto-scroll button
        const autoScrollBtn = document.getElementById('toggleAutoScroll');
        autoScrollBtn.addEventListener('click', () => {
            this.autoScroll = !this.autoScroll;
            autoScrollBtn.innerHTML = `<span>📜</span> Auto-scroll: ${this.autoScroll ? 'ON' : 'OFF'}`;
        });

        // Detect manual scrolling
        const logContainer = document.getElementById('logContainer');
        logContainer.addEventListener('scroll', () => {
            const isAtBottom = logContainer.scrollHeight - logContainer.scrollTop <= logContainer.clientHeight + 50;
            if (!isAtBottom && this.autoScroll) {
                // User scrolled up, disable auto-scroll
                this.autoScroll = false;
                document.getElementById('toggleAutoScroll').innerHTML = '<span>📜</span> Auto-scroll: OFF';
            }
        });
    }

    connect() {
        const wsUrl = 'ws://localhost:8000/ws';
        console.log('Connecting to WebSocket:', wsUrl);

        this.updateConnectionStatus('connecting', 'Connecting...');

        try {
            this.ws = new WebSocket(wsUrl);

            this.ws.onopen = () => {
                console.log('✓ WebSocket connected');
                this.reconnectAttempts = 0;
                this.reconnectDelay = 1000;
                this.updateConnectionStatus('connected', 'Connected');
            };

            this.ws.onmessage = (event) => {
                this.handleMessage(event.data);
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket error:', error);
            };

            this.ws.onclose = () => {
                console.log('✗ WebSocket disconnected');
                this.updateConnectionStatus('disconnected', 'Disconnected');
                this.attemptReconnect();
            };
        } catch (error) {
            console.error('Failed to create WebSocket:', error);
            this.attemptReconnect();
        }
    }

    handleMessage(data) {
        try {
            const message = JSON.parse(data);

            switch (message.type) {
                case 'connection':
                    console.log('Connection message:', message.message);
                    break;

                case 'log':
                    this.displayLog(message.data);
                    break;

                case 'stats':
                    this.updateStats(message.data);
                    break;

                case 'pong':
                    // Keepalive response
                    break;

                default:
                    console.log('Unknown message type:', message.type);
            }
        } catch (error) {
            console.error('Error parsing message:', error);
        }
    }

    displayLog(logData) {
        const logContainer = document.getElementById('logContainer');

        // Remove "no logs" message if present
        const noLogs = logContainer.querySelector('.no-logs');
        if (noLogs) {
            noLogs.remove();
        }

        // Create log entry element
        const logEntry = document.createElement('div');
        logEntry.className = `log-entry level-${logData.level.toUpperCase()}`;

        // Add anomaly class if detected
        if (logData.analysis && logData.analysis.is_anomaly) {
            logEntry.classList.add('anomaly');
        }

        // Format timestamp
        const timestamp = logData.timestamp ?
            new Date(logData.timestamp).toLocaleTimeString('en-US', {
                hour12: false,
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
                fractionalSecondDigits: 3
            }) :
            new Date().toLocaleTimeString('en-US', {
                hour12: false,
                hour: '2-digit',
                minute: '2-digit',
                second: '2-digit',
                fractionalSecondDigits: 3
            });

        // Build log entry HTML
        let html = `
            <div class="log-meta">
                <span class="log-timestamp">${timestamp}</span>
                <span class="log-level ${logData.level.toUpperCase()}">${logData.level.toUpperCase()}</span>
        `;

        if (logData.source) {
            html += `<span class="log-source">[${logData.source}]</span>`;
        }

        if (logData.analysis && logData.analysis.is_anomaly) {
            html += `<span style="color: #f59e0b; font-weight: 600;">⚠️ ANOMALY</span>`;
        }

        html += `</div>`;
        html += `<div class="log-message">${this.escapeHtml(logData.message)}</div>`;

        // Add insights if available
        if (logData.analysis && logData.analysis.insights && logData.analysis.insights.length > 0) {
            html += `<div class="log-insights">`;
            logData.analysis.insights.forEach(insight => {
                html += `<span class="insight-badge">${this.escapeHtml(insight)}</span>`;
            });
            html += `</div>`;
        }

        logEntry.innerHTML = html;
        logContainer.appendChild(logEntry);

        // Auto-scroll if enabled
        if (this.autoScroll) {
            logContainer.scrollTop = logContainer.scrollHeight;
        }

        // Update statistics
        this.stats.totalLogs++;
        if (logData.analysis && logData.analysis.is_anomaly) {
            this.stats.anomalyCount++;
        }

        this.updateStatsDisplay();

        // Limit log entries in DOM to prevent memory issues (keep last 500)
        const entries = logContainer.querySelectorAll('.log-entry');
        if (entries.length > 500) {
            entries[0].remove();
        }
    }

    updateStats(stats) {
        this.stats = {
            totalLogs: stats.total_logs || 0,
            anomalyCount: stats.anomaly_count || 0,
            errorRate: stats.error_rate || 0,
            avgResponseTime: stats.avg_response_time || 0
        };
        this.updateStatsDisplay();
    }

    updateStatsDisplay() {
        document.getElementById('totalLogs').textContent = this.stats.totalLogs.toLocaleString();
        document.getElementById('anomalyCount').textContent = this.stats.anomalyCount.toLocaleString();
        document.getElementById('errorRate').textContent = `${(this.stats.errorRate * 100).toFixed(1)}%`;
        document.getElementById('avgResponseTime').textContent = `${Math.round(this.stats.avgResponseTime)}ms`;
    }

    updateConnectionStatus(status, text) {
        const statusElement = document.getElementById('connectionStatus');
        statusElement.className = `connection-status ${status}`;
        statusElement.querySelector('.status-text').textContent = text;
    }

    attemptReconnect() {
        if (this.reconnectAttempts >= this.maxReconnectAttempts) {
            this.updateConnectionStatus('disconnected', 'Connection failed');
            console.error('Max reconnection attempts reached');
            return;
        }

        this.reconnectAttempts++;
        const delay = this.reconnectDelay * Math.pow(1.5, this.reconnectAttempts - 1);

        this.updateConnectionStatus('disconnected', `Reconnecting in ${Math.ceil(delay / 1000)}s...`);

        setTimeout(() => {
            console.log(`Reconnection attempt ${this.reconnectAttempts}/${this.maxReconnectAttempts}`);
            this.connect();
        }, delay);
    }

    clearLogs() {
        const logContainer = document.getElementById('logContainer');
        logContainer.innerHTML = `
            <div class="no-logs">
                <div class="no-logs-icon">📡</div>
                <div class="no-logs-text">Waiting for logs...</div>
                <div class="no-logs-subtext">Connect your server to start streaming</div>
            </div>
        `;

        // Reset stats
        this.stats = {
            totalLogs: 0,
            anomalyCount: 0,
            errorRate: 0,
            avgResponseTime: 0
        };
        this.updateStatsDisplay();
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Send keepalive ping every 30 seconds
    startKeepAlive() {
        setInterval(() => {
            if (this.ws && this.ws.readyState === WebSocket.OPEN) {
                this.ws.send(JSON.stringify({ type: 'ping' }));
            }
        }, 30000);
    }
}

// Initialize the log monitor when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    const monitor = new LogMonitor();
    monitor.startKeepAlive();
});
