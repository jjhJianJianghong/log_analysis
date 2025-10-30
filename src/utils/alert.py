import smtplib
from email.mime.text import MIMEText
import logging


class EmailAlert:
    def __init__(self, smtp_server, sender, password):
        self.smtp_server = smtp_server
        self.sender = sender
        self.password = password
        self.logger = logging.getLogger(__name__)

    def send_alert(self, receiver, subject, content):
        msg = MIMEText(content)
        msg['Subject'] = subject
        msg['From'] = self.sender
        msg['To'] = receiver

        try:
            with smtplib.SMTP_SSL(self.smtp_server) as server:
                server.login(self.sender, self.password)
                server.send_message(msg)
            self.logger.info(f"报警邮件已发送至 {receiver}")
        except Exception as e:
            self.logger.error(f"邮件发送失败: {str(e)}")