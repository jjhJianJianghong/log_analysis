# 功能：统一时间格式处理
from datetime import datetime

def parse_timestamp(ts_str):
    """将字符串解析为标准时间格式"""
    for fmt in ("%Y%m%d%H%M%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(ts_str, fmt)
        except ValueError:
            continue
    raise ValueError(f"Unknown timestamp format: {ts_str}")