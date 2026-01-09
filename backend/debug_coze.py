
import requests
import json
import sys
import os

# Ensure we can write unicode to file
out_file = open('debug_output.txt', 'w', encoding='utf-8')

def log(msg):
    print(msg)
    out_file.write(msg + '\n')

API_TOKEN = 'pat_P0h5oWaFzmwf4rgsV4puSkzKxyfQHKdrW5CvleyxjJogWW8MkXXbGDQ11bNmlMEy'
BASE_URL = 'https://api.coze.cn/v1/workflow/run'

WORKFLOWS = {
    'JOBS': ('7592274110476501027', {}),
    'SKILLS': ('7592276966931660809', {'job': 'Java开发'}),
    'INTERVIEW': ('7592279638409691178', {'job': 'Java开发', 'skill': 'Spring'}),
    'RESUME': ('7592280930166456354', {'name': '张三', 'phone': '13800138000', 'email': '', 'education': '本科', 'skills': 'Python', 'awards': '', 'projects': ''})
}

headers = {
    'Authorization': f'Bearer {API_TOKEN}',
    'Content-Type': 'application/json'
}

log("Starting Debug Process for Coze Workflows...\n")

for name, (wf_id, params) in WORKFLOWS.items():
    log(f"--- Testing {name} [ID: {wf_id}] ---")
    try:
        resp = requests.post(BASE_URL, headers=headers, json={
            'workflow_id': wf_id,
            'parameters': params
        }, timeout=45)
        
        log(f"Status Code: {resp.status_code}")
        
        try:
            data = resp.json()
            # Log the raw structure (truncated if too long options)
            formatted_json = json.dumps(data, ensure_ascii=False, indent=2)
            if len(formatted_json) > 2000:
                 formatted_json = formatted_json[:2000] + "... (truncated)"
            log(f"Raw Response Body:\n{formatted_json}")
            
            if data.get('code') != 0:
                log(f"ERROR: Coze Code {data.get('code')} - {data.get('msg')}")
            else:
                inner_data = data.get('data')
                log(f"Inner Data Type: {type(inner_data)}")
                log(f"Inner Data Preview: {str(inner_data)[:500]}")
                
                # Check for parsing issues
                if isinstance(inner_data, str):
                    try:
                        parsed = json.loads(inner_data)
                        log(f"Inner Data is JSON String. Parsed Type: {type(parsed)}")
                    except:
                        log("Inner Data is String but NOT valid JSON.")
        except Exception as e:
            log(f"Failed to parse JSON: {e}")
            log(f"Raw text: {resp.text[:500]}")

    except Exception as e:
        log(f"Request Exception: {e}")
    
    log("\n")

out_file.close()
