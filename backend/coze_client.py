import requests
import json
from config import COZE_API_TOKEN

class CozeClient:
    """封装 Coze API 调用逻辑"""
    
    def __init__(self, api_token=COZE_API_TOKEN):
        self.api_token = api_token
        self.base_url = "https://api.coze.cn/v1/workflow/run"
        self.headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json"
        }

    def _safe_json_load(self, data):
        """递归解析 JSON 字符串"""
        if isinstance(data, str):
            try:
                parsed = json.loads(data)
                return self._safe_json_load(parsed)
            except (json.JSONDecodeError, TypeError):
                return data
        elif isinstance(data, dict):
            return {k: self._safe_json_load(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._safe_json_load(i) for i in data]
        else:
            return data

    def run_workflow(self, workflow_id, parameters):
        """运行指定的工作流"""
        payload = {
            "workflow_id": workflow_id,
            "parameters": parameters
        }
        
        print(f"Workflow Run [ID: {workflow_id}]")
        # print(f"Params: {json.dumps(parameters, ensure_ascii=False)}")
        
        try:
            response = requests.post(
                self.base_url, 
                headers=self.headers, 
                json=payload,
                timeout=60
            )
            response.raise_for_status()
            data = response.json()
            
            # Coze 工作流响应结构通常在 data['data'] 中
            if data.get("code") == 0:
                # 初始解析：data['data'] 通常是字符串
                raw_data = data.get("data", "")
                
                # 深度递归解析
                parsed_data = self._safe_json_load(raw_data)
                
                # Coze工作流通常把结果放在 'output' 字段中
                # 如果解析出来是 {'output': '...'}，则提取 output
                if isinstance(parsed_data, dict) and 'output' in parsed_data:
                    final_output = parsed_data['output']
                    # 如果 output 还是个字符串/结构，已经在 _safe_json_load 中被处理过吗？
                    # _safe_json_load 会对 dict 的 value 递归处理，所以 output 应该是最终值
                    return final_output
                
                return parsed_data
            else:
                print(f"Coze API Error: Code {data.get('code')} - {data.get('msg')}")
                return None
                
        except Exception as e:
            print(f"Workflow {workflow_id} exception: {e}")
            message = str(e)
            # 如果是4000错误，打印响应体以便调试
            if isinstance(e, requests.exceptions.HTTPError):
                print(f"Response: {response.text}")
            return None
