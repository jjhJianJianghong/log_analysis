# src/visualizers/log_visualizer.py
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
import plotly.graph_objects as go
from config.settings import PROCESSED_DATA_PATH, VISUALIZATION_OUTPUT_DIR

class LogVisualizer:
    def __init__(self):
        self.df = pd.read_parquet(PROCESSED_DATA_PATH)
        # 创建输出目录（若不存在）
        import os
        os.makedirs(VISUALIZATION_OUTPUT_DIR, exist_ok=True)

    def plot_wordcloud(self):
        """生成故障症状词云图（基于u_symptom字段）"""
        symptoms = ' '.join(self.df["u_symptom"].dropna().astype(str))
        wordcloud = WordCloud(width=800, height=400, background_color="white").generate(symptoms)

        plt.figure(figsize=(15,8))
        plt.imshow(wordcloud, interpolation="bilinear")
        plt.axis("off")
        plt.savefig(f"{VISUALIZATION_OUTPUT_DIR}/wordcloud.png", dpi=300)
        plt.close()
        print("词云图已保存至reports/visualizations/wordcloud.png")

    def plot_time_series(self):
        """绘制事故解决时间趋势（按小时）"""
        hourly_avg = self.df.groupby("hour_opened")["time_to_resolve"].mean().reset_index()

        plt.figure(figsize=(12,6))
        sns.lineplot(data=hourly_avg, x="hour_opened", y="time_to_resolve", marker="o")
        plt.xlabel("小时（0-23）")
        plt.ylabel("平均解决时间（小时）")
        plt.title("事故解决时间时段分布")
        plt.savefig(f"{VISUALIZATION_OUTPUT_DIR}/time_series.png", dpi=300)
        plt.close()
        print("时间序列图已保存至reports/visualizations/time_series.png")

    def plot_state_sankey(self):
        """绘制事故状态流转桑基图（假设数据有state字段）"""
        nodes = ["New", "Active", "Resolved", "Closed", "Awaiting User Info"]
        links = {
            "source": [0, 0, 1, 1, 2],  # 对应nodes索引
            "target": [1, 2, 3, 4, 3],
            "value": [150, 80, 200, 50, 120]  # 需根据实际数据统计
        }

        fig = go.Figure(data=[go.Sankey(
            node=dict(pad=15, thickness=20, label=nodes),
            link=dict(source=links["source"], target=links["target"], value=links["value"])
        )])
        fig.write_image(f"{VISUALIZATION_OUTPUT_DIR}/state_sankey.png", width=800, height=600)
        print("状态流转图已保存至reports/visualizations/state_sankey.png")

if __name__ == "__main__":
    visualizer = LogVisualizer()
    visualizer.plot_wordcloud()
    visualizer.plot_time_series()
    visualizer.plot_state_sankey()