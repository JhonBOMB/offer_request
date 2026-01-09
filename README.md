# Offer助手

## 项目结构
- `/backend`: Python FastAPI 后端服务
- `/frontend`: 微信小程序前端项目
- `1.md`: 原始需求文档转换版

## 技术实现
1. **工作流层**：预留了 4 个模块（岗位、技能、面试、简历）的工作流调用接口。
2. **后端层**：
   - 使用 FastAPI 解析 Coze 响应。
   - 实现 POST 请求生成简历 Word 流转。
3. **前端层**：
   - **我的**：实现专业填写、岗位点击下拉选择、全局岗位同步。
   - **首页**：根据选中岗位动态拉取技能（严禁假数据）。
   - **模拟面试**：面试题、答案显隐、上下题导航。
   - **简历模块**：UI 规划、数据 POST、Word 下载/链接复制功能。

## 如何运行
1. **启动后端**：
   ```bash
   cd backend
   pip install -r requirements.txt
   # 编辑 config.py 或创建 .env 填入你的 COZE_API_TOKEN
   python main.py
   ```
2. **预览前端**：
   - 使用微信开发者工具导入 `frontend` 文件夹。
   - 确保“不校验合法域名”（如果是在本地 localhost 运行）。

## 验收说明
- 数据流转：小程序 -> Python (8000端口) -> Coze -> Python -> 小程序。
- UI/UX：采用现代深蓝/极简风格，符合课程设计美感要求。
