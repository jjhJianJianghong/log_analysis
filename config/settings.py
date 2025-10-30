import yaml
from pathlib import Path

# 定义配置文件路径
CONFIG_FILE = Path("log_config.yaml")

# 加载YAML配置文件
with open(CONFIG_FILE, 'r') as f:
    config = yaml.safe_load(f)

# 数据路径配置
data = config.get('data', {})
RAW_DATA_PATH = data.get('raw')
PROCESSED_DATA_PATH = data.get('processed')

# 其他可能的配置项...