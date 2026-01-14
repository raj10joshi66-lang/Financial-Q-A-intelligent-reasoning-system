import importlib.util
import os
import sys
from fastapi.testclient import TestClient

# Dynamically load the server module from file because path contains a space
server_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'server.py')
spec = importlib.util.spec_from_file_location('backend_server', os.path.abspath(server_path))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
app = getattr(module, 'app')

client = TestClient(app)

def test_download_knowledge():
    res = client.get('/research/download_knowledge')
    assert res.status_code == 200
    data = res.json()
    assert 'url' in data

def test_monolith_baseline_mock():
    res = client.post('/research/monolith_baseline', json={'query': 'What is the liquidity ratio?'})
    assert res.status_code == 200
    data = res.json()
    assert 'answer' in data
    assert 'latency_ms' in data
