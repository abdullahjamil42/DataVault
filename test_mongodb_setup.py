# Test MongoDB-Only Setup
# This script tests the curation endpoints with the new MongoDB-only architecture

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    print("✅ Health check passed!\n")

def test_create_curation_job():
    """Test creating a curation job"""
    print("Testing curation job creation...")
    
    job_data = {
        "source_type": "kaggle",
        "source_path": "test/dataset",
        "user_id": "test_user_123",
        "source_config": {
            "format": "csv"
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/curate/ingest",
        json=job_data
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 201
    job_id = response.json()["job_id"]
    print(f"✅ Curation job created with ID: {job_id}\n")
    
    return job_id

def test_get_job_status(job_id):
    """Test getting job status"""
    print(f"Testing job status retrieval for {job_id}...")
    
    # Wait a bit for background task to start
    time.sleep(2)
    
    response = requests.get(f"{BASE_URL}/api/v1/curate/jobs/{job_id}")
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    
    assert response.status_code == 200
    print("✅ Job status retrieved successfully!\n")

def main():
    """Run all tests"""
    print("=" * 60)
    print("MongoDB-Only Setup Test Suite")
    print("=" * 60 + "\n")
    
    try:
        # Test 1: Health check
        test_health()
        
        # Test 2: Create curation job
        job_id = test_create_curation_job()
        
        # Test 3: Get job status
        test_get_job_status(job_id)
        
        print("=" * 60)
        print("✅ All tests passed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
