# src/routers/ai.py (完整版)
from fastapi import APIRouter, HTTPException
from src.services.ai_service import call_qwen
from src.schemas import NLPTaskRequest, TagSuggestionRequest, TaskSummaryRequest, TaskBreakdownRequest

import json

router = APIRouter(prefix="/api/ai", tags=["ai"])

@router.post("/generate-task")
async def generate_task_from_nlp(request: NLPTaskRequest):
    """从自然语言生成任务"""
    prompt = f"""
    你是一个任务解析专家。请分析以下自然语言描述，将其转化为一个结构化的任务JSON对象。
    任务必须包含以下字段：title, description, priority (high, medium, low)。
    如果描述中缺少某个字段，请根据上下文合理推断或设置为默认值。

    描述："{request.text}"

    请只返回JSON格式的数据，不要包含其他任何解释。
    示例返回格式：
    {{
      "title": "买牛奶",
      "description": "去超市购买牛奶",
      "priority": "medium"
    }}
    """
    try:
        response_text = call_qwen(prompt)
        response_text = response_text.strip().strip('```json').strip('```').strip()
        task_data = json.loads(response_text)
        return task_data
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse AI response as JSON")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/suggest-tags")
async def suggest_tags(request: TagSuggestionRequest):
    """为任务推荐标签"""
    prompt = f"""
    你是一个任务分类专家。请根据以下任务的标题和描述，生成3-5个最相关的标签。
    标签应简洁、概括性强，用于对任务进行分类。

    任务标题: {request.title}
    任务描述: {request.description or '无'}

    请只返回一个包含标签字符串的JSON数组，不要包含其他任何解释。
    示例返回格式：
    ["工作", "项目A", "紧急"]
    """
    try:
        response_text = call_qwen(prompt)
        response_text = response_text.strip().strip('```json').strip('```').strip()
        tags = json.loads(response_text)
        if isinstance(tags, list):
            return {"tags": tags}
        else:
            raise HTTPException(status_code=500, detail="AI response was not a list")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Failed to parse AI response as JSON")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/summarize-tasks")
async def summarize_tasks(request: TaskSummaryRequest):
    """对给定的任务列表生成简要总结"""
    if not request.tasks:
        raise HTTPException(status_code=400, detail="任务列表不能为空")
    
    # 构建任务文本描述
    tasks_text = "\n".join([
        f"- {t.get('title', '无标题')} (优先级: {t.get('priority', 'medium')}, 状态: {t.get('status', 'pending')})"
        for t in request.tasks
    ])
    
    prompt = f"""
你是一个任务管理助手。请根据以下任务列表，用一段连贯的话（不超过150字）总结这些任务的整体重点和需要注意的事项。

任务列表：
{tasks_text}

请直接返回总结内容，不要加任何额外说明或前缀。
"""
    try:
        summary = call_qwen(prompt)
        return {"summary": summary.strip()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/breakdown-task")
async def breakdown_task(request: TaskBreakdownRequest):
    """将复杂任务拆解为可执行的子任务步骤"""
    prompt = f"""
你是一个任务规划专家。请将以下任务拆解为3-5个具体、可执行的子任务步骤。
每个子任务应简洁明了，用动词开头。

任务标题：{request.title}
任务描述：{request.description or '无'}

请返回一个JSON数组，每个元素是一个子任务字符串。不要加任何额外说明。
示例格式：["第一步：整理需求文档", "第二步：设计数据库表结构", "第三步：编写API接口"]

请严格按照JSON数组格式返回。
"""
    try:
        response_text = call_qwen(prompt)
        # 清洗可能的markdown标记
        response_text = response_text.strip().strip('```json').strip('```').strip()
        subtasks = json.loads(response_text)
        if isinstance(subtasks, list):
            return {"subtasks": subtasks}
        else:
            raise HTTPException(status_code=500, detail="AI返回的不是数组格式")
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="AI返回的JSON解析失败")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))