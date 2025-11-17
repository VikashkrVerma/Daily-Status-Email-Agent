from typing import List
from datetime import datetime, timezone
import os
import logging
import json
from openai import OpenAI
import httpx

logger = logging.getLogger(__name__)

class OpenAIClient:
    def __init__(self, api_key: str = None, model: str = None):
        http_client = httpx.Client(timeout=20.0)
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"), http_client=http_client)
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def summarize(self, prompt: str, max_tokens: int = 800, temperature: float = 0.3) -> str:
        logger.info(f"\n📤 Sending prompt to OpenAI:\n{prompt}\n{'-'*80}")

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a senior AI project coordinator. You read raw Slack and Google Doc messages "
                        "and generate a detailed JSON summary of the daily status. "
                        "Each category must contain bullet points and should include the task owner (if mentioned) "
                        "and timestamps (if available). "
                        "Return ONLY valid JSON, no markdown or extra commentary."
                    )
                },
                {"role": "user", "content": prompt},
            ],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        summary = response.choices[0].message.content.strip()
        logger.info(f"\n📥 Received raw LLM output:\n{summary}\n{'='*80}")
        return summary

today = datetime.now().date()
class Processor:
    def __init__(self):
        self.llm = OpenAIClient()

    def clean_text(self, text: str) -> str:
        """Remove greetings, irrelevant messages, duplicates, etc."""
        return text.replace("\n", " ").strip()

    def filter_today_slack_messages(self, messages: List[dict]) -> List[str]:
        """Return only Slack messages from today (UTC)."""
        today_msgs = []
        today = datetime.now(timezone.utc).date()
        for msg in messages:
            ts = float(msg.get("ts", 0))
            msg_date = datetime.fromtimestamp(ts, tz=timezone.utc).date()
            if msg_date == today:
                today_msgs.append(msg.get("text", ""))
        return today_msgs

    def filter_today_gdoc(self, gdoc_text: str, gdoc_last_modified: datetime) -> str:
        """Return GDoc content only if last modified today."""
        today = datetime.now().date()
        if gdoc_last_modified.date() == today:
            return gdoc_text
        return ""

    def summarize_updates(self, updates: dict):
        """Combine Slack + GDoc updates and get a structured JSON summary from LLM."""
        slack_msgs = updates.get("slack", [])
        print("Slack Messages: ",slack_msgs)
        gdoc_text = updates.get("gdoc", "")

        # Combine and clean all text
        all_msgs = slack_msgs + ([gdoc_text] if gdoc_text else [])
        cleaned_msgs = [self.clean_text(msg) for msg in all_msgs if msg]
        print("Cleaned Messages: ",cleaned_msgs)
        # Construct unified prompt for LLM
        joined_updates = "\n".join(cleaned_msgs)
        prompt = f"""
You are analyzing daily status updates for a project. Below are all updates collected from Slack and Google Docs. 
Each Slack message follows this format:

[author | timestamp] message content

For example:
[sudo update | 2025-10-24 09:52 IST] • Implemented autonomous task scheduling...
[mkdir new | 2025-10-24 09:51 IST] Deployed orchestration framework on staging...

Some messages may be system-generated (e.g., "<@U09N2QW3LEA has joined the channel") — ignore those.

Each Google Doc update follows this format:

October 24, 2025  
Project: Agentic AI  
Team: Vikash, Jayanth, Neha, Rahul  
Report Type: Daily Status Summary  
<content of the update>

For example:
October 23, 2025  
Project: Agentic AI  
Team: Vikash, Jayanth, Neha, Rahul  
Report Type: Daily Status Summary  
The Agentic AI team has implemented autonomous task scheduling, connected agents to external data sources, and achieved a 15% improvement in task efficiency.

Notes:
- Each section starts with a **date line** (e.g., "October 24, 2025") — this indicates the reporting day.
- Subsequent lines include **project metadata** (Project, Team, Report Type).
- The following paragraphs contain the **actual work updates** (progress, blockers, plans, etc.).
- Ignore any unrelated or placeholder text (e.g., story content, examples, or filler text).
- Summarize only the section(s) whose **date matches the current date ({today})**, or if no such section exists, use the **most recent date section** as fallback.


Your task:
1. Read all updates carefully.
2. Categorize all valid work updates into:
   - Completed
   - In Progress
   - Blockers
   - Next Steps
3. Summarize only the messages that match the **current date ({today})**.
4. Include the **owner (author name)** and **timestamp** from each message in the summary.
5. Write all summaries in **bullet points** for each category.
6. Return ONLY a valid JSON object in the following format (no extra commentary):

{{
  "Completed": [
    "(Owner - Time) Summary point",
    ...
  ],
  "In Progress": [
    "(Owner - Time) Summary point",
    ...
  ],
  "Blockers": [
    "(Owner - Time) Summary point",
    ...
  ],
  "Next Steps": [
    "(Owner - Time) Summary point",
    ...
  ]
}}

Updates:
{joined_updates}
"""

#         prompt = f"""
# You are analyzing daily status updates for a project. Below are all updates from Slack and Google Docs.

# Your task:
# 1. Read all updates carefully.
# 2. categories:
#    - Completed
#    - In Progress
#    - Blockers
#    - Next Steps 
# 3. Summarize only the messages that match the **current date ({today})**.
# 4. Return ONLY a valid JSON object in bullet points alonwith owner and time(if available) in this format:
# {{
#   "Completed": "...",
#   "In Progress": "...",
#   "Blockers": "...",
#   "Next Steps": "..."
# }}

# Updates:
# {joined_updates}
# """

        print(f"\n--- Input to LLM ---\n{prompt}\n{'-'*80}")
        llm_output = self.llm.summarize(prompt)
        print(f"--- Raw Output from LLM ---\n{llm_output}\n{'='*80}")

        # Try to parse the LLM output as JSON
        try:
            summary_dict = json.loads(llm_output)
        except json.JSONDecodeError:
            logger.warning("⚠️ LLM output not valid JSON. Wrapping it safely.")
            summary_dict = {
                "Completed": "",
                "In Progress": "",
                "Blockers": "",
                "Next Steps": "",
                "Raw": llm_output
            }

        return summary_dict
