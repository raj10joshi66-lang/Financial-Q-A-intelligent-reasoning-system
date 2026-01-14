import importlib.util
import os
import sys
from fastapi.testclient import TestClient

# Dynamically load the backend main module
server_path = os.path.join(os.path.dirname(__file__), '..', 'src', 'main.py')
spec = importlib.util.spec_from_file_location('backend_main', os.path.abspath(server_path))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
app = getattr(module, 'app')

client = TestClient(app)

def test_status():
    res = client.get('/')
    assert res.status_code == 200
    data = res.json()
    assert data.get('status') == 'Sentinel Offline Bridge Running'


def test_sync_knowledge_exists():
    res = client.get('/sync/knowledge_pack_v1.json')
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, list) and len(data) >= 1

