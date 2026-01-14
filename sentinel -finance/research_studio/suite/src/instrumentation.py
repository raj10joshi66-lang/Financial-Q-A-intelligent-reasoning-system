from prometheus_client import start_http_server, Summary, Counter, Gauge

# 1. Start the Metrics Server on Port 8000
def start_metrics_server():
    try:
        start_http_server(8000)
        print("✅ Prometheus Metrics Server running on port 8000")
    except Exception as e:
        print(f"⚠️ Metrics server already running or error: {e}")

# 2. Define Research Metrics
# Latency: How long does the Multi-Agent Reasoning take?
REQUEST_LATENCY = Summary('sentinel_request_latency_seconds', 'Time spent processing a query')

# Token Efficiency: How many tokens (cost) vs Reasoning Steps
TOKEN_USAGE = Counter('sentinel_tokens_total', 'Total tokens generated')
TRACE_DEPTH = Gauge('sentinel_trace_depth', 'Current depth of the agent reasoning loop')

# Reasoning Success: Did the model finish or fail?
REQUEST_COUNT = Counter('sentinel_requests_total', 'Total queries processed')
