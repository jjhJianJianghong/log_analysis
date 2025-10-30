# 功能：企业微信告警集成
import requests

class WechatNotifier:
    def __init__(self, webhook_url):
        self.webhook_url = webhook_url

    def send_alert(self, message):
        data = {"msgtype": "markdown","markdown": {"content": f"**系统告警**\n{message}"}}
        requests.post(self.webhook_url, json=data)
