"""
Coze Client Integration Test
"""
import sys
import json
from coze_client import CozeClient
from config import (
    WORKFLOW_ID_JOBS, 
    WORKFLOW_ID_SKILLS, 
    WORKFLOW_ID_INTERVIEW, 
    WORKFLOW_ID_RESUME
)

# Force UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

client = CozeClient()

print("=" * 60)
print("Coze Client Integration Test (Recursive Parsing)")
print("=" * 60)

def test(name, wf_id, params):
    print(f"\nTesting {name}...")
    try:
        result = client.run_workflow(wf_id, params)
        if result:
            print(f"  ✓ Success")
            print(f"  Type: {type(result)}")
            preview = str(result)
            if len(preview) > 100:
                preview = preview[:100] + "..."
            print(f"  Data: {preview}")
            return True
        else:
            print(f"  ✗ Failed (Check logs)")
            return False
    except Exception as e:
        print(f"  ✗ Exception: {e}")
        return False

# 1. JOBS
test("JOBS", WORKFLOW_ID_JOBS, {})

# 2. SKILLS 
test("SKILLS", WORKFLOW_ID_SKILLS, {'job': 'Java开发'})

# 3. INTERVIEW
test("INTERVIEW", WORKFLOW_ID_INTERVIEW, {'job': 'Java开发', 'skill': 'Spring'})

# 4. RESUME
# Try parsing simple params and see if it works. 
# If it fails with 4000 again, we know it's a param mismatch issue.
test("RESUME", WORKFLOW_ID_RESUME, {
    'name': 'Test User', 
    'phone': '13812345678',
    'email': 'test@example.com',
    'education': 'Undergraduate',
    'projects': 'Project A',
    'skills': 'Python'
})
