"""Integration tests for file upload flow."""
import pytest


@pytest.mark.asyncio
async def test_file_upload_end_to_end(client, auth_token, sample_csv_content):
    """Test complete file upload flow."""
    # Upload file
    response = client.post(
        "/v1/files/upload",
        files={"file": ("test.csv", sample_csv_content, "text/csv")},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["filename"] == "test.csv"
    assert "size" in data
    assert "upload_time" in data
    
    file_id = data["id"]
    
    # Get file summary
    response = client.get(
        f"/v1/files/{file_id}/summary",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 200
    summary = response.json()
    assert summary["file_id"] == file_id
    assert summary["total_transactions"] == 3
    assert summary["total_amount"] == 495.49
    assert summary["currency"] == "USD"
    assert "date_range" in summary
    assert "by_category" in summary
    
    # Get transactions
    response = client.get(
        f"/v1/files/{file_id}/transactions",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 200
    transactions_data = response.json()
    assert "transactions" in transactions_data
    assert len(transactions_data["transactions"]) == 3
    assert transactions_data["page"] == 1
    assert transactions_data["page_size"] == 20
    
    # Test filtering by category
    response = client.get(
        f"/v1/files/{file_id}/transactions",
        params={"category": "electronics"},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 200
    filtered_data = response.json()
    assert all(txn["category"] == "electronics" for txn in filtered_data["transactions"])
    
    # List all files
    response = client.get(
        "/v1/files",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 200
    files_data = response.json()
    assert "files" in files_data
    assert len(files_data["files"]) >= 1


@pytest.mark.asyncio
async def test_file_upload_without_auth(client, sample_csv_content):
    """Test file upload without authentication."""
    response = client.post(
        "/v1/files/upload",
        files={"file": ("test.csv", sample_csv_content, "text/csv")},
    )
    
    assert response.status_code == 401  # Unauthorized


@pytest.mark.asyncio
async def test_file_upload_invalid_format(client, auth_token):
    """Test file upload with invalid file format."""
    response = client.post(
        "/v1/files/upload",
        files={"file": ("test.txt", "some content", "text/plain")},
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_get_file_summary_not_found(client, auth_token):
    """Test getting summary for non-existent file."""
    from uuid import uuid4
    
    file_id = uuid4()
    response = client.get(
        f"/v1/files/{file_id}/summary",
        headers={"Authorization": f"Bearer {auth_token}"},
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_authentication_token(client):
    """Test authentication token generation."""
    response = client.post(
        "/auth/token",
        json={"username": "admin", "password": "admin"},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_authentication_invalid_credentials(client):
    """Test authentication with invalid credentials."""
    response = client.post(
        "/auth/token",
        json={"username": "wrong", "password": "wrong"},
    )
    
    assert response.status_code == 401

