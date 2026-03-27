#!/usr/bin/env python
"""测试 LLM 服务"""
import sys
import os
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
load_dotenv()

from app.services.llm_service import LLMService

def test_llm():
    print("=" * 50)
    print("测试 LLM 服务")
    print("=" * 50)
    
    # 检查 API Key
    api_key = os.getenv('DASHSCOPE_API_KEY')
    if api_key:
        print(f"✅ API Key 已配置: {api_key[:10]}...")
    else:
        print("❌ API Key 未配置")
        return False
    
    # 初始化 LLM 服务
    try:
        llm = LLMService()
        print("✅ LLM 服务初始化成功")
    except Exception as e:
        print(f"❌ LLM 服务初始化失败: {e}")
        return False
    
    # 测试生成
    try:
        print("\n正在调用 LLM...")
        response = llm.generate(
            prompt="请用一句话介绍你自己",
            model="qwen-plus",
            temperature=0.3,
            max_tokens=100
        )
        print(f"✅ LLM 调用成功!")
        print(f"响应: {response}")
        return True
    except Exception as e:
        print(f"❌ LLM 调用失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_llm()
    sys.exit(0 if success else 1)
