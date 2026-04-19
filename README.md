# 智能任务管理系统 (Intelligent Task Management System)

## 应聘方向
**AI-大模型 (AI/LLM Developer Track)**

## 技术栈
- **语言：** Python 3.11
- **框架：** FastAPI
- **数据库：** SQLite（通过 SQLAlchemy ORM 操作）
- **AI 服务：** 阿里云百炼大模型平台（通义千问 API，qwen-plus 模型）
- **其他工具：** Uvicorn, Pydantic, DashScope SDK

## 项目目录结构
```
intelligent-task-manager/
├── .gitignore
├── README.md
├── requirements.txt
└── src/
    ├── __init__.py
    ├── main.py               # FastAPI 应用入口
    ├── database.py           # 数据库连接与会话管理
    ├── models.py             # SQLAlchemy 任务模型定义
    ├── schemas.py            # Pydantic 请求/响应数据模型
    ├── routers/
    │   ├── __init__.py
    │   ├── tasks.py          # 任务 CRUD 接口
    │   └── ai.py             # AI 功能接口（生成、标签、总结、拆解）
    ├── services/
    │   ├── __init__.py
    │   └── ai_service.py     # 封装通义千问 API 调用
    └── utils/
        └── __init__.py
```

## 已实现功能清单

### 基础要求（所有方向必做）
- **任务增删改查 (CRUD)** – 提供完整的 RESTful API
- **任务字段** – 包含 `id`, `title`, `description`, `status`, `priority`, `created_at`, `updated_at`, `tags`
- **数据持久化** – 使用 SQLite 数据库，通过 SQLAlchemy ORM 进行数据操作
- **代码质量** – 清晰的代码结构、完善的错误处理、输入校验

### AI/大模型方向特色功能（Option D）
- **智能任务生成** – 输入自然语言描述（如：“提醒我明天下午3点买菜”），AI 自动解析并返回包含 `title`, `description`, `priority` 的结构化 JSON
- **智能标签推荐** – 根据任务的标题和描述，调用通义千问 API 推荐 3-5 个相关标签
- **任务总结** – 对给定的任务列表生成一段简短的摘要，突出整体重点和注意事项
- **任务拆解** – 将复杂任务拆解为 3-5 个具体、可执行的子任务步骤

## 安装步骤

