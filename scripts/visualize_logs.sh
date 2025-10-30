#!/bin/bash
# 日志可视化处理脚本

# 加载环境变量
source venv/bin/activate

# 执行可视化流程
python -m src.processors.data_processor process_logs

# 启动Web服务器查看报告（可选）
cd reports/visualizations && python3 -m http.server 8000