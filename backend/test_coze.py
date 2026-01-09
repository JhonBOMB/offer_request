"""
Coze Workflow Connection Test
"""
import requests
import json
import sys

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

# Coze Config
API_TOKEN = 'pat_P0h5oWaFzmwf4rgsV4puSkzKxyfQHKdrW5CvleyxjJogWW8MkXXbGDQ11bNmlMEy'
BASE_URL = 'https://api.coze.cn/v1/workflow/run'

WORKFLOWS = [
    ('JOBS', '7592274110476501027', {}),
    ('SKILLS', '7592276966931660809', {'job': 'Java'}),
    ('INTERVIEW', '7592279638409691178', {'job': 'Java', 'skill': 'Spring'}),
    ('RESUME', '7592280930166456354', {'name': 'Test', 'phone': '13800138000'}),
]

headers = {
    'Authorization': f'Bearer {API_TOKEN}',
    'Content-Type': 'application/json'
}

print("=" * 50)
print("Coze Workflow Connection Test")
print("=" * 50)

results = []

for name, workflow_id, params in WORKFLOWS:
    print(f"\nTesting {name}...")
    print(f"  ID: {workflow_id[:20]}...")
    
    try:
        response = requests.post(
            BASE_URL, 
            headers=headers, 
            json={'workflow_id': workflow_id, 'parameters': params},
            timeout=30
        )
        
        print(f"  HTTP: {response.status_code}")
        
        data = response.json()
        code = data.get('code')
        
        if code == 0:
            print(f"  Result: SUCCESS")
            results.append((name, True))
        else:
            msg = data.get('msg', 'Unknown error')
            print(f"  Result: FAILED - {msg}")
            results.append((name, False))
            
    except Exception as e:
        print(f"  Result: ERROR - {str(e)[:50]}")
        results.append((name, False))

print("\n" + "=" * 50)
print("Summary")
print("=" * 50)

for name, success in results:
    status = "OK" if success else "FAIL"
    print(f"  {name}: {status}")

success_count = sum(1 for _, s in results if s)
print(f"\nTotal: {success_count}/{len(results)} workflows available")

if success_count < len(results):
    print("\nNote: Backend will use mock data for failed workflows.")
