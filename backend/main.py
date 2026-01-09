from fastapi import FastAPI, HTTPException, Body, Request
from fastapi.middleware.cors import CORSMiddleware
from config import (
    WORKFLOW_ID_JOBS, 
    WORKFLOW_ID_SKILLS, 
    WORKFLOW_ID_INTERVIEW, 
    WORKFLOW_ID_RESUME
)
from coze_client import CozeClient
import uvicorn
import os
import uuid
from datetime import datetime
from docx import Document
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Offer助手 API")

# 启用 CORS 以支持小程序开发
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 确保静态目录存在
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
RESUME_DIR = os.path.join(STATIC_DIR, "resumes")
os.makedirs(RESUME_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

from simple_cache import SimpleCache
client = CozeClient()
cache = SimpleCache()

@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    return {
        "status": "ok",
        "timestamp": datetime.now().isoformat(),
        "service": "Offer助手 API"
    }

@app.get("/api/jobs")
async def get_jobs():
    """获取岗位列表"""
    # 尝试读取缓存
    cached = cache.get("jobs", {})
    if cached:
        print("Using Cached Jobs Data")
        return {"code": 0, "data": cached}

    # 模拟数据作为兜底，实际应调用 client.run_workflow(WORKFLOW_ID_JOBS, {})
    result = client.run_workflow(WORKFLOW_ID_JOBS, {})
    
    if result:
        # 写入缓存，设置 10 分钟过期
        cache.set("jobs", {}, result, ttl=600)
        return {"code": 0, "data": result}
    # 如果工作流未配置，返回一个符合格式的示例以供前端联调（提示用户）
    return {"code": 0, "data": ["Java开发工程师", "前端开发工程师", "产品经理"], "msg": "Running in mock mode (Workflow not ready)"}

@app.get("/api/skills")
async def get_skills(job: str):
    """根据岗位获取技能列表"""
    # 尝试读取缓存
    cached = cache.get("skills", {"job": job})
    if cached:
        print(f"Using Cached Skills for {job}")
        return {"code": 0, "data": cached}

    result = client.run_workflow(WORKFLOW_ID_SKILLS, {"job": job})
    if result:
        cache.set("skills", {"job": job}, result, ttl=3600) # 技能树缓存1小时
        return {"code": 0, "data": result}
    return {"code": 0, "data": ["Vue.js", "React", "TypeScript"], "msg": "Running in mock mode"}

@app.get("/api/interview")
async def get_interview(job: str, skill: str = ""):
    """获取面试题目"""
    result = client.run_workflow(WORKFLOW_ID_INTERVIEW, {"job": job, "skill": skill})
    if result:
        return {"code": 0, "data": result}
    # 示例结构
    mock_questions = [
        {"id": 1, "title": "请介绍一下 Vue 的响应式原理", "answer": "通过 Object.defineProperty 或 Proxy 实现数据劫持..."},
        {"id": 2, "title": "什么是虚拟 DOM？", "answer": "虚拟 DOM 是对真实 DOM 的一层抽象..."}
    ]
    return {"code": 0, "data": mock_questions, "msg": "Running in mock mode"}

@app.post("/api/resume")
async def generate_resume(request: Request, data: dict = Body(...)):
    """生成简历并返回下载链接"""
    # 1. 尝试调用 Coze 获取简历内容 (Markdown)
    result = client.run_workflow(WORKFLOW_ID_RESUME, data)
    
    content = ""
    is_mock = False
    if result and isinstance(result, dict) and "content" in result:
        content = result["content"]
    elif result and isinstance(result, str):
        content = result
    else:
        # 兜底：如果 Coze 失败，使用基础模板
        is_mock = True
        content = f"""# {data.get('name', '个人简历')}

**联系方式**
- 电话：{data.get('phone', '')}
- 邮箱：{data.get('email', '')}

## 教育背景
{data.get('education', '暂无')}

## 获得奖项
{data.get('awards', '暂无')}

## 项目经历
{data.get('projects', '暂无')}

## 核心技能
{data.get('skills', '暂无')}
"""

    # 2. 本地转换为 Word
    file_name = f"resume_{uuid.uuid4().hex[:8]}.docx"
    file_path = os.path.join(RESUME_DIR, file_name)
    
    doc = Document()
    # 简单的 Markdown 渲染到 Word (处理标题和换行)
    for line in content.split('\n'):
        if line.startswith('# '):
            doc.add_heading(line[2:], level=0)
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=1)
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=2)
        elif line.startswith('**') and line.endswith('**'):
            p = doc.add_paragraph()
            p.add_run(line.strip('*')).bold = True
        elif line.startswith('- '):
            doc.add_paragraph(line[2:], style='List Bullet')
        elif line.strip():
            doc.add_paragraph(line)
    
    doc.save(file_path)
    
    # 动态获取host生成下载链接
    host = request.headers.get('host', '127.0.0.1:8000')
    scheme = 'https' if request.headers.get('x-forwarded-proto') == 'https' else 'http'
    download_url = f"{scheme}://{host}/static/resumes/{file_name}"
    
    response = {"code": 0, "url": download_url}
    if is_mock:
        response["msg"] = "使用模板生成 (Coze工作流未配置)"
    return response

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
