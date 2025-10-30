import pandas as pd
from src.config import Config

config = Config()
RAW_DATA_PATH = config.raw_data_path
PROCESSED_DATA_PATH = config.processed_data_path


class LogDataProcessor:
    def __init__(self):
        self.df = None

    def load_data(self):
        """加载Kaggle原始Excel数据"""
        self.df = pd.read_csv(RAW_DATA_PATH)
        print(f"原始数据加载完成，共{len(self.df)}条记录")

    def clean_data(self):
        """数据清洗：时间转换、缺失值处理、字段标准化"""
        # 时间字段转换（假设原始字段名为"opened_at"和"resolved_at"）
        self.df["opened_at"] = pd.to_datetime(self.df["opened_at"], errors="coerce")
        self.df["resolved_at"] = pd.to_datetime(self.df["resolved_at"], errors="coerce")

        # 过滤无效时间记录（如关闭时间早于打开时间）
        self.df = self.df[self.df["resolved_at"] >= self.df["opened_at"]]

        # 处理缺失值（示例：填充优先级为"Medium"）
        self.df["priority"] = self.df["priority"].fillna("Medium")

        # 提取关键特征（如解决时长、小时、星期几）
        self.df["time_to_resolve"] = (self.df["resolved_at"] - self.df["opened_at"]).dt.total_seconds() / 3600  # 转换为小时
        self.df["hour_opened"] = self.df["opened_at"].dt.hour
        self.df["day_of_week"] = self.df["opened_at"].dt.dayofweek  # 0=周一

        # 保存清洗后数据（Parquet格式更高效）
        self.df.to_parquet(PROCESSED_DATA_PATH)
        print(f"清洗后数据保存至{PROCESSED_DATA_PATH}，共{len(self.df)}条有效记录")

    def run(self):
        """执行全流程"""
        self.load_data()
        self.clean_data()
        return self.df


if __name__ == "__main__":
    processor = LogDataProcessor()
    cleaned_df = processor.run()