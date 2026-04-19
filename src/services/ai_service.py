# src/services/ai_service.py
import os
import dashscope
from dashscope import Generation

# 直接从系统环境变量读取 API Key
dashscope.api_key = "sk-2ff05b36c82d4026b19d326ce86a1d7e"

# 使用标准的模型名称，如 qwen-plus
MODEL_NAME = "qwen-plus" 

def call_qwen(prompt: str) -> str:
    """调用通义千问API的通用函数"""
    try:
        response = Generation.call(
            model=MODEL_NAME,
            messages=[{"role": "user", "content": prompt}],
            result_format='message'
        )
        if response.status_code == 200:
            return response.output.choices[0].message.content
        else:
            raise Exception(f"API Error: {response.code} - {response.message}")
    except Exception as e:
        print(f"An error occurred: {e}")
        raise e