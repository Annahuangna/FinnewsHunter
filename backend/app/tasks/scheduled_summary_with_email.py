from celery import Celery
from celery.schedules import crontab
from datetime import datetime, timedelta
import os

from app.services.summary_service import SummaryService
from app.services.email_service import send_email_report
from app.models.news import News

app = Celery('scheduled_summary')

app.conf.update(
    broker_url=f"redis://{os.getenv('REDIS_HOST', 'localhost')}:{os.getenv('REDIS_PORT', '6379')}/0",
    result_backend=f"redis://{os.getenv('REDIS_HOST', 'localhost')}:{os.getenv('REDIS_PORT', '6379')}/1",
    timezone='Asia/Shanghai',
    enable_utc=False,
    task_serializer='json',
    task_time_limit=300,
    task_soft_time_limit=240,
)

app.conf.beat_schedule = {
    'morning-summary': {
        'task': 'app.tasks.scheduled_summary.run_summary_task',
        'schedule': crontab(hour=8, minute=0),
        'args': ('早晨', 4),
    },
    'afternoon-summary': {
        'task': 'app.tasks.scheduled_summary.run_summary_task',
        'schedule': crontab(hour=14, minute=0),
        'args': ('午后', 4),
    },
    'evening-summary': {
        'task': 'app.tasks.scheduled_summary.run_summary_task',
        'schedule': crontab(hour=20, minute=0),
        'args': ('晚间', 6),
    },
}

def get_news_sync(hours_back: int):
    """同步获取新闻"""
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from dotenv import load_dotenv
    load_dotenv()
    
    DATABASE_URL = f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
    engine = create_engine(DATABASE_URL)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    cutoff_time = datetime.now() - timedelta(hours=hours_back)
    db = SessionLocal()
    try:
        news_records = db.query(News).filter(
            News.publish_time >= cutoff_time
        ).order_by(News.publish_time.desc()).limit(50).all()
        
        news_list = []
        for record in news_records:
            news_list.append({
                'id': record.id,
                'title': record.title,
                'source': record.source,
                'publish_time': record.publish_time.strftime('%Y-%m-%d %H:%M') if record.publish_time else '',
            })
        return news_list
    finally:
        db.close()

@app.task(bind=True)
def run_summary_task(self, session_name: str, hours_back: int = 4):
    """执行新闻总结任务"""
    try:
        print(f"🚀 开始执行 {session_name} 时段总结任务")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        start_time = datetime.now()
        
        # 获取新闻
        news_list = get_news_sync(hours_back)
        print(f"✅ 获取到 {len(news_list)} 条新闻")
        
        if len(news_list) == 0:
            return {"status": "skipped", "news_count": 0}
        
        # 生成摘要
        print("🤖 调用LLM生成摘要...")
        summary_service = SummaryService()
        report = summary_service.generate_summary(news_list, session_name)
        
        # 保存报告
        report_file = f"/tmp/summary_{session_name}_{datetime.now().strftime('%Y%m%d_%H%M')}.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"📄 报告已保存: {report_file}")
        
        # 发送邮件（已启用）
        print("📧 发送邮件...")
        email_sent = send_email_report(report, session_name)
        
        elapsed = (datetime.now() - start_time).seconds
        print(f"✨ 任务完成，耗时 {elapsed} 秒")
        
        return {
            "status": "success",
            "session": session_name,
            "news_count": len(news_list),
            "elapsed_seconds": elapsed,
            "email_sent": email_sent,
            "report_file": report_file
        }
        
    except Exception as e:
        print(f"❌ 任务失败: {e}")
        import traceback
        traceback.print_exc()
        return {"status": "failed", "error": str(e)}

@app.task
def test_summary():
    """测试任务"""
    return run_summary_task('测试', 24)
