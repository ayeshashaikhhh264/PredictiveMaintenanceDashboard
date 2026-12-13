"""Optional SMTP email alert helper.

Set SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD and ALERT_EMAIL in environment.
Never commit real credentials to GitHub.
"""
import os
import smtplib
from email.message import EmailMessage

def send_email_alert(probability):
    required = ["SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "ALERT_EMAIL"]
    if not all(os.getenv(key) for key in required):
        print("Email alert skipped: SMTP environment variables are not configured.")
        return False
    message = EmailMessage()
    message["Subject"] = "Predictive Maintenance: High Failure Risk"
    message["From"] = os.environ["SMTP_USER"]
    message["To"] = os.environ["ALERT_EMAIL"]
    message.set_content(
        f"Equipment failure risk within 24 hours is {probability:.1%}. "
        "Please inspect the equipment according to your maintenance procedure."
    )
    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587"))) as server:
        server.starttls()
        server.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
        server.send_message(message)
    return True
