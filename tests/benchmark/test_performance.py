"""Performance benchmark tests."""
import time
from io import BytesIO

import pytest
from fastapi.testclient import TestClient

from src.infrastructure.database import get_db
from src.main import app

# Sample CSV content for testing
SAMPLE_CSV = """transaction_id,date,category,amount,currency
TXN001,2025-01-15,electronics,150.00,USD
TXN002,2025-01-15,groceries,45.50,USD
TXN003,2025-01-16,electronics,299.99,USD
TXN004,2025-01-16,clothing,89.00,USD
TXN005,2025-01-17,groceries,120.75,USD
TXN006,2025-01-17,electronics,549.00,USD
TXN007,2025-01-18,dining,35.00,USD
TXN008,2025-01-18,groceries,67.25,USD
TXN009,2025-01-19,electronics,199.99,USD
TXN010,2025-01-19,clothing,150.00,USD
"""


@pytest.fixture
def client(db_session):
    """Create a test client with test database."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def auth_token(client):
    """Get authentication token."""
    response = client.post(
        "/auth/token",
        json={"username": "admin", "password": "admin"},
    )
    return response.json()["access_token"]


@pytest.fixture
def uploaded_file_id(client, auth_token):
    """Upload a file and return file ID."""
    response = client.post(
        "/v1/files/upload",
        files={"file": ("test.csv", SAMPLE_CSV, "text/csv")},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    assert response.status_code == 200
    return response.json()["id"]


def test_file_upload_performance(benchmark, client, auth_token):
    """Benchmark file upload performance."""
    def upload_file():
        response = client.post(
            "/v1/files/upload",
            files={"file": ("test.csv", SAMPLE_CSV, "text/csv")},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        return response.json()
    
    result = benchmark(upload_file)
    assert "id" in result


def test_get_summary_performance(benchmark, client, auth_token, uploaded_file_id):
    """Benchmark get summary performance."""
    def get_summary():
        response = client.get(
            f"/v1/files/{uploaded_file_id}/summary",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        return response.json()
    
    result = benchmark(get_summary)
    assert "total_transactions" in result


def test_get_transactions_performance(benchmark, client, auth_token, uploaded_file_id):
    """Benchmark get transactions performance."""
    def get_transactions():
        response = client.get(
            f"/v1/files/{uploaded_file_id}/transactions",
            params={"page": 1, "page_size": 20},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        assert response.status_code == 200
        return response.json()
    
    result = benchmark(get_transactions)
    assert "transactions" in result


def test_throughput_file_upload(client, auth_token):
    """Measure throughput for file upload."""
    times = []
    num_requests = 10
    
    for _ in range(num_requests):
        start = time.time()
        response = client.post(
            "/v1/files/upload",
            files={"file": ("test.csv", SAMPLE_CSV, "text/csv")},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        end = time.time()
        assert response.status_code == 200
        times.append(end - start)
    
    avg_time = sum(times) / len(times)
    throughput = 1 / avg_time if avg_time > 0 else 0
    print(f"\nFile Upload Throughput: {throughput:.2f} requests/second")
    print(f"Average Response Time: {avg_time*1000:.2f}ms")


def test_throughput_get_summary(client, auth_token, uploaded_file_id):
    """Measure throughput for get summary."""
    times = []
    num_requests = 50
    
    for _ in range(num_requests):
        start = time.time()
        response = client.get(
            f"/v1/files/{uploaded_file_id}/summary",
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        end = time.time()
        assert response.status_code == 200
        times.append(end - start)
    
    avg_time = sum(times) / len(times)
    throughput = 1 / avg_time if avg_time > 0 else 0
    print(f"\nGet Summary Throughput: {throughput:.2f} requests/second")
    print(f"Average Response Time: {avg_time*1000:.2f}ms")


def test_throughput_get_transactions(client, auth_token, uploaded_file_id):
    """Measure throughput for get transactions."""
    times = []
    num_requests = 30
    
    for _ in range(num_requests):
        start = time.time()
        response = client.get(
            f"/v1/files/{uploaded_file_id}/transactions",
            params={"page": 1, "page_size": 20},
            headers={"Authorization": f"Bearer {auth_token}"},
        )
        end = time.time()
        assert response.status_code == 200
        times.append(end - start)
    
    avg_time = sum(times) / len(times)
    throughput = 1 / avg_time if avg_time > 0 else 0
    print(f"\nGet Transactions Throughput: {throughput:.2f} requests/second")
    print(f"Average Response Time: {avg_time*1000:.2f}ms")

