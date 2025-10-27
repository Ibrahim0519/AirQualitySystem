from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)

def count(endpoint):
    resp = client.get(endpoint)
    resp.raise_for_status()
    data = resp.json()
    return len(data)

if __name__ == '__main__':
    print('Total AQI records:', count('/api/aqi_history'))
    print('Kuala_Lumpur AQI records:', count('/api/aqi_history?region=Kuala_Lumpur'))
    print('Total pollutant summary records:', count('/api/pollutant_summary'))
    print('Kuala_Lumpur pollutant records:', count('/api/pollutant_summary?region=Kuala_Lumpur'))
