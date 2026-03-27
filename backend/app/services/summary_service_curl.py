"""新闻摘要服务 - 使用 subprocess 调用 curl"""
from typing import List, Dict
from datetime import datetime
import os
import subprocess
import json
from dotenv import load_dotenv

load_dotenv()

class SummaryService:
    def __init__(self):
        self.api_key = os.getenv('DASHSCOPE_API_KEY')
        self.base_url = os.getenv('DASHSCOPE_BASE_URL')
        self.model = "qwen-plus"
        print(f"✅ SummaryService 初始化成功 (使用 curl 调用)")
    
    def generate_summary(self, news_list: List[Dict], session_name: str) -> str:
        """生成新闻摘要报告"""
        
        if not news_list:
            return f"# {session_name}财经新闻摘要\n\n暂无新新闻。"
        
        # 准备新闻标题列表
        news_titles = []
        for i, news in enumerate(news_list[:30], 1):
            title = news.get('title', '无标题')
            source = news.get('source', '未知')
            news_titles.append(f"{i}. [{source}] {title}")
        
        news_text = "\n".join(news_titles)
        
        # 构建 Prompt
        current_date = datetime.now().strftime('%Y年%m月%d日')
        current_time = datetime.now().strftime('%H:%M')
        
        prompt = f"""请为以下财经新闻生成一份{session_name}时段的摘要报告。

新闻列表（共{len(news_list)}条）：
{news_text}

请按以下 Markdown 格式输出报告：

# {session_name}财经新闻摘要 ({current_date} {current_time})

## 📊 市场概览
- 新闻总数: {len(news_list)}
- 主要涉及板块: [根据新闻分析]
- 市场情绪: [积极/中性/消极]

## 🔥 重要新闻 Top 5
（选择最重要的5条新闻，简要说明影响）

## 💡 投资要点
（总结2-3个关键投资启示）

请确保内容简洁、重点突出，直接输出 Markdown 格式。"""
        
        try:
            # 构建 API 请求
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.3,
                "max_tokens": 2000
            }
            
            # 使用 curl 命令
            curl_cmd = [
                "curl", "-s", "-X", "POST", url,
                "-H", f"Authorization: Bearer {self.api_key}",
                "-H", "Content-Type: application/json",
                "-d", json.dumps(payload)
            ]
            
            result = subprocess.run(curl_cmd, capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0 and result.stdout:
                data = json.loads(result.stdout)
                if 'choices' in data and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content']
                    print(f"✅ LLM 调用成功，生成了 {len(content)} 字符的摘要")
                    return content
                else:
                    print(f"⚠️ API 返回格式异常: {data}")
                    return self._simple_summary(news_list, session_name)
            else:
                print(f"⚠️ curl 调用失败: {result.stderr}")
                return self._simple_summary(news_list, session_name)
                
        except Exception as e:
            print(f"⚠️ LLM调用失败: {e}")
            return self._simple_summary(news_list, session_name)
    
    def _simple_summary(self, news_list: List[Dict], session_name: str) -> str:
        """降级方案：简单摘要"""
        lines = [
            f"# {session_name}财经新闻摘要",
            f"日期：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "",
            f"## 新闻列表（共{len(news_list)}条）",
            ""
        ]
        for i, news in enumerate(news_list[:20], 1):
            title = news.get('title', '无标题')
            source = news.get('source', '未知')
            lines.append(f"{i}. **{title}**")
            lines.append(f"   来源：{source}")
            lines.append("")
        
        return "\n".join(lines)