### 1. 前置条件
- Python 3.11 或更高版本
- 阿里云百炼平台的 API Key（[获取地址](https://modelstudio.console.alibabacloud.com/)）

### 2. 安装步骤
```bash
# 克隆仓库
git clone <你的仓库地址>
cd intelligent-task-manager

# 创建并激活虚拟环境（Windows 示例）
python -m venv venv
venv\Scripts\activate

# （macOS / Linux 使用 source venv/bin/activate）

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置说明
本项目通过系统环境变量读取 API Key，请按以下方式配置：

- **Windows**：在“系统环境变量”中新建变量 `DASHSCOPE_API_KEY`，值为你的阿里云百炼 API Key。
- **macOS / Linux**：在终端执行 `export DASHSCOPE_API_KEY="你的Key"` 或写入 `~/.bashrc` / `~/.zshrc`。


### 4. 运行应用
```bash
uvicorn src.main:app --reload
```
启动成功后访问：
- **交互式 API 文档 (Swagger UI)**：http://127.0.0.1:8000/docs

## API 文档

### 基础任务 CRUD

| 方法 | 端点 | 功能 |
| :--- | :--- | :--- |
| POST | `/api/tasks/` | 创建新任务 |
| GET | `/api/tasks/` | 获取所有任务（支持 `skip`、`limit` 分页） |
| GET | `/api/tasks/{task_id}` | 获取指定 ID 的任务 |
| PUT | `/api/tasks/{task_id}` | 更新指定 ID 的任务 |
| DELETE | `/api/tasks/{task_id}` | 删除指定 ID 的任务 |

**请求示例（创建任务）：**
```json
{
  "title": "学习 FastAPI",
  "description": "完成第一个接口的编写和测试",
  "status": "pending",
  "priority": "high",
  "tags": ["学习", "编程"]
}
```

**响应示例：**
```json
{
  "id": 1,
  "title": "学习 FastAPI",
  "description": "完成第一个接口的编写和测试",
  "status": "pending",
  "priority": "high",
  "tags": ["学习", "编程"],
  "created_at": "2026-04-19T10:30:00",
  "updated_at": null
}
```

### AI 智能功能

#### ① 智能任务生成
- **端点**：`POST /api/ai/generate-task`
- **请求体**：`{"text": "提醒我明天下午3点去超市买菜"}`
- **响应示例**：
  ```json
  {
    "title": "去超市买菜",
    "description": "明天下午3点去超市购买蔬菜和食品",
    "priority": "medium"
  }
  ```
  https://images/generate-task.png

#### ② 智能标签推荐
- **端点**：`POST /api/ai/suggest-tags`
- **请求体**：`{"title": "撰写季度绩效评估报告", "description": "评估团队进展并制定下季度目标"}`
- **响应示例**：
  ```json
  {
    "tags": ["绩效", "管理", "人力资源", "季度报告"]
  }
  ```
  https://images/suggest-tags.png

#### ③ 任务总结
- **端点**：`POST /api/ai/summarize-tasks`
- **请求体**：传入一个任务列表，每个任务至少包含 `title`, `priority`, `status` 字段
  ```json
  {
    "tasks": [
      {"title": "买菜", "priority": "high", "status": "pending"},
      {"title": "写周报", "priority": "medium", "status": "in_progress"}
    ]
  }
  ```
- **响应示例**：
  ```json
  {
    "summary": "当前的重点任务是高优先级的买菜，需要尽快完成；同时周报撰写正在进行中，需按时提交。"
  }
  ```
  https://images/breakdown-task.png

#### ④ 任务拆解
- **端点**：`POST /api/ai/breakdown-task`
- **请求体**：`{"title": "开发一个博客系统", "description": "实现用户注册登录、文章发布和评论功能"}`
- **响应示例**：
  ```json
  {
    "subtasks": [
      "第一步：设计数据库表结构（用户、文章、评论）",
      "第二步：实现用户注册与登录认证模块",
      "第三步：开发文章发布与展示功能",
      "第四步：添加评论发布与显示功能",
      "第五步：整合前端界面并测试整体流程"
    ]
  }
  ```
  https://images/summarize-tasks.png

## 设计决策
- **FastAPI**：选用 FastAPI 是因为它原生支持异步、自动生成 OpenAPI 文档、内置 Pydantic 数据校验，能极大提升开发效率。
- **SQLite + SQLAlchemy**：SQLite 使项目开箱即用，无需额外安装数据库服务；SQLAlchemy ORM 提供了清晰的数据操作接口，便于后续切换到 PostgreSQL 等生产级数据库。
- **阿里云通义千问 API**：按照题目要求集成大模型能力。采用官方 DashScope SDK，并通过精心设计的 Prompt 确保 AI 返回结构化的 JSON，便于前端或后续逻辑直接使用。
- **分层架构**：将路由（routers）、业务逻辑（services）、数据模型（models/schemas）分离，保证代码的可维护性和可扩展性。

## 挑战与解决方案

| 挑战 | 解决方案 |
| :--- | :--- |
| **API Key 无法被 Python 读取（InvalidApiKey 错误）** | 最初使用 `.env` 文件 + `python-dotenv`，但在 Windows + VS Code 环境下出现加载失败。最终改用**系统环境变量**，由 `os.getenv()` 直接读取，彻底解决问题。 |
| **AI 返回的 JSON 被 Markdown 代码块包裹** | 在路由层增加了字符串清洗逻辑（去除 ` ```json ` 和 ` ``` ` 标记），确保 `json.loads()` 能正确解析。 |
| **任务 `tags` 字段数据库存储与接口返回格式不一致** | 在 SQLAlchemy 模型中增加 `set_tags()` 和 `get_tags()` 方法，返回前将逗号分隔的字符串转为列表，符合 Pydantic 校验要求。 |
| **AI 辅助功能时间紧张** | 优先保证了核心 CRUD 和基础 AI 功能的质量，再快速补全了“任务总结”和“任务拆解”两个最易实现的辅助功能，满足最低要求的同时确保代码整洁。 |

## 未来改进方向
- 实现相似任务检测和语义搜索功能，进一步增强智能性。
- 引入用户认证与授权机制。
- 添加 Redis 缓存层提升高频查询的响应速度。
- 使用 Docker 容器化部署，简化环境配置。
- 编写单元测试（pytest）和集成测试，提高代码健壮性。
- 支持任务截止日期字段，并在智能生成中解析时间信息。

## 花费时间
**约 2.5 小时**（包括环境搭建、基础 CRUD、四项 AI 功能集成、调试 API Key 配置以及文档撰写）。

## 辅助工具使用声明
本项目在开发过程中使用了deepseek作为辅助工具，用于代码片段参考、报错排查及文档润色。

---

**感谢审阅！如有任何疑问，欢迎随时联系。**
```

### 📌 使用前请替换
- 文档中 `git clone <你的仓库地址>` 的 `<你的仓库地址>` 换成你实际的 GitHub 仓库链接（如果没有远程仓库，这一行可以删掉）。

### ✅ 最终检查清单
- [x] 代码已全部测试通过
- [x] `requirements.txt` 已生成
- [x] `.gitignore` 包含 `venv/`、`.env`、`__pycache__/`、`*.pyc`、`tasks.db`
- [x] 提交信息清晰有意义
- [x] README 内容完整

🎉 大功告成！祝你提交顺利！