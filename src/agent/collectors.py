# src/agent/collectors.py
import os
from slack_sdk import WebClient
from googleapiclient.discovery import build
from google.oauth2.service_account import Credentials
from datetime import datetime, timedelta
from dotenv import load_dotenv
import requests
from datetime import datetime, timezone, timedelta
# Load environment variables from .env
load_dotenv()


def resolve_usernames(slack_token, messages):
    """Replace Slack user IDs with real names and add readable timestamps."""
    user_cache = {}
    processed = []

    for msg in messages:
        user_id = msg.get("user")
        ts = msg.get("ts")

        # Convert Slack timestamp to datetime
        if ts:
            ts_float = float(ts.split('.')[0])
            dt_utc = datetime.fromtimestamp(ts_float, tz=timezone.utc)
            # Convert to IST (UTC+5:30)
            dt_ist = dt_utc + timedelta(hours=5, minutes=30)
            time_str = dt_ist.strftime("%Y-%m-%d %H:%M IST")
        else:
            time_str = "Unknown time"

        # Get username
        if user_id:
            if user_id not in user_cache:
                resp = requests.get(
                    "https://slack.com/api/users.info",
                    headers={"Authorization": f"Bearer {slack_token}"},
                    params={"user": user_id},
                )
                data = resp.json()
                name = data.get("user", {}).get("real_name") or data.get("user", {}).get("name") or user_id
                user_cache[user_id] = name
            else:
                name = user_cache[user_id]
        else:
            name = "Unknown"

        # Clean message text (strip Slack formatting)
        text = msg.get("text", "")
        text = (
            text.replace("*", "")
                .replace(">", "")
                .replace("&gt;", "")
                .replace("&amp;", "&")
                .replace("�", "")
                .replace("\n", " ")
                .strip()
        )

        processed.append(f"[{name} | {time_str}] {text}")

    return processed

class Collector:
    def __init__(self):
        # Slack client
        slack_token = os.getenv("SLACK_BOT_TOKEN")
        if not slack_token:
            raise ValueError("Missing SLACK_BOT_TOKEN in .env file")
        self.slack_client = WebClient(token=slack_token)

        # Google credentials
        creds_file = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
        if not creds_file or not os.path.exists(creds_file):
            raise FileNotFoundError(f"Google service account file not found: {creds_file}")

        scopes = [
            "https://www.googleapis.com/auth/documents.readonly",
            "https://www.googleapis.com/auth/drive.readonly",
            "https://www.googleapis.com/auth/gmail.send"
        ]

        creds = Credentials.from_service_account_file(creds_file, scopes=scopes)
        self.gdoc_service = build("docs", "v1", credentials=creds)

    def collect_slack_messages(self, channel_id, hours=24):
        """Collect messages from Slack in the last `hours` hours"""
        oldest = (datetime.now() - timedelta(hours=hours)).timestamp()
        result = self.slack_client.conversations_history(channel=channel_id, oldest=oldest)
        messages = result.get("messages", [])
        messages = resolve_usernames(os.getenv("SLACK_BOT_TOKEN"), messages)
        
        #print(f"Collected  messages from Slack channel {channel_id}\n",messages,"......................\n\n")
        # return [msg["text"] for msg in messages if "text" in msg]
        return messages

    def collect_gdoc_text(self, document_id):
        """Fetch text from a Google Doc by ID"""
        doc = self.gdoc_service.documents().get(documentId=document_id).execute()
        text = ""
        for content in doc.get("body", {}).get("content", []):
            paragraph = content.get("paragraph")
            if paragraph:
                for elem in paragraph.get("elements", []):
                    if "textRun" in elem:
                        text += elem["textRun"].get("content", "")
        return text.strip()

    def collect(self, slack_channel, gdoc_id):
        """Collect data from both Slack and Google Docs"""
        slack_msgs = self.collect_slack_messages(slack_channel)
        gdoc_text = self.collect_gdoc_text(gdoc_id)
        return {
            "slack": slack_msgs,
            "gdoc": gdoc_text
        }
