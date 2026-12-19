import os
import smtplib
from email.mime.text import MIMEText

import Tools


class EmailAPIs:
    def __init__(self):
        Tools.log("Email", "Init Env Arg", "DEBUG")

        self.OpenEmail = os.getenv("SMTP_ENABLED", "true").lower() == "true"
        if self.OpenEmail:
            Tools.log("Email", "Email unopen", "DEBUG")

        self.EmailHost = os.getenv("SMTP_HOST")
        self.EmailPort = int(os.getenv("SMTP_PORT"))
        self.EmailUser = os.getenv("SMTP_USER")
        self.SMTPPassword = os.getenv("SMTP_PASSWORD")
        self.SenderName = os.getenv("SMTP_FROM_NAME")

    def send(self, message, To, title=os.getenv("SMTP_FROM_NAME")):
        if self.OpenEmail:
            Tools.log(
                "Email", f"Send email form {self.EmailUser} to {To} with {message}"
            )
            msg = MIMEText(message, "html", "utf-8")
            msg["Subject"] = title
            msg["From"] = self.EmailUser
            msg["To"] = To

            with smtplib.SMTP(self.EmailHost, self.EmailPort) as server:
                server.login(self.EmailUser, self.SMTPPassword)
                server.send_message(msg)
