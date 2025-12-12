import sys
sys.path.insert(0, 'c:/Fast_Nukes_Universiry/Semester_7/NLP/Project/dataset-assistant')

from src.api.models import CurationJobRequest

# Test 1: Create request without user_id
print("Test 1: Creating request without user_id")
req = CurationJobRequest(source_type='kaggle', source_path='test/dataset')
print(f"  source_type: {req.source_type}")
print(f"  source_path: {req.source_path}")
print(f"  user_id: {req.user_id}")
print(f"  source_config: {req.source_config}")
print(f"  Has user_id attr: {hasattr(req, 'user_id')}")

# Test 2: Create request with user_id
print("\nTest 2: Creating request with user_id")
req2 = CurationJobRequest(source_type='kaggle', source_path='test/dataset', user_id='test123')
print(f"  user_id: {req2.user_id}")

# Test 3: Check model_dump
print("\nTest 3: model_dump()")
print(req.model_dump())

print("\nAll tests passed!")
