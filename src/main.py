import os
import yaml
from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
import logging

from src.agent.collectors import Collector
from src.agent.processor import Processor
from src.llm.gpt_client import OpenAIClient
from src.agent.reporter import Reporter

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

CFG_PATH = os.getenv('AI_AGENT_CONFIG', 'config/model_config.yaml')
with open(CFG_PATH, 'r', encoding='utf-8') as f:
    cfg = yaml.safe_load(f)

llm = OpenAIClient(api_key=os.getenv('OPENAI_API_KEY'), model=cfg['llm'].get('model'))
processor = Processor(llm)
collector = Collector(cfg)
reporter = Reporter(service_account_json=os.getenv('GOOGLE_SERVICE_ACCOUNT_JSON'), sender_email=os.getenv('GMAIL_SENDER'))

scheduler = BackgroundScheduler()
scheduler.start()

class ReportRequest(BaseModel):
    project: str
    slack_channel: str
    github_repo: str
    gdoc_name: str
    recipients: list
    cc: list = []
    send_time: str = '18:00'

def job_send_report(req: dict):
    now = datetime.utcnow()
    since = now - timedelta(hours=24)
    slack_msgs = collector.fetch_slack_channel_updates(req['slack_channel'], since_hours=24)
    gh = collector.fetch_github_updates(req['github_repo'], since)
    docs = collector.fetch_gdocs_by_name(req['gdoc_name'])
    raw = processor.aggregate_raw(slack_msgs, gh.get('issues', []), docs)
    summary = processor.summarize_to_sections(raw, req['project'], date_str=now.strftime('%d-%b-%Y'))
    subj = f"Daily Status — {req['project']} — {now.strftime('%d-%b-%Y')}"
    reporter.send_gmail(req['recipients'], subj, summary, cc=req.get('cc'), bcc=None)

@app.post('/schedule_report')
async def schedule_report(body: ReportRequest):
    job_id = f"report_{body.project}"
    hour, minute = map(int, body.send_time.split(':'))
    scheduler.add_job(job_send_report, 'cron', args=[body.dict()], id=job_id, hour=hour, minute=minute, replace_existing=True)
    return {"status": "scheduled", "job_id": job_id}

@app.post('/send_now')
async def send_now(body: ReportRequest):
    job_send_report(body.dict())
    return {"status": "sent"}
