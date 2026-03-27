# backend/app/services/email_service.py
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

def send_email_report(report_content: str, session_name: str):
    """发送邮件报告"""
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.qq.com')
    smtp_port = int(os.getenv('SMTP_PORT', '465'))
    sender_email = os.getenv('SENDER_EMAIL')
    sender_password = os.getenv('SENDER_PASSWORD')
    receiver_email = os.getenv('RECEIVER_EMAIL')
    
    if not all([sender_email, sender_password, receiver_email]):
        print("⚠️ 邮件配置不完整，跳过发送")
        return False
    
    msg = MIMEMultipart('alternative')
    msg['From'] = sender_email
    msg['To'] = receiver_email
    msg['Subject'] = f"【财经摘要】{session_name}时段 - {datetime.now().strftime('%m-%d %H:%M')}"
    
    # 纯文本版本
    text_part = MIMEText(report_content, 'plain', 'utf-8')
    msg.attach(text_part)
    
    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        print(f"✅ 邮件发送成功: {receiver_email}")
        return True
    except Exception as e:
        print(f"❌ 邮件发送失败: {e}")
        return False
