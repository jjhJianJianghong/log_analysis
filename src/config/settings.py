import os
import yaml
from pathlib import Path

import os
CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'log_config.yaml')

class Config:
    def __init__(self):
        # 获取当前 settings.py 的绝对路径（src/config/settings.py）
        self.settings_path = Path(__file__).resolve()

        # 修正：log_config.yaml 位于项目根目录的config文件夹中
        self.CONFIG_FILE = str(self.settings_path.parent.parent.parent / "config" / "log_config.yaml")

        # 加载 log_config.yaml（文件不存在时返回空字典）
        try:
            with open(self.CONFIG_FILE, 'r', encoding='utf-8') as f:
                self.log_config = yaml.safe_load(f) or {}
        except FileNotFoundError:
            self.log_config = {}
            print(f"警告：未找到 log_config.yaml，路径：{self.CONFIG_FILE}")

    # 其他配置属性（根据需求添加）
    @property
    def processed_data_path(self):
        return str(
            self.settings_path.parent.parent / "data" / "processed" / "cleaned_data.parquet")  # 根目录/data/processed/

    @property
    def visualization_output_dir(self):
        return str(self.settings_path.parent.parent / "reports" / "visualizations")  # 根目录/reports/visualizations