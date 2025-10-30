import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
from src.utils.dateutils import parse_timestamp
from config import settings


class LogDashboard:
    def __init__(self, log_dir=settings.LOG_RAW_PATH):
        self.log_dir = log_dir
        self.df = self._load_logs()

    def _load_logs(self):
        """加载并解析日志数据"""
        logs = []
        for filename in os.listdir(self.log_dir):
            if filename.endswith('.log'):
                with open(os.path.join(self.log_dir, filename), 'r') as f:
                    for line in f:
                        # 根据实际日志格式解析，示例解析逻辑
                        parts = line.split('|')
                        logs.append({
                            'timestamp': parse_log_timestamp(parts[0]),
                            'level': parts[1],
                            'module': parts[2],
                            'message': parts[3]
                        })
        return pd.DataFrame(logs)

    def plot_request_trend(self):
        """生成请求趋势折线图"""
        plt.figure(figsize=(16, 6))
        daily = self.df.resample('D', on='timestamp').size()
        hourly = self.df.resample('H', on='timestamp').size()

        plt.subplot(1, 2, 1)
        daily.plot(kind='line', marker='o', color='#1f77b4')
        plt.title('Daily Request Volume')

        plt.subplot(1, 2, 2)
        hourly.plot(kind='line', marker='x', color='#ff7f0e')
        plt.title('Hourly Request Volume')

        plt.tight_layout()
        output_path = os.path.join(settings.VISUALIZATION_OUTPUT, 'request_trend.png')
        plt.savefig(output_path)
        plt.close()
        return output_path

    def plot_error_distribution(self):
        """生成错误分布热力图"""
        error_df = self.df[self.df['level'].isin(['ERROR', 'CRITICAL'])]
        pivot_table = error_df.groupby([error_df['timestamp'].dt.hour,
                                        error_df['module']]).size().unstack()

        plt.figure(figsize=(12, 8))
        sns.heatmap(pivot_table, annot=True, cmap='Reds')
        plt.title('Error Distribution Heatmap')
        plt.xlabel('Module')
        plt.ylabel('Hour')

        output_path = os.path.join(settings.VISUALIZATION_OUTPUT, 'error_heatmap.png')
        plt.savefig(output_path)
        plt.close()
        return output_path

    def generate_daily_report(self):
        """生成包含所有图表的日报"""
        report_path = os.path.join(settings.REPORTS_DIR, f'daily_{datetime.now().strftime("%Y%m%d")}.html')

        with open(report_path, 'w') as f:
            f.write("<html><body>")
            f.write(f"<h2>Request Trend</h2>")
            f.write(f'<img src="{self.plot_request_trend()}">')

            f.write(f"<h2>Error Heatmap</h2>")
            f.write(f'<img src="{self.plot_error_distribution()}">')

            f.write("</body></html>")
        return report_path