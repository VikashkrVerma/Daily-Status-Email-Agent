import os,sys,io
from datetime import datetime, timezone
import smtplib
from email.mime.text import MIMEText
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

today = datetime.now().date()
class Reporter:
    def __init__(self):
        # Gmail sender credentials
        self.user = os.getenv("GMAIL_SENDER")
        self.app_password = os.getenv("GMAIL_APP_PASSWORD")

    def format_html(self, project_name, summary):
        html = f"<h2> Daily Status Report [{today}] - {project_name}</h2>"

        for cat, content in summary.items():
            # Choose emoji based on category
            if cat == "Completed":
                emoji = "✅"
            elif cat == "In Progress":
                emoji = "🔄"
            elif cat == "Blockers":
                emoji = "🚫"
            else:
                emoji = "📆"

            html += f"<h3>{emoji} {cat}</h3>"

            # Handle list vs string
            if isinstance(content, list):
                html += "<ul>"
                for item in content:
                    html += f"<li>{item}</li>"
                html += "</ul>"
            else:
                html += f"<p>{content}</p>"

        return html

    def send_email(self, project_name, summary, to, cc=[]):
        html_content = self.format_html(project_name, summary)

        message = MIMEText(html_content, "html")
        message["From"] = self.user
        message["To"] = ", ".join(to)
        message["Cc"] = ", ".join(cc)
        message["Subject"] = f"Daily Status Report [{today}] - {project_name}"

        all_recipients = to + cc

        try:
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
                server.login(self.user, self.app_password)
                server.sendmail(self.user, all_recipients, message.as_string())
            print("✅ Email sent successfully")
        except Exception as e:
            print(f"❌ Error sending email: {e}")
            raise
