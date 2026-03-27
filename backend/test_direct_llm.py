#!/usr/bin/env python
"""测试直接 LLM 调用"""
import os
from openai import OpenAI
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

print("=" * 50)
print("测试直接调用 OpenAI 客户端")
print("=" * 50)

api_key = os.getenv('DASHSCOPE_API_KEY')
base_url = os.getenv('DASHSCOPE_BASE_URL')

print(f"API Key: {api_key[:15] if api_key else 'None'}...")
print(f"Base URL: {base_url}")

if not api_key:
    print("❌ API Key 未配置")
    exit(1)

try:
    client = OpenAI(
        api_key=api_key,
        base_url=base_url
    )
    
    print("\n正在调用 LLM...")
    response = client.chat.completions.create(
        model="qwen-plus",
        messages=[{"role": "user", "content": "说一句话：测试"}],
        max_tokens=20
    )
    print(f"✅ 调用成功!")
    print(f"响应: {response.choices[0].message.content}")
    
except Exception as e:
    print(f"❌ 调用失败: {e}")
    import traceback
    traceback.print_exc()
